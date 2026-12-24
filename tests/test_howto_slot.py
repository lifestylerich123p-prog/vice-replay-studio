"""Owner Dec 23 (decision howto-daily-dec23): each channel gets ONE dedicated How-To slot a day on top of its routine
slots. The publishing and booking path must support it: the gate (studio/approvals.py) takes only a How-To there with
its own daily cap, booking (studio.schedule / studio.reserve) never puts anything else there, the backup publisher
(studio.fallback) applies the same checks, the uploader (studio.spend) and every report show it.

Every test runs on temp configs, queues and stores (never the live publishing state). The How-To slot times used here
(EN 2:15 PM, ES 4:45 PM) differ from the live config on purpose: the code must read them from the config."""
import datetime as dt
import io
import json
import sys
from pathlib import Path
from unittest import mock

import pytest

from studio import approvals as ap
from tests.test_approvals import NOW, SLOT, world  # noqa: F401  (pytest fixture)

EN_H, ES_H = "2:15 PM", "4:45 PM"
HOWTO_DAY = SLOT[0]                     # 2026-11-28, the world fixture's slot day
HSLOT = (HOWTO_DAY, EN_H)


def channel(on=True, en_h=(EN_H,), es_h=(ES_H,), per_day=1, minimum=7):
    return {"auto_publish": {"on": True, "max_per_day": 2, "slots": ["8:00 AM", "6:00 PM"], "howto_slots": list(en_h)},
            "auto_publish_es": {"on": True, "max_per_day": 2, "slots": ["12:30 PM", "7:00 PM"], "howto_slots": list(es_h)},
            "howto": {"on": on, "category": "how-to", "per_day": per_day,
                      "reserve_minimum": {"en": minimum, "es": minimum}}}


@pytest.fixture
def cfgfile(tmp_path, monkeypatch):
    """approvals.CONFIG -> a temp config with the How-To block (other modules read the gate's config through it)."""
    p = tmp_path / "channel-howto.json"
    p.write_text(json.dumps(channel()))
    monkeypatch.setattr(ap, "CONFIG", p)
    return p


def _project(root, episodes, config=None, queue=None):
    """A temp project tree: config/channel.json, episodes/<slug>.json ({slug: category or None}), the queue."""
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "config" / "channel.json").write_text(json.dumps(config or channel()))
    (root / "episodes").mkdir(exist_ok=True)
    for slug, cat in episodes.items():
        ep = {"slug": slug, "short": [{"text": "x"}]}
        if cat:
            ep["category"] = cat
        (root / "episodes" / f"{slug}.json").write_text(json.dumps(ep))
    learn = root / "content" / "learn"
    learn.mkdir(parents=True, exist_ok=True)
    (learn / "approved_queue.json").write_text(json.dumps(queue or {"items": []}))
    (learn / "uploads.json").write_text("{}")
    (learn / "uploads-es.json").write_text("{}")
    return root


# ---- 1. approvals.auto_cfg: routine + How-To slots, two caps --------------------------------------------------------

def test_auto_cfg_adds_the_howto_slot_from_the_config(cfgfile):
    en, es = ap.auto_cfg("youtube-en"), ap.auto_cfg("youtube-es")
    assert en["slots"] == ["8:00 AM", "6:00 PM", EN_H] and en["routine_slots"] == ["8:00 AM", "6:00 PM"]
    assert en["howto_slots"] == [EN_H] and en["howto_per_day"] == 1 and en["max_per_day"] == 2
    assert es["slots"] == ["12:30 PM", "7:00 PM", ES_H] and es["howto_slots"] == [ES_H]
    assert ap.cfg_line(en) == f"max 2/day + 1 How-To at {EN_H}"


def test_auto_cfg_without_the_howto_block_is_unchanged(cfgfile):
    cfgfile.write_text(json.dumps(channel(on=False)))
    en = ap.auto_cfg("youtube-en")
    assert en["slots"] == ["8:00 AM", "6:00 PM"] and en["howto_slots"] == [] and en["howto_per_day"] == 0
    assert ap.cfg_line(en) == "max 2/day"
    cfgfile.write_text(json.dumps({"auto_publish": {"on": True}}))  # old config: defaults, no How-To slot
    assert ap.auto_cfg("youtube-en")["slots"] == ["8:00 AM", "6:00 PM"]


def test_a_time_that_is_also_routine_stays_routine_and_is_not_duplicated(cfgfile):
    cfgfile.write_text(json.dumps(channel(en_h=("8:00 AM", EN_H, EN_H))))
    en = ap.auto_cfg("youtube-en")
    assert en["slots"] == ["8:00 AM", "6:00 PM", EN_H] and en["howto_slots"] == [EN_H]
    assert ap.slot_kind("8:00 AM", en) == "routine" and ap.slot_kind(EN_H, en) == "howto"


