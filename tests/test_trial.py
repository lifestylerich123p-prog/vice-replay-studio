"""The owner's test week (Dec 29, decision test-week-dec29): extra Shorts at times and with a cap of their own, only marked
episodes, only inside the dates; every other slot and cap stays as it was, and after the last day the slots are gone."""
import copy
import datetime as dt
import json
from pathlib import Path

import pytest

from studio import approvals, trial

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "channel.json").read_text())
CFG = copy.deepcopy(CFG)
CFG["trial_week"] = {"on": True, "from": "2027-02-01", "to": "2027-02-05", "per_day": 2, "types": ["size", "price"],
                     "slots": {"en": ["3:00 PM", "6:00 PM", "8:00 AM"], "es": ["2:00 PM"]}}
CFG["auto_publish"].update(slots=["8:00 AM", "10:00 AM"], howto_slots=["12:00 PM"], lane_slots=["9:00 PM"], on=True)
IN, AFTER = dt.date(2027, 2, 3), dt.date(2027, 2, 6)


def test_the_slots_exist_only_until_the_last_day():
    assert trial.slots("en", CFG, IN)[:2] == ["3:00 PM", "6:00 PM"] and trial.slots("youtube-es", CFG, IN) == ["2:00 PM"]
    assert trial.slots("en", CFG, AFTER) == [] and trial.slots("es", CFG, AFTER) == []
    assert trial.slots("en", {"trial_week": {**CFG["trial_week"], "on": False}}, IN) == [] and trial.slots("en", {}, IN) == []


def test_the_other_slots_and_caps_stay_and_a_shared_time_stays_routine(monkeypatch):
    monkeypatch.setattr(approvals, "_config_all", lambda: CFG)
    real = trial.slots
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, IN))
    c = approvals.auto_cfg("youtube-en")
    assert c["routine_slots"] == ["8:00 AM", "10:00 AM"] and c["max_per_day"] == 2 and c["howto_slots"] == ["12:00 PM"]
    assert c["trial_slots"] == ["3:00 PM", "6:00 PM"] and c["trial_per_day"] == 2
    kinds = [approvals.slot_kind(t, c) for t in ("8:00 AM", "12:00 PM", "3:00 PM", "9:00 PM")]
    assert kinds == ["routine", "howto", "trial", "lane"]
    assert approvals._rec_kind({"slot_kind": "trial", "publish": ["2027-02-03", "3:00 PM"]}, c) == "trial"
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, AFTER))
    c = approvals.auto_cfg("youtube-en")
    assert c["trial_slots"] == [] and c["trial_per_day"] == 0 and "3:00 PM" not in c["slots"]


@pytest.mark.parametrize("ep,day,at,ok", [
    ({"trial": "size"}, "2027-02-03", True, True), ({}, "2027-02-03", False, True),
    ({}, "2027-02-03", True, False),                  # an ordinary Short never takes a test slot
    ({"trial": "size"}, "2027-02-03", False, False),  # and a test Short never takes an ordinary one
    ({"trial": "size"}, "2027-02-06", True, False), ({"trial": "size"}, "2027-01-31", True, False),
    ({"trial": "dance"}, "2027-02-03", True, False)])
def test_marked_episodes_and_test_slots_belong_together(ep, day, at, ok):
    assert (trial.problem(ep, day, at, CFG) == "") is ok


def test_the_gate_holds_a_third_test_short_and_a_test_short_elsewhere(tmp_path, monkeypatch):
    monkeypatch.setattr(approvals, "_config_all", lambda: CFG)
    real = trial.slots
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, IN))
    p = tmp_path / "t-new.json"
    p.write_text(json.dumps({"slug": "t-new", "trial": "size", "short_title": "GTA 6 test", "short": [{"text": "x"}]}))
    now = dt.datetime(2027, 2, 2, 9, 0, tzinfo=approvals.ET)
    rec = lambda s, t, k: {"slug": s, "item": "short", "platform": "youtube-en", "state": "SCHEDULED",
                           "publish": ["2027-02-03", t], "slot_kind": k}
    store = {f"{s}:short:youtube-en": rec(s, t, k) for s, t, k in (
        ("r1", "8:00 AM", "routine"), ("r2", "10:00 AM", "routine"), ("t1", "3:00 PM", "trial"))}

    def reviews(slot, st):
        return " | ".join(approvals.checks(p, "short", "youtube-en", ["2027-02-03", slot], now, run_gate=False, store=st)[1])
    one = reviews("6:00 PM", store)
    assert "already" not in one and "test-week slot" not in one       # the day's two routine Shorts don't count
    store["t2:short:youtube-en"] = rec("t2", "3:00 PM", "trial")
    assert "already 2 test Short(s)" in reviews("6:00 PM", store)
    assert "goes only in a test-week slot" in reviews("8:00 AM", {})


