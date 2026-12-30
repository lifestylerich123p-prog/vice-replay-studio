"""The daily time of the videos without GTA 6 (owner Dec 24, decision brand-lanes-dec24: "just put one daily in a different
time and leave everything else the same"): a slot and a cap of its own; every GTA 6 slot, cap, reserve count and alert stays
as it was."""
import copy
import datetime as dt
import json
from pathlib import Path
from unittest import mock

import pytest

from studio import approvals, brief, calcheck, doctor, fallback, lanes, mix, quota, schedule, spend

ROOT = Path(__file__).resolve().parent.parent
REAL = json.loads((ROOT / "config" / "channel.json").read_text())
CFG = copy.deepcopy(REAL)   # fixed times, so a later time change in the config never breaks these
CFG["auto_publish"].update(slots=["8:00 AM", "6:00 PM"], howto_slots=["12:00 PM"], lane_slots=["9:00 PM"], on=True)
CFG["auto_publish_es"].update(slots=["12:30 PM", "7:00 PM"], howto_slots=["4:00 PM"], lane_slots=["9:15 pm"], on=True)
CFG.pop("trial_week", None)  # its own tests: tests/test_trial.py
CFG["lanes"].update(on=True, max_per_day=1, max_per_week=7)
NOW = dt.datetime(2027, 1, 3, 9, 0, tzinfo=approvals.ET)
DAY = "2027-01-04"


def at(h, m=0):
    return dt.datetime(2027, 1, 4, h, m)


@pytest.fixture
def cfg(monkeypatch):
    monkeypatch.setattr(approvals, "_config_all", lambda: CFG)
    monkeypatch.setattr(quota, "_channel_cfg", lambda: CFG)
    return CFG


@pytest.fixture
def eps(tmp_path, monkeypatch):
    (tmp_path / "episodes").mkdir()
    for slug, x in (("map-a", {"category": "map"}), ("tut-a", {"category": "how-to"}), ("tut-b", {"category": "how-to"}),
                    ("pc-a", {"category": "how-to", "lane": "computer"}), ("ps-a", {"category": "how-to", "lane": "console"})):
        (tmp_path / "episodes" / f"{slug}.json").write_text(json.dumps({"slug": slug, **x}))
    for m in (lanes, schedule, mix):
        monkeypatch.setattr(m, "ROOT", tmp_path)
    return tmp_path


def test_the_real_config_adds_a_slot_and_changes_no_gta_6_slot():
    for key, routine, howto in (("auto_publish", ["8:00 AM", "6:00 PM"], ["12:00 PM"]),
                                ("auto_publish_es", ["12:30 PM", "7:00 PM"], ["4:00 PM"])):
        lang = "es" if key.endswith("es") else "en"
        test = REAL[key].get("slot_test")  # the owner's posting-hour test (Dec 29) swaps one hour, nothing else
        if test:
            routine = [test["new"] if t == test["old"] else t for t in routine]
        assert REAL[key]["slots"] == routine and REAL[key]["howto_slots"] == howto and REAL[key]["max_per_day"] == 2
        own = lanes.lane_slots(lang, REAL)
        t = [dt.datetime.strptime(x, "%I:%M %p") for x in own]
        assert len(own) == 1 and t[0] > max(dt.datetime.strptime(x, "%I:%M %p") for x in routine + howto), "last of the day"
        assert own[0] not in REAL["auto_publish_longform"]["slots"]


def test_times_are_normalised_and_gta_6_wins_a_shared_time():
    assert lanes.lane_slots("es", CFG) == ["9:15 PM"] and lanes.lane_slots("youtube-en", CFG) == ["9:00 PM"]
    c = copy.deepcopy(CFG)
    c["auto_publish"]["lane_slots"] = ["6:00 PM", "12:00 PM", "not a time", "9:00 PM", "9:00 pm"]
    assert lanes.lane_slots("en", c) == ["9:00 PM"]
    c["lanes"]["on"] = False
    assert lanes.lane_slots("en", c) == []