def test_howto_slot_problem_names_the_channel_and_the_routine_slots(cfgfile):
    why = ap.howto_slot_problem({"category": "map"}, "youtube-es", ES_H)
    assert ap.HOWTO_ONLY in why and "Spanish channel" in why and "12:30 PM / 7:00 PM" in why
    assert ap.howto_slot_problem({"category": "how-to"}, "youtube-es", ES_H) == ""
    assert ap.howto_slot_problem({"category": "map"}, "youtube-es", "12:30 PM") == ""


# ---- 2. the gate at the How-To slot ----------------------------------------------------------------------------------

def _gate_world(world, category=None):  # noqa: F811
    ap.CONFIG.write_text(json.dumps(channel()))
    if category is not None:
        ep = json.loads(world["ep"].read_text())
        ep["category"] = category
        world["ep"].write_text(json.dumps(ep))
        (world["out"] / "gta6-x-short.mp4").touch()  # the render stays newer than the episode


def _other(slug, slot, kind=None, state="AUTO_APPROVED", platform="youtube-en"):
    rec = {"slug": slug, "item": "short", "platform": platform, "state": state, "publish": list(slot)}
    if kind:
        rec["slot_kind"] = kind
    return {ap.key_of(slug, "short", platform): rec}


def _store(*recs):
    d = {}
    for r in recs:
        d.update(r)
    ap.STORE.write_text(json.dumps(d))


def test_a_non_howto_at_the_howto_slot_needs_review(world):  # noqa: F811
    _gate_world(world)
    r = ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)
    assert r["state"] == "NEEDS_REVIEW"
    assert any(ap.HOWTO_ONLY in x and "category" in x for x in r["reviews"]), r["reviews"]
    with pytest.raises(ap.Blocked):
        ap.require("gta6-x", "short", "youtube-en", publish=HSLOT, now=NOW)


def test_a_howto_at_the_howto_slot_passes_and_records_its_kind(world):  # noqa: F811
    _gate_world(world, "how-to")
    r = ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)
    assert r["state"] == "AUTO_APPROVED", r["blockers"] + r["reviews"]
    assert json.loads(ap.STORE.read_text())["gta6-x:short:youtube-en"]["slot_kind"] == "howto"
    ap.require("gta6-x", "short", "youtube-en", publish=HSLOT, now=NOW)


def test_a_howto_at_a_routine_slot_is_fine_and_counts_as_routine(world):  # noqa: F811
    _gate_world(world, "how-to")
    r = ap.evaluate(world["ep"], "short", "youtube-en", SLOT, now=NOW)
    assert r["state"] == "AUTO_APPROVED", r["blockers"] + r["reviews"]
    assert json.loads(ap.STORE.read_text())["gta6-x:short:youtube-en"]["slot_kind"] == "routine"


def test_the_howto_slot_has_its_own_cap_apart_from_the_routine_cap(world):  # noqa: F811
    _gate_world(world, "how-to")
    # two routine Shorts that day: the routine cap is full, the How-To slot is not
    _store(_other("a", (HOWTO_DAY, "8:00 AM"), "routine"), _other("b", (HOWTO_DAY, "6:00 PM"), "routine"))
    assert ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)["state"] == "AUTO_APPROVED"
    r = ap.evaluate(world["ep"], "short", "youtube-en", SLOT, now=NOW)
    assert r["state"] == "NEEDS_REVIEW" and any("already 2 auto-published Shorts" in x for x in r["reviews"])


def test_a_second_howto_at_the_howto_slot_the_same_day_is_held(world):  # noqa: F811
    _gate_world(world, "how-to")
    _store(_other("h1", HSLOT, "howto"))
    r = ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)
    assert r["state"] == "NEEDS_REVIEW"
    assert any("How-To Short(s) at the How-To slot" in x and "(max 1)" in x for x in r["reviews"]), r["reviews"]
    # a record from before slot_kind existed counts by its slot's time
    _store(_other("h1", HSLOT))
    assert ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)["state"] == "NEEDS_REVIEW"


def test_a_howto_slot_record_never_fills_the_routine_cap(world):  # noqa: F811
    _gate_world(world)
    _store(_other("a", (HOWTO_DAY, "6:00 PM"), "routine"), _other("h1", HSLOT, "howto"))
    assert ap.evaluate(world["ep"], "short", "youtube-en", SLOT, now=NOW)["state"] == "AUTO_APPROVED"
    # a How-To that ran at a routine slot counts toward the routine cap
    _store(_other("a", (HOWTO_DAY, "6:00 PM"), "routine"), _other("h2", (HOWTO_DAY, "8:00 AM"), "routine"))
    assert ap.evaluate(world["ep"], "short", "youtube-en", SLOT, now=NOW)["state"] == "NEEDS_REVIEW"