def test_a_deadline_short_without_gta6_fits_the_test_week_and_only_there(monkeypatch):
    from studio import lanes
    real = trial.slots
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, IN))
    test, plain = {"lane": "console", "trial": "size"}, {"lane": "console"}
    at = lambda h: dt.datetime(2027, 2, 3, h, 0, tzinfo=approvals.ET)
    assert lanes.slot_problem(test, "en", at(18), CFG) is None
    assert "test-week slot" in lanes.slot_problem(test, "en", at(21), CFG)      # not the daily slot of the others
    assert "goes only in its own" in lanes.slot_problem(plain, "en", at(18), CFG)  # an unmarked one still can't
    assert lanes.week_problem(test, "en", IN, CFG, queue=[]) is None             # the test week has its own cap
    assert trial.problem(test, "2027-02-20", True, CFG)                          # and its own dates


def test_the_views_checker_compares_at_the_same_age_and_never_invents_a_zero(tmp_path):
    ET, H = approvals.ET, dt.timedelta(hours=1)
    for slug, ep in (("t1", {"trial": "size"}), ("t2", {"trial": "size"}), ("late", {"trial": "price"}), ("pc", {"lane": "console"}),
                     *((f"n{i}", {}) for i in range(5))):
        (tmp_path / f"{slug}.json").write_text(json.dumps({"slug": slug, "title": slug, **ep}))
    day = lambda d, m=2: dt.datetime(2027, m, d, 15, 0, tzinfo=ET)
    pub = {"t1": day(1), "t2": day(2), "late": day(5), "pc": day(20, 1), **{f"n{i}": day(20 + i, 1) for i in range(5)}}
    now = day(4) + 6 * H
    snaps, t = [], day(19, 1)
    while t <= now:  # our normal Short makes 10 views an hour, t1 30, t2 5; t2 is missing from every reading before 40 h
        v = {s: int((t - p) / H) * (30 if s == "t1" else 5 if s == "t2" else 10) for s, p in pub.items() if p <= t}
        if v.get("t2") is not None and t < pub["t2"] + 47 * H:
            v.pop("t2")
        snaps.append((t, v))
        t += 6 * H
    reg = {s: {"slug": s, "title": s} for s in pub}
    rows = trial.board("en", now, CFG, snaps, reg, pub, tmp_path)
    assert [r["slug"] for r in rows] == ["t1", "t2"]              # the one still private isn't listed
    a, b = rows
    assert (a["age"], a["at_age"], a["normal"], a["times"]) == (72, 2160, 720, 3.0)
    assert b["views"] == 270 and b["age"] == 48 and b["times"] == 0.5
    assert trial.by_type(rows) == {"size": {"n": 2, "read": 2, "times": 1.8, "verdict": "about normal"}}
    html = trial.page({"en": rows, "es": []}, now)
    assert "2,160 this video" in html and "No test video is public yet" in html and "@@" not in html
    assert "2 test videos public" in html or "Best so far" in html               # Dec 29: the answer first
    (tmp_path / "n1.json").write_text(json.dumps({"slug": "n1", "trial": "size", "short_title": "GTA 6 <b>next</b>"}))
    q = {"items": [{"slug": "n1", "en": ["2027-01-02", "3:00 PM"]}, {"slug": "gone", "en": ["2027-01-02", "6:00 PM"]}]}
    soon = {"en": trial.coming("en", dt.datetime(2026, 12, 31, 12, tzinfo=trial.ET), q, tmp_path)}
    assert [r["slug"] for r in soon["en"]] == ["n1"]                             # a booked slug without its file is skipped
    html = trial.page({"en": [], "es": []}, now, soon)
    assert "1 test videos on the way" in html and "Sat Jan 2, 3:00 PM" in html and "&lt;b&gt;next" in html
    assert trial.coming("en", dt.datetime(2027, 1, 3, tzinfo=trial.ET), q, tmp_path) == []
    empty = trial.board("en", now, CFG, [], reg, pub, tmp_path)   # no readings: unknown, never 0
    assert empty[0]["views"] is None and empty[0]["times"] is None and "views not read yet" in trial.page({"en": empty}, now)