def test_each_video_only_at_its_own_kind_of_slot():
    lane, gta = {"slug": "pc-a", "lane": "computer"}, {"slug": "map-a"}
    assert lanes.slot_problem(lane, "en", at(21), CFG) is None and lanes.slot_problem(lane, "es", at(21, 15), CFG) is None
    for h in (8, 12, 18):
        assert "only in its own EN slot (9:00 PM)" in lanes.slot_problem(lane, "en", at(h), CFG)
        assert lanes.slot_problem(gta, "en", at(h), CFG) is None
    assert lanes.LANE_ONLY in lanes.slot_problem(gta, "en", at(21), CFG)


def test_gate_settings_keep_the_three_kinds_apart(cfg):
    en = approvals.auto_cfg("youtube-en")
    assert en["slots"] == ["8:00 AM", "6:00 PM", "12:00 PM", "9:00 PM"]
    assert en["routine_slots"] == ["8:00 AM", "6:00 PM"] and en["howto_slots"] == ["12:00 PM"] and en["max_per_day"] == 2
    assert en["lane_slots"] == ["9:00 PM"] and en["lane_per_day"] == 1 and en["howto_per_day"] == 1
    assert [approvals.slot_kind(t, en) for t in ("8:00 AM", "12:00 PM", "9:00 pm", "3:00 PM")] == \
        ["routine", "howto", "lane", "routine"]
    assert approvals.cfg_line(en) == "max 2/day + 1 How-To at 12:00 PM + 1 without GTA 6 at 9:00 PM"


def gate(ep, when, store, tmp_path, monkeypatch, platform="youtube-en"):
    monkeypatch.setattr(lanes, "booked_days", lambda *a, **k: [])
    f = tmp_path / "episodes" / f"{ep['slug']}.json"
    f.write_text(json.dumps(ep))
    return approvals.checks(f, "short", platform, (DAY, when), NOW, run_gate=False, store=store)


def rec(slug, when, kind, state="SCHEDULED", platform="youtube-en"):
    return {approvals.key_of(slug, "short", platform): {"slug": slug, "item": "short", "platform": platform, "state": state,
                                                       "publish": [DAY, when], "slot_kind": kind}}


def test_caps_never_eat_each_other(cfg, eps, monkeypatch):
    full = {**rec("a", "8:00 AM", "routine"), **rec("b", "6:00 PM", "routine"), **rec("c", "12:00 PM", "howto")}
    lane = {"slug": "pc-a", "lane": "computer", "short_title": "Two clicks"}
    r = gate(lane, "9:00 PM", full, eps, monkeypatch)
    assert not [x for x in r[1] if "already" in x or "slot" in x], r[1]
    r = gate(lane, "9:00 PM", {**full, **rec("ps-a", "9:00 PM", "lane")}, eps, monkeypatch)
    assert any("already 1 video(s) without GTA 6" in x for x in r[1])
    # a lane Short that day leaves both routine places and the How-To place free
    one = {**rec("ps-a", "9:00 PM", "lane"), **rec("a", "8:00 AM", "routine")}
    r = gate({"slug": "map-a", "short_title": "GTA 6 map"}, "6:00 PM", one, eps, monkeypatch)
    assert not [x for x in r[1] if "already" in x], r[1]
    r = gate({"slug": "tut-a", "category": "how-to", "short_title": "GTA 6 how"}, "12:00 PM", one, eps, monkeypatch)
    assert not [x for x in r[1] if "already" in x], r[1]


def test_the_gate_holds_the_wrong_kind(cfg, eps, monkeypatch):
    r = gate({"slug": "tut-a", "category": "how-to", "short_title": "GTA 6 how"}, "9:00 PM", {}, eps, monkeypatch)
    assert any(lanes.LANE_ONLY in x for x in r[1])
    for t in ("8:00 AM", "12:00 PM"):
        r = gate({"slug": "pc-a", "category": "how-to", "lane": "computer"}, t, {}, eps, monkeypatch)
        assert any("only in its own EN slot" in x for x in r[1])