def test_caps_are_counted_per_platform(world):  # noqa: F811
    _gate_world(world, "how-to")
    _store(_other("es1", (HOWTO_DAY, EN_H), "howto", platform="youtube-es"))
    assert ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)["state"] == "AUTO_APPROVED"


def test_require_refuses_a_howto_slot_approval_whose_episode_is_no_longer_a_howto(world):  # noqa: F811
    _gate_world(world, "how-to")
    assert ap.evaluate(world["ep"], "short", "youtube-en", HSLOT, now=NOW)["state"] == "AUTO_APPROVED"
    ep = json.loads(world["ep"].read_text())
    ep["category"] = "map"  # the YouTube fingerprint does not cover "category"
    world["ep"].write_text(json.dumps(ep))
    with pytest.raises(ap.Blocked, match="no longer a How-To"):
        ap.require("gta6-x", "short", "youtube-en", publish=HSLOT, now=NOW)
    assert json.loads(ap.STORE.read_text())["gta6-x:short:youtube-en"]["state"] == "NEEDS_REVIEW"


def test_the_gate_status_line_names_the_howto_slot(world, capsys):  # noqa: F811
    _gate_world(world)
    with mock.patch.object(sys, "argv", ["approvals", "status"]):
        ap.main()
    assert f"max 2/day + 1 How-To at {EN_H}" in capsys.readouterr().out


def test_a_long_video_never_takes_the_howto_slot(tmp_path, monkeypatch):
    from studio import longform as lf
    cfg = channel(en_h=("12:00 PM",))
    cfg["auto_publish_longform"] = {"on": True, "slots": ["7:00 AM", "12:00 PM"]}
    _project(tmp_path, {"long-x": "how-to"}, cfg)
    monkeypatch.setattr(ap, "CONFIG", tmp_path / "config" / "channel.json")
    for name, f in (("ROOT", tmp_path), ("STORE", tmp_path / "a.json"), ("FACTS", tmp_path / "f.json"),
                    ("TESTS", tmp_path / "t.json")):
        monkeypatch.setattr(ap, name, f)
    now = dt.datetime(2026, 12, 23, 9, 0, tzinfo=ap.ET)
    ep = tmp_path / "episodes" / "long-x.json"
    _, review, _ = lf.checks(ep, ("2026-12-24", "12:00 PM"), now, False, {})
    assert any(ap.HOWTO_ONLY in x and "long videos never take it" in x for x in review), review
    _, review, _ = lf.checks(ep, ("2026-12-24", "7:00 AM"), now, False, {})
    assert not any(ap.HOWTO_ONLY in x for x in review)


# ---- 3. studio.schedule: routine vs How-To placement -----------------------------------------------------------------

@pytest.fixture
def sched(tmp_path, monkeypatch, cfgfile):
    from studio import schedule
    _project(tmp_path, {"tut-a": "how-to", "tut-b": "how-to", "map-a": "map", "map-b": "map", "map-c": "map"})
    monkeypatch.setattr(schedule, "ROOT", tmp_path)
    return schedule


SNOW = dt.datetime(2026, 12, 23, 20, 0, tzinfo=ap.ET)


def _day(n):
    return (SNOW.date() + dt.timedelta(days=n)).isoformat()


def test_place_howto_takes_the_first_empty_howto_slot_and_never_moves_a_booking(sched):
    held = {"slug": "tut-b", "item": "short", "en": [_day(1), EN_H]}
    q = {"items": [held]}
    r = sched.place("tut-a", "en", now=SNOW, queue=q, uploaded=set(), store={}, write=False, kind="howto")
    assert r["placed"]["en"] == [_day(2), EN_H] and r["moved"] is None
    assert held["en"] == [_day(1), EN_H]
    r = sched.place("tut-a", "es", now=SNOW, queue=q, uploaded=set(), store={}, write=False, kind="howto")
    assert r["placed"]["es"] == [_day(1), ES_H]


def test_place_howto_refuses_what_may_not_take_the_slot(sched):
    q = {"items": []}
    with pytest.raises(ValueError, match="not a How-To"):
        sched.place("map-a", "en", now=SNOW, queue=q, uploaded=set(), store={}, write=False, kind="howto")
    with pytest.raises(ValueError, match="already uploaded"):
        sched.place("tut-a", "en", now=SNOW, queue=q, uploaded={("tut-a", "short")}, store={}, write=False, kind="howto")
    q = {"items": [{"slug": "tut-a", "item": "short", "en": [_day(3), "8:00 AM"]}]}
    store = {ap.key_of("tut-a", "short", "youtube-en"): {"state": "AUTO_APPROVED"}}
    with pytest.raises(ValueError, match="bound to it"):
        sched.place("tut-a", "en", now=SNOW, queue=q, uploaded=set(), store=store, write=False, kind="howto")
    full = {"items": [{"slug": f"t{d}", "item": "short", "en": [_day(d), EN_H]} for d in range(1, 4)]}
    with pytest.raises(ValueError, match="no free en How-To slot"):
        sched.place("tut-a", "en", within=3, now=SNOW, queue=full, uploaded=set(), store={}, write=False, kind="howto")
    with pytest.raises(ValueError, match="kind must be"):
        sched.place("tut-a", "en", now=SNOW, queue={"items": []}, uploaded=set(), store={}, write=False, kind="x")