def test_likes_are_per_1000_views_and_unknown_is_not_zero(tmp_path):
    f = tmp_path / "history.jsonl"
    f.write_text(json.dumps({"t": "a", "views": {"a": 500, "b": 500, "c": 90, "d": 4000}, "likes": {"a": 9, "b": 1, "c": 5, "d": 8}}) + "\n"
                 + json.dumps({"t": "b", "views": {"a": 600}}) + "\n")
    likes = trial.latest_likes(tmp_path)                                         # the newest reading that has likes
    assert likes["a"] == (9, 500) and trial.latest_likes(tmp_path / "none") == {}
    row = lambda v, k: {"video": v, "type": k, "slug": v, "title": v, "hours": 30, "views": 500, "age": None, "times": None, "normal": None, "at_age": None}
    rows = [row("a", "size"), row("b", "size"), row("c", "price"), row("x", "what-if")]
    assert trial.likes_by_type(rows, likes) == {"size": 10.0, "price": None, "what-if": None}   # 90 views say nothing
    html = trial.page({"en": rows}, likes={"en": likes})
    assert "<td>10</td>" in html and "9 likes" in html and "1 like ·" in html and "our other GTA 6 Shorts</td><td></td><td>1×</td><td>2</td>" in html
    assert "0 like" not in html


def test_tiny_numbers_are_no_success():
    row = lambda v, n: {"type": "size", "age": 24, "at_age": v, "normal": n, "times": round(v / n, 1)}
    assert trial.by_type([row(25, 12), row(26, 12)])["size"]["verdict"] == "too few views to compare"
    assert trial.by_type([row(900, 400), row(1000, 400)])["size"]["verdict"].startswith("promising")
    assert trial.by_type([row(90, 12), row(80, 12)])["size"]["verdict"].startswith("promising")   # a real jump from a small base


def test_a_test_short_never_shares_a_minute_with_a_booked_one(tmp_path, monkeypatch):
    monkeypatch.setattr(approvals, "_config_all", lambda: CFG)
    real = trial.slots
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, IN))
    p = tmp_path / "t-new.json"
    p.write_text(json.dumps({"slug": "t-new", "trial": "size", "short_title": "GTA 6 test", "short": [{"text": "x"}]}))
    store = {"r9:short:youtube-en": {"slug": "r9", "item": "short", "platform": "youtube-en", "state": "SCHEDULED",
                                     "publish": ["2027-02-03", "6:00 PM"], "slot_kind": "routine"}}
    at = lambda t: " | ".join(approvals.checks(p, "short", "youtube-en", ["2027-02-03", t], dt.datetime(2027, 2, 2, 9, 0,
                              tzinfo=approvals.ET), run_gate=False, store=store)[1])
    assert "r9 already goes out at this time" in at("6:00 PM") and "already goes out" not in at("3:00 PM")


