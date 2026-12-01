"""Owner Dec 1 master directive: routine jobs run in the ops worker and surface ONLY through the daily report."""
import datetime as dt
import json

from studio import status


def test_ops_lines_recent_owner_first(tmp_path, monkeypatch):
    monkeypatch.setattr(status, "LEARN", tmp_path)
    now = dt.datetime(2026, 12, 2, 13, 5, tzinfo=status.ET)
    rows = [{"at": "2026-12-02T12:45:00-05:00", "job": "footage-mail", "what": "2 new recordings", "needs_owner": False},
            {"at": "2026-12-02T10:30:00-05:00", "job": "es-director", "what": "barber ES fixed", "needs_owner": True},
            {"at": "2026-11-29T10:30:00-05:00", "job": "old", "what": "too old", "needs_owner": True},
            "not json"]
    (tmp_path / "ops-alerts.jsonl").write_text("\n".join(r if isinstance(r, str) else json.dumps(r) for r in rows))
    out = status.ops_lines(now)
    body = [x for x in out if x.startswith("- ") and "Main chat only" not in x]
    assert "OWNER" in body[0] and "es-director" in body[0]
    assert any("footage-mail" in x for x in body)
    assert not any("too old" in x for x in out)
    assert any("affiliate-mail" in x for x in out)


def test_ops_lines_empty_is_not_an_error(tmp_path, monkeypatch):
    monkeypatch.setattr(status, "LEARN", tmp_path)
    out = status.ops_lines(dt.datetime(2026, 12, 2, 13, 5, tzinfo=status.ET))
    assert any("no notes" in x for x in out)


def test_ops_jobs_doc_keeps_gmail_in_main_chat():
    from pathlib import Path
    t = (Path(__file__).resolve().parents[1] / "docs" / "OPS-JOBS.md").read_text()
    worker_part = t.split("## affiliate-mail")[0]
    assert "search_threads" not in worker_part and "newer_than:2d" not in worker_part
    assert "MAIN CHAT ONLY" in t


def test_worker_jobs_paused_until_owner_allows():
    """Lesson L-helper-posting-scope: CLAUDE.md lets only the main chat post or push main. The ops worker stays paused
    until CLAUDE.md itself names it (an owner-approved change)."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    claude = (root / "CLAUDE.md").read_text()
    jobs = (root / "docs" / "OPS-JOBS.md").read_text()
    if "ops worker" not in claude.lower():
        assert "PAUSED for the ops worker" in jobs