def test_place_howto_needs_a_configured_howto_slot(sched, cfgfile):
    cfgfile.write_text(json.dumps(channel(on=False)))
    with pytest.raises(ValueError, match="no en How-To slot configured"):
        sched.place("tut-a", "en", now=SNOW, queue={"items": []}, uploaded=set(), store={}, write=False, kind="howto")


def test_routine_place_never_lands_in_the_howto_slot(sched):
    # every routine slot of days 1-3 taken by finished (uploaded) Shorts; the How-To slots stay empty
    items = [{"slug": f"u{d}{t}", "item": "short", "en": [_day(d), t]} for d in range(1, 4) for t in ("8:00 AM", "6:00 PM")]
    up = {(i["slug"], "short") for i in items}
    for slug in ("map-a", "tut-a"):  # How-To or not: a routine placement takes routine slots only
        q = {"items": [dict(i) for i in items]}
        r = sched.place(slug, "en", now=SNOW, queue=q, uploaded=up, store={}, write=False, shares={}, targets={"x": 0})
        assert r["placed"]["en"] == [_day(4), "8:00 AM"], r


def test_routine_place_never_moves_a_booking_into_the_howto_slot(sched):
    # a weaker experiment at a routine slot makes way; it must be re-booked at a ROUTINE slot after the window, here
    # day 3 8:00 AM: day 2's routine slots are full and its How-To slot (empty) is never offered
    done = [{"slug": f"d{d}-{t}", "item": "short", "en": [_day(d), t]}
            for d, t in ((1, "6:00 PM"), (2, "8:00 AM"), (2, "6:00 PM"))]
    q = {"items": [{"slug": "map-b", "item": "short", "priority": "experiment", "en": [_day(1), "8:00 AM"]}] + done}
    r = sched.place("map-a", "en", priority="evergreen", within=1, now=SNOW, queue=q,
                    uploaded={(i["slug"], "short") for i in done}, store={}, write=False, shares={"map": 0},
                    targets={"map": 50})
    assert r["placed"]["en"] == [_day(1), "8:00 AM"]
    assert r["moved"]["slug"] == "map-b" and r["moved"]["en"] == [_day(3), "8:00 AM"]


def test_swap_refuses_a_non_howto_into_the_howto_slot(sched):
    q = {"items": [{"slug": "map-a", "item": "short", "en": [_day(2), "8:00 AM"]},
                   {"slug": "tut-a", "item": "short", "en": [_day(3), EN_H]},
                   {"slug": "tut-b", "item": "short", "en": [_day(4), "6:00 PM"]}]}
    naive = SNOW.replace(tzinfo=None)
    with pytest.raises(ValueError, match="not a How-To"):
        sched.swap("map-a", "tut-a", "en", "time-sensitive patch window", queue=q, uploaded=set(), store={},
                   write=False, now=naive, log=[], kind="patch", evidence="patch notes 1.02")
    assert q["items"][0]["en"] == [_day(2), "8:00 AM"]
    sched.swap("tut-b", "tut-a", "en", "time-sensitive patch window", queue=q, uploaded=set(), store={},
               write=False, now=naive, log=[], kind="patch", evidence="patch notes 1.02")
    assert q["items"][2]["en"] == [_day(3), EN_H] and q["items"][1]["en"] == [_day(4), "6:00 PM"]


def test_schedule_cli_passes_the_kind(sched):
    from studio import publock
    seen = {}

    def place(slug, lang, priority, within, free_only=False, kind="routine"):
        seen.update(slug=slug, lang=lang, kind=kind)
        return {"placed": {lang: [_day(1), ES_H]}, "moved": None}

    with mock.patch.object(publock, "require_fresh", lambda *a, **k: None), mock.patch.object(sched, "place", place), \
         mock.patch("sys.stdout", new_callable=io.StringIO):
        sched.main(["place", "tut-a", "--lang", "es", "--kind", "howto"])
    assert seen == {"slug": "tut-a", "lang": "es", "kind": "howto"}


# ---- 4. studio.reserve: the How-To slot, How-To reserves, runway -----------------------------------------------------