def test_other_tools_leave_test_shorts_alone(tmp_path, monkeypatch):
    """Second opinion Dec 29: the title swap, the slot booker and the backup publisher."""
    from studio import fallback, schedule, title_swap
    (tmp_path / "episodes").mkdir()
    (tmp_path / "content/learn").mkdir(parents=True)
    ep = {"slug": "t1", "short_title": "A", "short_title_options": ["A", "B"]}
    (tmp_path / "content/learn/uploads.json").write_text(json.dumps({"v1": {"slug": "t1", "item": "short"}}))
    monkeypatch.setattr(title_swap, "ROOT", tmp_path)
    (tmp_path / "episodes/t1.json").write_text(json.dumps(ep))
    assert title_swap.candidates()["v1"]["options"] == ["A", "B"]
    (tmp_path / "episodes/t1.json").write_text(json.dumps({**ep, "trial": "size"}))
    assert title_swap.candidates() == {}
    monkeypatch.setattr(trial, "is_trial_slug", lambda slug, episodes=None: True)
    with pytest.raises(ValueError, match="test-week Short"):
        schedule.place("t1", "en", write=False)
    real = trial.slots
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, IN))
    assert fallback.lane_times(CFG)["en"] == ["9:00 PM", "3:00 PM", "6:00 PM"]
    monkeypatch.setattr(trial, "slots", lambda lang, config=None, today=None: real(lang, config, AFTER))
    assert fallback.lane_times(CFG)["en"] == ["9:00 PM"]


def test_our_other_shorts_leave_out_long_lane_and_test_videos(tmp_path):
    for slug, ep in {"a": {}, "b": {"lane": "console"}, "c": {"trial": "price"}, "d": {}}.items():
        (tmp_path / f"{slug}.json").write_text(json.dumps(ep))
    reg = {"1": {"slug": "a"}, "2": {"slug": "b"}, "3": {"slug": "c"}, "4": {"slug": "d", "item": "main"}, "5": {"slug": "gone"}}
    assert trial.other_shorts(reg, tmp_path) == {"1"}


def test_the_same_hour_reading_uses_only_shorts_posted_near_that_time(tmp_path):
    """Dec 30: our 8 AM Shorts get about twice the views of the 6 PM ones, so a 6 PM test is also read against 6 PM."""
    ET, H = approvals.ET, dt.timedelta(hours=1)
    at = lambda d, h, m=1: dt.datetime(2027, m, d, h, 0, tzinfo=ET)
    pub = {"t": at(1, 18, 2), **{f"m{i}": at(20 + i, 8) for i in range(5)}, **{f"e{i}": at(20 + i, 17) for i in range(5)}}
    for s in pub:
        (tmp_path / f"{s}.json").write_text(json.dumps({"trial": "price"} if s == "t" else {}))
    now, snaps, t = at(4, 0, 2), [], at(19, 0)
    while t <= now:                                                    # mornings 20 views an hour, evenings 5, the test 10
        snaps.append((t, {s: int((t - p) / H) * (20 if s[0] == "m" else 5 if s[0] == "e" else 10) for s, p in pub.items() if p <= t}))
        t += H
    reg = {s: {"slug": s, "title": s} for s in pub}
    row = trial.board("en", now, CFG, snaps, reg, pub, tmp_path)[0]
    assert (row["age"], row["normal"], row["times"]) == (48, 600, 0.8)              # the written rule: all of them
    assert (row["hour_normal"], row["hour_n"], row["hour_times"]) == (240, 5, 2.0)  # the evening ones alone
    assert "2.0× our normal at that time of day" in trial.page({"en": [row]}, now)
    del pub["e4"], reg["e4"]
    row = trial.board("en", now, CFG, snaps, reg, pub, tmp_path)[0]
    assert row["times"] is not None and row["hour_times"] is None and row["hour_n"] == 4   # under 5 = unavailable, never 0
    assert "at that time of day" not in trial.page({"en": [row]}, now)
    assert trial.same_hour(at(1, 23), at(9, 0)) and not trial.same_hour(at(1, 15), at(9, 12))


def test_stayed_share_comes_from_the_audit_and_is_left_out_when_unknown(tmp_path):
    (tmp_path / "growth-audit.json").write_text(json.dumps({"en": {"shorts": [{"id": "a", "stayed_pct": 45}, {"id": "b", "stayed_pct": None}]}}))
    assert trial.stayed("en", tmp_path) == {"a": 45} and trial.stayed("es", tmp_path) == {} and trial.stayed("en", tmp_path / "no") == {}
    row = {"slug": "s", "type": "price", "title": "T", "video": "a", "hours": 80.0, "views": 9, "age": None, "at_age": None, "normal": None, "times": None}
    assert "45% stayed past the opening" in trial.page({"en": [row]}, stay={"en": {"a": 45}})
    assert "stayed past" not in trial.page({"en": [row]})
