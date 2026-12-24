"""YouTube quota planner (studio/quota.py): costs, the learned daily limit, free posting slots."""
import datetime as dt
import json
import subprocess
import sys

from studio import quota


def test_costs_match_youtube_docs():
    # 2026: videos.insert is billed to its own uploads bucket (100/day), not the 10,000-unit pool
    assert quota.cost("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet") == 0
    assert quota.UPLOADS_PER_DAY == 100
    assert quota.cost("POST", "https://www.googleapis.com/upload/youtube/v3/captions?uploadType=multipart") == 400
    assert quota.cost("GET", "https://youtube.googleapis.com/youtube/v3/captions?part=snippet&videoId=x") == 50
    assert quota.cost("POST", "https://youtube.googleapis.com/youtube/v3/commentThreads?part=snippet") == 50
    assert quota.cost("GET", "https://youtube.googleapis.com/youtube/v3/videos?part=status&id=x") == 1
    assert quota.cost("GET", "https://www.googleapis.com/youtube/v3/search?q=gta") == 100
    assert quota.cost("PUT", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&upload_id=AB") == 0
    assert quota.cost("PUT", "https://youtube.googleapis.com/youtube/v3/videos?part=snippet") == 50


def test_limit_is_learned(tmp_path, monkeypatch):
    monkeypatch.setattr(quota, "LEDGER", tmp_path / "quota.json")
    monkeypatch.setattr(quota, "uploads_today", lambda: 0)
    assert quota.limit() == 10000
    (tmp_path / "quota.json").write_text(json.dumps({"2000-01-01": {"used": 0, "registry_est": 17500}}))
    assert quota.limit() == 17500  # a clean day with more raises it
    quota.spend("GET", "https://youtube.googleapis.com/youtube/v3/search?q=gta")  # 100 units from the shared pool
    assert quota.used_today() == 100 and quota.left_today() == 17500 - 100 - quota.MARGIN
    quota.mark_exhausted()  # a real "used up" pins the limit to what we had spent
    assert quota.limit() == 100 and quota.left_today() == 0


def test_free_slots_skip_taken_and_past(monkeypatch):
    monkeypatch.setattr(quota, "reserved", lambda lang="en": {})  # no approved-queue bookings in this test
    tomorrow = dt.datetime.now(quota.ET).date() + dt.timedelta(days=1)
    slots = quota.slots_for(tomorrow)
    first = dt.datetime.combine(tomorrow, dt.datetime.strptime(slots[0], "%I:%M %p").time(), quota.ET)
    plan = dict(quota.free_slots({tomorrow: [first + dt.timedelta(minutes=30)]}, days=2))
    assert slots[0] not in plan[tomorrow] and len(plan[tomorrow]) == len(slots) - 1


def test_free_slots_count_the_approved_queue(monkeypatch):
    tomorrow = dt.datetime.now(quota.ET).date() + dt.timedelta(days=1)
    slots = quota.slots_for(tomorrow)
    at = dt.datetime.combine(tomorrow, dt.datetime.strptime(slots[1], "%I:%M %p").time(), quota.ET)
    monkeypatch.setattr(quota, "reserved", lambda lang="en": {tomorrow: [at]})
    plan = dict(quota.free_slots({}, days=2))
    assert slots[1] not in plan[tomorrow]


def test_a_low_used_up_reading_closes_its_own_day_only(tmp_path, monkeypatch):
    """Dec 22 (audit PC-8): other containers spend from the same pool, so a "used up" day where this ledger logged
    300 units pinned every run to ~0 units for up to 14 days; it now closes that day only."""
    monkeypatch.setattr(quota, "LEDGER", tmp_path / "quota.json")
    monkeypatch.setattr(quota, "uploads_today", lambda: 0)
    past = (dt.datetime.now(quota.PT).date() - dt.timedelta(days=3)).isoformat()
    (tmp_path / "quota.json").write_text(json.dumps({past: {"used": 300, "exhausted_at_et": "04:00", "limit_seen": 300}}))
    assert quota.limit() == quota.DAILY and quota.left_today() == quota.DAILY - quota.MARGIN
    quota.mark_exhausted()                                    # today YouTube says "used up": nothing more today
    assert quota.left_today() == 0
    (tmp_path / "quota.json").write_text(json.dumps({past: {"used": 8000, "exhausted_at_et": "22:00", "limit_seen": 8000}}))
    assert quota.limit() == 8000                              # a plausible ceiling is still learned


def test_tools_running_side_by_side_lose_no_calls_and_no_history(tmp_path):
    """Dec 24: four report tools ran at once and the log's two weeks of history were saved away as 8 units. Real
    processes, because the lock is per process."""
    ledger = tmp_path / "quota.json"
    old = {f"2026-12-{d:02d}": {"used": 100 + d, "calls": {}} for d in range(1, 11)}
    ledger.write_text(json.dumps(old))
    code = ("import sys; from pathlib import Path; from studio import quota; quota.LEDGER = Path(sys.argv[1]); "
            "[quota.spend('GET', 'https://youtube.googleapis.com/youtube/v3/videos?id=x') for _ in range(25)]")
    procs = [subprocess.Popen([sys.executable, "-c", code, str(ledger)], cwd=quota.ROOT) for _ in range(4)]
    assert [p.wait(timeout=60) for p in procs] == [0, 0, 0, 0]
    d = json.loads(ledger.read_text())
    assert {k: d[k] for k in old} == old
    today = [v for k, v in d.items() if k not in old]
    assert sum(v["used"] for v in today) == 100 and sum(v["calls"]["GET videos"] for v in today) == 100
    assert [p.name for p in tmp_path.iterdir()] == ["quota.json"]  # no temp or lock file left next to it