@pytest.fixture
def res(tmp_path, monkeypatch):
    from studio import quota, reserve
    _project(tmp_path, {"tut-a": "how-to", "tut-b": "how-to", "map-a": "map"})
    monkeypatch.setattr(reserve, "ROOT", tmp_path)
    monkeypatch.setattr(quota, "ROOT", tmp_path)
    monkeypatch.setattr(reserve, "STORE", tmp_path / "content" / "learn" / "reserves.json")
    monkeypatch.setattr(reserve, "QUEUE", tmp_path / "content" / "learn" / "approved_queue.json")
    monkeypatch.setattr(reserve, "JOURNAL", tmp_path / "content" / "learn" / "reserve-journal.jsonl")
    return reserve


def test_reserve_place_refuses_a_non_howto_at_the_howto_slot_before_any_work(res):
    with mock.patch.object(res, "plan_queue", side_effect=AssertionError("must stop before planning")):
        with pytest.raises(SystemExit, match=r"is the How-To slot \(EN\).*map-a is not one.*8:00 AM / 6:00 PM"):
            res.place("map-a", "en", slot=("2026-12-30", EN_H))
        with pytest.raises(SystemExit, match=r"is the How-To slot \(ES\)"):
            res.place("map-a", "es", slot=("2026-12-30", ES_H))
    q_before = res.QUEUE.read_text()
    # a How-To reserve gets past the How-To check (the normal placement work follows)
    with mock.patch.object(res, "plan_queue", side_effect=RuntimeError("reached planning")):
        with pytest.raises(RuntimeError, match="reached planning"):
            res.place("tut-a", "en", slot=("2026-12-30", EN_H))
    assert res.QUEUE.read_text() == q_before


def test_parking_slot_stays_a_routine_slot(res):
    day, t = res.parking_slot("en", today=dt.date(2026, 12, 23), queue={"items": []})
    assert t == "8:00 AM"
    assert res.parking_slot("es", today=dt.date(2026, 12, 23), queue={"items": []})[1] == "12:30 PM"


def test_howto_reserve_counts_and_summary(res, tmp_path):
    elig = {"en": ["tut-a", "tut-b", "map-a"], "es": ["map-a"]}
    assert res.howto_eligible_slugs("en", eligible=elig, root=tmp_path) == {"tut-a", "tut-b"}
    assert res.howto_counts(eligible=elig, root=tmp_path) == {"en": 2, "es": 0}
    assert res.howto_minimum(tmp_path) == {"en": 7, "es": 7}
    line = res.howto_summary_line({"en": 8, "es": 2}, {"en": 7, "es": 7})
    assert line.startswith("how-to reserves: EN 8 / ES 2 (minimum 7)") and "BELOW MINIMUM: ES needs 5" in line
    assert "BELOW" not in res.howto_summary_line({"en": 7, "es": 9}, {"en": 7, "es": 7})


def test_howto_brief_line_reads_a_fresh_full_check(res, tmp_path):
    check = tmp_path / "reserve-check.json"
    now = dt.datetime(2026, 12, 23, 22, 0, tzinfo=dt.timezone.utc)
    check.write_text(json.dumps({"at": "2026-12-23T21:00:00+00:00", "eligible": {"en": ["tut-a"], "es": []}}))
    line = res.howto_brief_line(tmp_path, now=now, check=check)
    assert line.startswith("how-to reserves: EN 1 / ES 0 (minimum 7)") and "[full check" in line


def _list_main(res, rows, howto_min, argv=("reserve", "list", "--check")):
    rw = {lang: {"covered_slots": 6, "days_of_cover": 2.0, "first_gap": None, "reserves_used": 0} for lang in ("en", "es")}
    with mock.patch.object(res, "listing", lambda queue=None: rows), \
         mock.patch.object(res, "CHECK", res.ROOT / "reserve-check.json"), \
         mock.patch.object(res, "runway_now", lambda elig, now=None, root=None: rw), \
         mock.patch.object(res, "minimum", lambda root=None: {"en": 0, "es": 0}), \
         mock.patch.object(res, "howto_minimum", lambda root=None: howto_min), \
         mock.patch.object(res, "strays_now", lambda: ("ok", "strays: none")), \
         mock.patch.object(res, "backup_listing", lambda rows: ({}, "backup-checkable reserves: TEST")), \
         mock.patch.object(sys, "argv", list(argv)), mock.patch("sys.stdout", new_callable=io.StringIO) as out:
        code = 0
        try:
            res.main()
        except SystemExit as e:
            code = e.code
    return code, out.getvalue(), json.loads((res.ROOT / "reserve-check.json").read_text())