def test_an_approval_ends_when_the_lane_is_switched_off(cfg, monkeypatch):
    """Dec 25 (slot review): the direct uploaders and the recovery step ask again, not only the gate."""
    ep, slot = {"slug": "pc-a", "lane": "computer"}, [DAY, "9:00 PM"]
    hold = lambda e, p="youtube-en", t=slot, item="short": approvals.lane_hold(e, item, p, t)  # noqa: E731
    assert hold(ep) is None and hold({"slug": "map-a"}, t=[DAY, "8:00 AM"]) is None and hold(ep, t="now") is None
    assert "own EN slot" in hold(ep, t=[DAY, "8:00 AM"]) and lanes.LANE_ONLY in hold({"slug": "map-a"})
    assert "own ES slot" in hold(ep, "youtube-es") and hold(ep, "youtube-es", [DAY, "9:15 PM"]) is None
    off = copy.deepcopy(CFG)
    off["lanes"]["on"] = False
    monkeypatch.setattr(approvals, "_config_all", lambda: off)
    assert "switched off" in hold(ep) and hold({"slug": "map-a"}, t=[DAY, "8:00 AM"]) is None
    monkeypatch.setattr(approvals, "spec_hash", lambda *a: "h")
    store = {approvals.key_of("pc-a", "short", "youtube-en"): {
        "slug": "pc-a", "item": "short", "platform": "youtube-en", "state": "AUTO_APPROVED", "spec_hash": "h", "title": "T",
        "publish": slot, "slot_kind": "lane"}}
    with pytest.raises(approvals.Blocked, match="switched off"):
        approvals.require("pc-a", "short", "youtube-en", title="T", publish=slot, ep=ep, store=store)
    assert store[approvals.key_of("pc-a", "short", "youtube-en")]["state"] == "NEEDS_REVIEW"


def test_the_gate_never_posts_one_right_away(cfg, eps, monkeypatch):
    monkeypatch.setattr(lanes, "booked_days", lambda *a, **k: [])
    f = eps / "episodes" / "pc-a.json"
    r = approvals.checks(f, "short", "youtube-en", "now", NOW, run_gate=False, store={})
    assert any("never posted right away" in x for x in r[1]), r[1]


def test_booking(cfg, eps, monkeypatch):
    monkeypatch.setattr(schedule, "_registry", lambda lang: set())
    q = {"items": [{"slug": "ps-a", "item": "short", "en": [DAY, "9:00 PM"]}]}
    r = schedule.place("pc-a", "en", now=NOW, queue=q, uploaded=set(), store={}, write=False, kind="lane")
    assert r["placed"]["en"] == ["2027-01-05", "9:00 PM"] and r["moved"] is None
    for kind in ("routine", "howto"):
        with pytest.raises(ValueError, match="--kind lane"):
            schedule.place("pc-a", "en", now=NOW, queue=q, uploaded=set(), store={}, write=False, kind=kind)
    with pytest.raises(ValueError, match="about GTA 6"):
        schedule.place("tut-a", "en", now=NOW, queue=q, uploaded=set(), store={}, write=False, kind="lane")


def test_backup_publisher_lists_booked_ones_and_never_fills_or_counts_the_slot():
    q = {"items": [{"slug": "pc-a", "item": "short", "en": [DAY, "9:00 PM"]},
                   {"slug": "map-a", "item": "short", "en": [DAY, "8:00 AM"]}]}
    res = {"reserves": {"tut-a:en": {"registered": "2026-12-30"}, "map-b:en": {"registered": "2026-12-30"},
                        "map-c:en": {"registered": "2026-12-31"}, "map-d:en": {"registered": "2026-12-31"}}}
    args = (q, {}, res, dt.date(2027, 1, 4), 2, NOW, fallback.slot_times(CFG), None, fallback.howto_times(CFG),
            lambda s: s.startswith("tut"))
    plain, rows = fallback.timeline(*args)["en"], fallback.timeline(*args, fallback.lane_times(CFG))["en"]
    assert [r for r in rows if not r.get("lane")] == plain            # nothing about GTA 6 changes
    own = [r for r in rows if r.get("lane")]
    assert [(r["slot"], r["kind"], r["slug"]) for r in own] == [([DAY, "9:00 PM"], "booked", "pc-a"),
                                                               (["2027-01-05", "9:00 PM"], "gap", None)]
    assert fallback.cover(rows, 3) == fallback.cover(plain, 3)


