"""database/vice.db is committed from a transaction-safe snapshot (studio/dbsnap.py, owner Dec 8)."""
import sqlite3
import subprocess

from studio import dbsnap


def _db(path, rows=3):
    c = sqlite3.connect(str(path))
    c.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
    c.executemany("INSERT INTO t (v) VALUES (?)", [(f"r{i}",) for i in range(rows)])
    c.commit()
    return c


def test_snapshot_excludes_an_uncommitted_write(tmp_path):
    src = tmp_path / "live.db"
    _db(src).close()
    writer = sqlite3.connect(str(src), isolation_level=None)
    writer.execute("BEGIN")
    writer.execute("INSERT INTO t (v) VALUES ('in-flight')")  # a render mid-transaction
    snap, rep = dbsnap.snapshot(src, tmp_path / "snap.db")
    writer.execute("ROLLBACK")
    writer.close()
    assert rep["integrity"] == "ok" and rep["tables"] == 1
    n = sqlite3.connect(str(snap)).execute("SELECT count(*) FROM t").fetchone()[0]
    assert n == 3  # the committed state only


def test_stage_puts_the_snapshot_in_the_index_not_the_live_file(tmp_path):
    repo = tmp_path / "repo"
    (repo / "database").mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    live = repo / "database" / "vice.db"
    _db(live).close()
    before = live.read_bytes()
    blob, rep = dbsnap.stage(repo)
    assert rep["integrity"] == "ok"
    staged = subprocess.run(["git", "ls-files", "-s", "database/vice.db"], cwd=repo, capture_output=True,
                            text=True, check=True).stdout
    assert blob in staged
    assert live.read_bytes() == before  # the live file is never rewritten
    out = tmp_path / "from-index.db"
    out.write_bytes(subprocess.run(["git", "cat-file", "blob", blob], cwd=repo, capture_output=True,
                                   check=True).stdout)
    assert sqlite3.connect(str(out)).execute("SELECT count(*) FROM t").fetchone()[0] == 3
    # rollback-journal database at rest: the staged bytes are the live bytes, so git status stays clean
    assert rep["method"] == "locked-copy"
    assert subprocess.run(["git", "diff", "--quiet", "--", "database/vice.db"], cwd=repo).returncode == 0


def test_writer_cannot_commit_while_the_copy_holds_the_lock(tmp_path, monkeypatch):
    src = tmp_path / "live.db"
    _db(src).close()
    seen = {}
    real = dbsnap.shutil.copyfile

    def copy_while_a_writer_tries(a, b):
        w = sqlite3.connect(str(src), timeout=0, isolation_level=None)
        w.execute("BEGIN")
        w.execute("INSERT INTO t (v) VALUES ('racing')")
        try:
            w.execute("COMMIT")
            seen["committed"] = True
        except sqlite3.OperationalError:  # database is locked: the SHARED lock blocks the commit
            seen["committed"] = False
        real(a, b)
        w.execute("ROLLBACK") if w.in_transaction else None
        w.close()

    monkeypatch.setattr(dbsnap.shutil, "copyfile", copy_while_a_writer_tries)
    snap, rep = dbsnap.snapshot(src, tmp_path / "snap.db")
    assert seen["committed"] is False
    assert rep["integrity"] == "ok"
    assert sqlite3.connect(str(snap)).execute("SELECT count(*) FROM t").fetchone()[0] == 3


def test_wal_database_uses_the_backup_api(tmp_path):
    src = tmp_path / "wal.db"
    c = _db(src)
    c.execute("PRAGMA journal_mode=WAL")
    c.close()
    snap, rep = dbsnap.snapshot(src, tmp_path / "snap.db")
    assert rep["method"] == "backup-api" and rep["integrity"] == "ok"
    assert sqlite3.connect(str(snap)).execute("SELECT count(*) FROM t").fetchone()[0] == 3


def test_tests_never_touch_the_live_database():
    """tests/conftest.py points studio.vice.db at a temp file (lesson L-tests-write-live-db)."""
    from studio.vice import db, sources
    from studio import dbsnap as d
    assert db.DB_PATH != d.DB
    before = d.DB.stat().st_mtime_ns if d.DB.exists() else None
    con = sources.connect()
    sources.audit(con, "a", "vice-replay", False, ["test"], "rights.check")
    con.close()
    assert (d.DB.stat().st_mtime_ns if d.DB.exists() else None) == before