def test_reserve_list_check_fails_when_howto_reserves_are_below_their_minimum(res):
    rows = [("tut-a:en", []), ("map-a:en", [])]
    code, out, saved = _list_main(res, rows, {"en": 2, "es": 0})
    assert code == 1 and "how-to reserves: EN 1 / ES 0" in out and "BELOW MINIMUM: EN needs 1" in out
    assert saved["howto"] == {"en": 1, "es": 0}
    code, out, _ = _list_main(res, rows, {"en": 1, "es": 0})
    assert code == 0


def test_runway_counts_every_slot_and_the_howto_slot_takes_only_howto_reserves(res):
    from studio import fallback
    ch = channel()
    times, ht = fallback.slot_times(ch), fallback.howto_times(ch)
    assert times["en"] == ["8:00 AM", "6:00 PM", EN_H] and ht == {"en": [EN_H], "es": [ES_H]}
    reserves = {"reserves": {"map-a:en": {"registered": "1"}, "map-b:en": {"registered": "2"}}}
    now = dt.datetime(2026, 12, 23, 6, 0, tzinfo=ap.ET)
    rw = res.runway({"items": []}, {}, reserves, {"en": ["map-a", "map-b"], "es": []}, now, times, days=3,
                    howto_times=ht, is_howto=lambda s: s.startswith("tut"))
    # 8:00 AM map-a, then the How-To slot: no How-To reserve -> the first gap (never a weaker Short there)
    assert rw["en"]["first_gap"] == ["2026-12-23", EN_H] and rw["en"]["covered_slots"] == 1
    text = res.runway_text(rw, per_day={"en": 3, "es": 3})
    assert "3 a day" in text and "first gap Dec 23 2:15 PM" in text
    assert res.slots_a_day(res.ROOT) == {"en": 3, "es": 3}
    rw = {"en": {"days_of_cover": 26 / 3, "first_gap": None}, "es": {"days_of_cover": 8 / 3, "first_gap": None}}
    assert "EN 8.7 days of cover" in res.runway_text(rw, per_day={"en": 3, "es": 3})


# ---- 5. studio.fallback: same slots, same checks -------------------------------------------------------------------

def test_fallback_slots_come_from_the_config_and_default_routine_slots_too():
    from studio import fallback
    no_routine = {"auto_publish": {"howto_slots": [EN_H]}, "auto_publish_es": {"howto_slots": [ES_H]},
                  "howto": {"on": True}}
    assert fallback.slot_times(no_routine) == {"en": fallback.DEFAULT_SLOTS["en"] + [EN_H],
                                               "es": fallback.DEFAULT_SLOTS["es"] + [ES_H]}
    assert fallback.howto_times(channel(on=False)) == {"en": [], "es": []}


def test_fallback_timeline_howto_slot_takes_a_howto_reserve_routine_prefers_the_others():
    from studio import fallback
    now = dt.datetime(2026, 12, 23, 6, 0, tzinfo=ap.ET)
    reserves = {"reserves": {"tut-a:en": {"registered": "1"}, "map-a:en": {"registered": "2"},
                             "map-b:en": {"registered": "3"}}}
    times = {"en": ["8:00 AM", "6:00 PM", EN_H], "es": ["12:30 PM", "7:00 PM", ES_H]}
    tl = fallback.timeline({"items": []}, {}, reserves, now.date(), 1, now, times, None,
                           {"en": [EN_H], "es": [ES_H]}, lambda s: s.startswith("tut"))
    rows = {r["slot"][1]: r for r in tl["en"]}
    assert rows[EN_H]["slug"] == "tut-a" and rows[EN_H]["howto"] is True
    assert rows["8:00 AM"]["slug"] == "map-a" and rows["6:00 PM"]["slug"] == "map-b"
    assert fallback.cover(tl["en"], 3) == (3, 1.0)
    # no How-To reserve left: the How-To slot is a gap even with routine reserves to spare
    tl = fallback.timeline({"items": []}, {}, {"reserves": {"map-a:en": {}, "map-b:en": {}, "map-c:en": {}}},
                           now.date(), 1, now, times, None, {"en": [EN_H], "es": [ES_H]}, lambda s: False)
    assert {r["slot"][1]: r["kind"] for r in tl["en"]} == {"8:00 AM": "reserve", EN_H: "gap", "6:00 PM": "reserve"}


def test_fallback_holds_the_gate_reason_for_a_non_howto_at_the_howto_slot(cfgfile):
    from studio import fallback
    why = ap.howto_slot_problem({"category": "map"}, "youtube-en", EN_H)
    steps, holds = fallback.classify([], [why])
    assert steps == [] and holds == [why]  # never a step the fallback could "fix" itself


# ---- 6. studio.spend + Instagram Reel -----------------------------------------------------------------------------