def test_calendar_check_names_a_wrong_booking(cfg, eps):
    q = {"items": [{"slug": "pc-a", "item": "short", "en": [DAY, "9:00 PM"], "es": [DAY, "12:30 PM"]},
                   {"slug": "map-a", "item": "short", "es": [DAY, "9:15 PM"]}]}
    p = calcheck.check(queue=q, store={}, now=NOW)[0]
    assert not [x for x in p if x.startswith("pc-a (en)")], p
    assert any("pc-a (es)" in x and "belongs to GTA 6" in x for x in p)
    assert any("map-a (es)" in x and "is about GTA 6" in x for x in p)


def test_free_slot_labels_mix_brief_and_health(cfg, eps):
    assert quota.slots_for(dt.date(2027, 1, 4), "en") == ["8:00 AM", "12:00 PM", "6:00 PM", "9:00 PM"]
    assert quota.gate_slots("en")[0] == "8:00 AM" and quota.label("9:00 PM") == "9:00 PM (without GTA 6)"
    assert spend.slot_label([DAY, "9:00 PM"], "en").endswith("(without GTA 6)")
    assert brief.lane_slots(CFG) == {"en": ["9:00 PM"], "es": ["9:15 PM"]}
    (eps / "content" / "learn").mkdir(parents=True)
    (eps / "content" / "learn" / "approved_queue.json").write_text(json.dumps({"items": [
        {"slug": "pc-a", "item": "short", "en": [DAY, "9:00 PM"]}, {"slug": "map-a", "item": "short", "en": [DAY, "8:00 AM"]}]}))
    n = NOW.replace(tzinfo=None)
    assert sum(mix.booked(14, n)["en"].values()) == 1 and sum(mix.booked(14, n, slots="howto")["en"].values()) == 0
    cfgs = {"en": approvals.auto_cfg("youtube-en"), "es": approvals.auto_cfg("youtube-es")}
    items = [{"slug": "pc-a", "en": [DAY, "9:00 PM"], "es": [DAY, "9:15 PM"]}]
    assert doctor.lane_line(items, DAY, cfgs, lanes.is_lane_slug)[0] == []
    assert "ES 9:15 PM" in doctor.lane_line([{**items[0], "es": None}], DAY, cfgs, lanes.is_lane_slug)[0][0]
    assert doctor.lane_line([], DAY, {"en": {}, "es": {}}, lanes.is_lane_slug) == ([], [])


def test_no_subscriber_alert_and_no_instagram_place(tmp_path):
    from studio import ship, youtube_upload
    f = tmp_path / "v.mp4"
    f.write_bytes(b"x")
    for notify in (True, False):
        urls = []

        def req(method, url, *a, **k):
            urls.append(url)
            return {"id": "x"}, {"Location": "https://upload"}
        with mock.patch.object(youtube_upload, "req", req):
            youtube_upload.upload("t", f, "T", "D", [], "2027-01-05T02:00:00Z", notify=notify)
        assert ("notifySubscribers=false" in urls[0]) is not notify
    for name in ("youtube_upload.py", "youtube_es.py"):   # both channels pass it on
        assert 'notify=not (ep.get("lane") or ep.get("trial"))' in (ROOT / "studio" / name).read_text()
    (tmp_path / "episodes").mkdir()
    (tmp_path / "content" / "learn").mkdir(parents=True)
    for s, x in (("pc-a", {"lane": "computer"}), ("map-a", {})):
        (tmp_path / "episodes" / f"{s}.json").write_text(json.dumps({"slug": s, **x}))
    with mock.patch.object(ship, "ROOT", tmp_path):
        ship.queue_reels(tmp_path / "episodes" / "pc-a.json", "uploading short: T  -> 9:00 PM ET", DAY)
        assert not (tmp_path / "content" / "learn" / "reels_queue.json").exists()
        ship.queue_reels(tmp_path / "episodes" / "map-a.json", "uploading short: T  -> 8:00 AM ET", DAY)
        assert "map-a" in (tmp_path / "content" / "learn" / "reels_queue.json").read_text()
