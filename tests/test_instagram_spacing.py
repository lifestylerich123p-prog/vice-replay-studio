"""Instagram queue spacing + drain (owner Dec 7 Week 2 directive: clear the overdue Reels within the established
spacing and the 4-a-day cap, never a duplicate). No network: run_queue and sleep are replaced."""
import datetime as dt
import json
from zoneinfo import ZoneInfo

from studio import instagram_upload as ig
from studio import postguard

ET = ZoneInfo("America/New_York")


def t(s):
    return dt.datetime.strptime(s, "%Y-%m-%d %H:%M").replace(tzinfo=ET)


def test_spacing_wait():
    assert ig.spacing_wait(None, t("2026-12-07 18:00"), 60) == 0
    assert ig.spacing_wait(t("2026-12-07 16:35"), t("2026-12-07 18:00"), 60) == 0
    assert ig.spacing_wait(t("2026-12-07 17:30"), t("2026-12-07 18:00"), 60) == 30 * 60


def test_queue_last_ignores_skips_and_bad_times():
    q = [{"posted": "https://www.instagram.com/reel/a/", "posted_at": "2026-12-07 13:38"},
         {"posted": "https://www.instagram.com/reel/b/", "posted_at": "2026-12-07 16:35"},
         {"posted": "skipped: file missing", "posted_at": "2026-12-07 17:59"},
         {"posted": "https://www.instagram.com/reel/c/", "posted_at": "not a time"}]
    assert ig._queue_last(q) == t("2026-12-07 16:35")
    assert ig._queue_last([]) is None


def test_due_count():
    q = [{"at": "2026-12-06 18:05"}, {"at": "2026-12-07 08:05", "posted": "https://x"},
         {"at": "2026-12-07 18:05"}, {"at": "2026-12-08 08:05"}]
    assert ig.due_count(q, "2026-12-07 18:10") == 2
    assert ig.due_count(q, "2026-12-07 17:00") == 1


def test_instagram_last_post_from_account_timestamps():
    recent = [("a", "l1", "2026-12-07T21:35:12+0000"), ("b", "l2", "2026-12-07T18:38:00+0000"), ("c", "l3", "bad")]
    assert postguard.instagram_last_post(recent) == dt.datetime(2026, 12, 7, 16, 35, 12, tzinfo=ET)
    assert postguard.instagram_last_post([]) is None


def _drain_with(monkeypatch, tmp_path, statuses, queue):
    qf = tmp_path / "reels_queue.json"
    qf.write_text(json.dumps(queue))
    monkeypatch.setattr(ig, "QUEUE", qf)
    seq = iter(statuses)
    calls, slept = [], []
    monkeypatch.setattr(ig, "run_queue", lambda uid: (calls.append(1), next(seq, "none"))[1])
    n = ig.drain("uid", 4, sleep=slept.append)
    return n, len(calls), slept


def test_drain_posts_one_at_a_time_and_waits_between(monkeypatch, tmp_path):
    queue = [{"at": "2000-01-01 08:05"}, {"at": "2000-01-01 18:05"}]  # always due
    n, calls, slept = _drain_with(monkeypatch, tmp_path, ["posted", "posted", "posted", "none"], queue)
    assert n == 3 and calls == 4
    assert len(slept) == 3 and all(s >= ig.MIN_GAP_MIN * 60 for s in slept)


def test_drain_stops_at_cap_and_when_nothing_is_due(monkeypatch, tmp_path):
    n, calls, slept = _drain_with(monkeypatch, tmp_path, ["posted", "cap"], [{"at": "2000-01-01 08:05"}])
    assert (n, calls) == (1, 2)
    n, calls, slept = _drain_with(monkeypatch, tmp_path, ["posted"], [])  # queue empty after the post
    assert (n, calls, slept) == (1, 1, [])


def test_drain_after_a_gap_waits_the_measured_remainder_not_an_hour(monkeypatch, tmp_path):
    """Dec 8: the account's last post was 57 min ago but the queue's rounded time said 60+; the drain slept 60 min
    instead of 3, and the next Reel fell past the run's timeout."""
    qf = tmp_path / "reels_queue.json"
    qf.write_text(json.dumps([{"at": "2000-01-01 08:05"},
                              {"at": "2000-01-01 07:05", "posted": "https://www.instagram.com/reel/x/", "posted_at": "2000-01-01 07:10"}]))
    monkeypatch.setattr(ig, "QUEUE", qf)
    seq = iter(["gap", "posted", "none"])

    def fake_run(uid):
        st = next(seq, "none")
        if st == "gap":
            ig.LAST_GAP_WAIT[0] = 180
        return st
    monkeypatch.setattr(ig, "run_queue", fake_run)
    slept = []
    n = ig.drain("uid", 4, sleep=slept.append)
    assert n == 1
    assert slept[0] == 180 + 30                      # the measured 3 minutes (+30 s margin), not 60 min
    assert slept[1] >= ig.MIN_GAP_MIN * 60           # after a post: the full spacing again
    assert ig.LAST_GAP_WAIT[0] == 0


def test_drain_never_exceeds_its_limit(monkeypatch, tmp_path):
    n, calls, _ = _drain_with(monkeypatch, tmp_path, ["posted"] * 10, [{"at": "2000-01-01 08:05"}])
    assert n == 4 and calls == 4