def test_spend_labels_the_howto_slot_and_spanish_winners_stay_routine(cfgfile):
    from studio import spend
    assert spend.slot_label(["2026-12-24", EN_H], "en") == f"2026-12-24 {EN_H} (How-To)"
    assert spend.slot_label(["2026-12-24", "8:00 AM"], "en") == "2026-12-24 8:00 AM"
    assert spend.slot_label(["2026-12-24", ES_H], "es").endswith("(How-To)")
    assert spend.es_times() == ("12:30 PM", "7:00 PM")


def test_spend_uploads_howto_slot_items_like_any_slot(monkeypatch, tmp_path):
    from studio import spend
    from tests.test_spend import NOW as SPEND_NOW, _sim
    q = [{"slug": "howto-en", "item": "short", "en": ["2026-11-29", EN_H]},
         {"slug": "howto-es", "item": "short", "es_only": True, "es": ["2026-11-29", ES_H]},
         {"slug": "weeks-out", "item": "short", "en": ["2026-12-16", EN_H]}]
    reg = set()
    calls, run = _sim(monkeypatch, tmp_path, reg)
    items = [(it, bool(it.get("en")) and not it.get("es_only"), bool(it.get("es"))) for it in q]
    r = spend.upload(now=SPEND_NOW, run=run, clock=lambda: 0.0, items=items)
    assert reg == {"howto-en", "howto-es"} and r["later"] == 1
    up = [c for c in calls if "--upload" in c or "--approve" in c]
    assert any(EN_H in c for c in up) and any(ES_H in c for c in up)


def test_an_english_howto_gets_its_reel_five_minutes_after_the_slot(tmp_path, monkeypatch):
    from studio import ship
    _project(tmp_path, {"howto-en": "how-to"})
    monkeypatch.setattr(ship, "ROOT", tmp_path)
    with mock.patch("sys.stdout", new_callable=io.StringIO):
        ship.queue_reels(tmp_path / "episodes" / "howto-en.json", f"uploading short: GTA 6 how to x  ->  {EN_H} ET",
                         date="2026-12-24", uploaded={"short"})
    q = json.loads((tmp_path / "content" / "learn" / "reels_queue.json").read_text())
    assert q == [{"at": "2026-12-24 14:20", "episode": "episodes/howto-en.json", "item": "short"}]


# ---- 7. reports: quota, calcheck, brief, status/cycle, doctor ------------------------------------------------------

def test_quota_routine_howto_and_labels(tmp_path, monkeypatch):
    from studio import quota
    _project(tmp_path, {})
    monkeypatch.setattr(quota, "ROOT", tmp_path)
    assert quota.routine_slots("en") == ("8:00 AM", "6:00 PM") and quota.howto_slots("en") == (EN_H,)
    assert quota.gate_slots("es") == ("12:30 PM", "7:00 PM", ES_H) and quota.gate_slots("es")[0] == "12:30 PM"
    assert quota.label(EN_H) == f"{EN_H} (How-To)" and quota.label("8:00 AM") == "8:00 AM"
    assert quota.label(ES_H, "es") == f"{ES_H} (How-To)"
    assert EN_H in quota.slots_for(dt.date(2026, 12, 24), "en")


def test_calcheck_flags_a_non_howto_at_the_howto_slot(tmp_path, monkeypatch, cfgfile):
    from studio import calcheck
    _project(tmp_path, {"tut-a": "how-to", "map-a": "map"})
    monkeypatch.setattr(calcheck, "ROOT", tmp_path)
    now = dt.datetime(2026, 12, 23, 9, 0, tzinfo=ap.ET)
    q = {"items": [{"slug": "map-a", "item": "short", "en": ["2026-12-24", EN_H]},
                   {"slug": "tut-a", "item": "short", "es": ["2026-12-24", ES_H]}]}
    problems = calcheck.check(queue=q, store={}, now=now)[0]
    hits = [p for p in problems if "is the How-To slot" in p]
    assert len(hits) == 1 and "map-a (en)" in hits[0] and "not a How-To" in hits[0], problems
    assert not any("not an auto-publishing slot" in p or "not a gate slot" in p for p in problems if "tut-a" in p)


def test_brief_names_the_howto_slot_and_tags_its_bookings(tmp_path):
    from studio import brief, everygen_claim
    _project(tmp_path, {}, queue={"items": [{"slug": "tut-a", "item": "short", "en": ["2026-12-24", EN_H]},
                                            {"slug": "map-a", "item": "short", "en": ["2026-12-24", "8:00 AM"]}]})
    with mock.patch.object(everygen_claim, "fetch_ledger", side_effect=AssertionError("the brief must stay local")):
        out = brief.lines(root=tmp_path, now=dt.datetime(2026, 12, 23, 9, 0, tzinfo=brief.ET))
    text = "\n".join(out)
    assert f"- EN auto-publish: on, max 2/day + 1 How-To at {EN_H}" in text
    assert f"- ES auto-publish: on, max 2/day + 1 How-To at {ES_H}" in text
    assert "12-24 14:15 EN How-To tut-a" in text and "12-24 08:00 EN map-a" in text
    _project(tmp_path, {}, config=channel(on=False))
    out = brief.lines(root=tmp_path, now=dt.datetime(2026, 12, 23, 9, 0, tzinfo=brief.ET))
    assert any(x.startswith("- EN auto-publish: on, max 2/day") and "How-To" not in x for x in out)


