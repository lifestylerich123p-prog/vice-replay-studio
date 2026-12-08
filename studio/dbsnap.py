"""Transaction-safe snapshots of database/vice.db for git (owner Dec 8: "use a transaction-safe SQLite backup or
snapshot rather than relying solely on the render finishing before committing").

Renders, releases and scheduled jobs write database/vice.db while other work wants to commit. `git add` copies the
file's bytes as they are at that instant: in the middle of a write that can be a torn page or a half-applied
transaction. This takes a consistent copy instead, checks it (PRAGMA integrity_check) and stages the copy's bytes for
database/vice.db with `git update-index`, never touching the live file a running process may be writing.

How the copy is consistent:
- rollback-journal modes (delete / truncate / persist; vice.db uses delete): open a read transaction, which takes
  SQLite's SHARED lock (rolling back a crashed writer's hot journal first), and copy the file's bytes while holding
  it. No writer can commit while a SHARED lock is held (committing needs the EXCLUSIVE lock), so the bytes are the
  state after the last COMMITTED transaction; a write in progress is only in its own cache and journal. The copy is
  byte-identical to the live file whenever nothing is mid-write, so `git status` is clean after the commit.
- WAL mode (or any other): SQLite's online backup API in one step (pages=-1), which is consistent at a transaction
  boundary. It rewrites a few header counters, so the live file may still show as modified afterwards.

    python -m studio.dbsnap stage      # consistent copy + integrity check + stage for the next commit
    python -m studio.dbsnap check      # consistent copy + integrity check only

After a commit made while a writer was still running, `git status` may show database/vice.db modified again: that
is the later writes. Stage again (this command) when they finish; never `git add database/vice.db` directly.
"""
import argparse
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "database" / "vice.db"
LOCKED_COPY_MODES = {"delete", "truncate", "persist"}


def snapshot(src=DB, dst=None, timeout=60):
    """Copy src to dst (a temp file by default) consistently; return (dst, report). report has integrity ('ok' when
    sound), tables, the page count and method ('locked-copy' or 'backup-api')."""
    src = Path(src)
    if dst is None:
        fd, name = tempfile.mkstemp(suffix=".db", prefix="vice-snap-")
        Path(name).unlink()
        dst = Path(name)
    dst = Path(dst)
    # read-write handle only so a crashed writer's hot journal can be rolled back before copying
    s = sqlite3.connect(str(src), timeout=timeout, isolation_level=None)
    try:
        mode = s.execute("PRAGMA journal_mode").fetchone()[0].lower()
        if mode in LOCKED_COPY_MODES:
            s.execute("BEGIN")
            s.execute("SELECT count(*) FROM sqlite_master").fetchone()  # takes and keeps the SHARED lock
            try:
                shutil.copyfile(src, dst)
            finally:
                s.execute("ROLLBACK")
            method = "locked-copy"
        else:
            d = sqlite3.connect(str(dst))
            try:
                s.backup(d)  # pages=-1: the whole database in one step, consistent at a transaction boundary
                d.commit()
            finally:
                d.close()
            method = "backup-api"
    finally:
        s.close()
    d = sqlite3.connect(f"file:{dst}?mode=ro", uri=True)
    try:
        integrity = d.execute("PRAGMA integrity_check").fetchone()[0]
        tables = d.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
        pages = d.execute("PRAGMA page_count").fetchone()[0]
    finally:
        d.close()
    return dst, {"integrity": integrity, "tables": tables, "pages": pages, "method": method}


def stage(repo=ROOT, rel="database/vice.db", src=None):
    """Snapshot the repo's database and stage the snapshot's bytes for rel. Refuses (raises) when the copy fails its
    integrity check. Returns (blob sha, report)."""
    repo = Path(repo)
    snap, rep = snapshot(src or repo / rel)
    try:
        if rep["integrity"] != "ok":
            raise RuntimeError(f"snapshot failed PRAGMA integrity_check: {rep['integrity']}")
        blob = subprocess.run(["git", "hash-object", "-w", str(snap)], cwd=repo, check=True, capture_output=True,
                              text=True).stdout.strip()
        subprocess.run(["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}"], cwd=repo,
                       check=True, capture_output=True, text=True)
    finally:
        snap.unlink(missing_ok=True)
    return blob, rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    ap.add_argument("cmd", choices=["stage", "check"])
    a = ap.parse_args(argv)
    if a.cmd == "check":
        snap, rep = snapshot()
        snap.unlink(missing_ok=True)
        print(f"database/vice.db snapshot ({rep['method']}): integrity {rep['integrity']}, {rep['tables']} tables, "
              f"{rep['pages']} pages")
        return 0 if rep["integrity"] == "ok" else 1
    try:
        blob, rep = stage()
    except (RuntimeError, sqlite3.Error, subprocess.CalledProcessError) as e:
        print(f"NOT staged: {e}")
        return 1
    print(f"staged database/vice.db = transaction-safe snapshot {blob[:12]} ({rep['method']}, integrity "
          f"{rep['integrity']}, {rep['tables']} tables, {rep['pages']} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