def test_cycle_howto_row_is_report_only():
    from studio import cycle
    hs = {"en": [EN_H], "es": [ES_H]}
    is_h = lambda s: s.startswith("tut")  # noqa: E731
    items = [("tut-a", "en", ["2026-12-24", EN_H]), ("tut-b", "es", ["2026-12-24", ES_H])]
    assert cycle.howto_row("2026-12-24", items, hs, is_h)[1] == "PASS"
    name, level, ev = cycle.howto_row("2026-12-24", [("map-a", "en", ["2026-12-24", EN_H])], hs, is_h)
    assert name == "How-To slot" and level == "WARN" and "map-a is NOT a How-To" in ev and f"ES {ES_H}: empty" in ev
    assert cycle.howto_row("2026-12-24", [], {"en": [], "es": []}, is_h)[1] == "n/a"
    assert cycle.verdict([("How-To slot", "WARN", "x")]) == cycle.verdict([])


def test_doctor_warns_on_tomorrows_empty_howto_slot_and_low_howto_reserves():
    from studio import doctor
    cfgs = {"en": {"howto_slots": [EN_H]}, "es": {"howto_slots": [ES_H]}}
    eps = {"tut-a": {"category": "how-to"}, "map-a": {"category": "map"}}
    is_h = lambda ep: ep.get("category") == "how-to"  # noqa: E731
    items = [{"slug": "tut-a", "item": "short", "en": ["2026-12-24", EN_H]},
             {"slug": "map-a", "item": "short", "es": ["2026-12-24", ES_H]}]
    assert doctor.howto_slot_gaps(items, eps.__getitem__, "2026-12-24", cfgs, is_h) == [f"ES {ES_H} (map-a is not a How-To)"]
    warn, ok = doctor.howto_lines(items, eps.__getitem__, "2026-12-24", cfgs, is_h,
                                  "how-to reserves: EN 8 / ES 2 (minimum 7)  BELOW MINIMUM: ES needs 5")
    assert len(warn) == 2 and "No How-To booked tomorrow" in warn[0] and "BELOW MINIMUM" in warn[1]
    items[1]["slug"] = "tut-a"
    warn, ok = doctor.howto_lines(items, eps.__getitem__, "2026-12-24", cfgs, is_h, "how-to reserves: EN 8 / ES 7 (minimum 7)")
    assert warn == [] and len(ok) == 2
    assert doctor.howto_lines([], eps.__getitem__, "2026-12-24", {"en": {}, "es": {}}, is_h, "x") == ([], [])


# ---- 8. studio.mix: shares over the routine slots only -------------------------------------------------------------

def test_mix_shares_count_routine_slots_and_howto_bookings_apart(tmp_path, monkeypatch, cfgfile):
    from studio import mix
    q = {"items": [{"slug": "tut-a", "item": "short", "en": ["2026-12-24", EN_H]},
                   {"slug": "map-a", "item": "short", "en": ["2026-12-24", "8:00 AM"]},
                   {"slug": "tut-b", "item": "short", "es": ["2026-12-24", ES_H]}]}
    _project(tmp_path, {"tut-a": "how-to", "tut-b": "how-to", "map-a": "map"}, queue=q)
    monkeypatch.setattr(mix, "ROOT", tmp_path)
    monkeypatch.setattr(mix, "category", lambda ep: ep.get("category"))
    now = dt.datetime(2026, 12, 23, 9, 0)
    assert dict(mix.booked(14, now)["en"]) == {"map": 1} and dict(mix.booked(14, now)["es"]) == {}
    assert dict(mix.booked(14, now, slots="howto")["en"]) == {"how-to": 1}
    assert dict(mix.booked(14, now, slots="howto")["es"]) == {"how-to": 1}
    assert sum(mix.booked(14, now, slots="all")["en"].values()) == 2
    real = mix.booked  # Dec 24: main() reads today's date; without this the test failed from Dec 25 on (clock-shift CI job)
    monkeypatch.setattr(mix, "booked", lambda **kw: real(now=now, **kw))
    with mock.patch.object(mix, "targets", lambda: {"map": 100}), mock.patch("sys.stdout", new_callable=io.StringIO) as out:
        mix.main()
    assert "How-To slot bookings (not in the mix shares): 1" in out.getvalue()
