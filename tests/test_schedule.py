"""Phase 4 #3/#11: a verified high-priority item takes a weaker unproduced item's slot; uploaded, scheduled and
gate-approved items never move (studio/schedule.py)."""
import datetime as dt
import unittest

import pytest

from studio import approvals, schedule

_AUTO_CFG = approvals.auto_cfg


@pytest.fixture(autouse=True)
def _usual_hours(monkeypatch):
    """Dec 29: these tests are about moving Shorts, not about today's posting hours (the owner's 10 AM test changed them)."""
    def cfg(platform, *a, **k):
        c = dict(_AUTO_CFG(platform, *a, **k))
        if platform == "youtube-en":
            swap = {"10:00 AM": "6:00 PM"}
            c["slots"], c["routine_slots"] = ([swap.get(t, t) for t in c[x]] for x in ("slots", "routine_slots"))
        c["slots"] = [t for t in c["slots"] if t not in (c.get("trial_slots") or []) or t in c["routine_slots"]]
        c["trial_slots"] = []
        return c
    monkeypatch.setattr(approvals, "auto_cfg", cfg)

NOW = dt.datetime(2026, 11, 26, 15, 0)
T = {"location": 45, "secrets": 25, "gameplay": 0, "map_tutorial": 20, "experimental": 10}
SH = {"location": 43, "secrets": 40, "gameplay": 0, "map_tutorial": 3, "experimental": 14}


def q(*items):
    return {"items": [dict(i) for i in items]}


def run(qq, slug, cats, **kw):
    schedule.category_of = lambda s: cats.get(s, "location")
    return schedule.place(slug, "en", now=NOW, queue=qq, uploaded=kw.pop("uploaded", set()), store=kw.pop("store", {}),
                          shares=SH, targets=T, write=False, **kw)


def full(days=14):
    items = []
    for d in range(1, days + 1):
        day = (NOW.date() + dt.timedelta(days=d)).isoformat()
        items += [{"slug": f"loc-{d}-a", "en": [day, "8:00 AM"]}, {"slug": f"loc-{d}-b", "en": [day, "6:00 PM"]}]
    return items


def test_takes_first_free_slot():
    qq = q({"slug": "a", "en": ["2026-11-27", "8:00 AM"]})
    r = run(qq, "new", {"new": "map_tutorial"})
    assert r["placed"]["en"] == ["2026-11-27", "6:00 PM"] and r["moved"] is None


def test_moves_an_over_target_unproduced_item_not_a_location_one():
    items = full()
    items[5]["slug"] = "secret-x"   # day 3, 6 PM
    qq = q(*items)
    r = run(qq, "tut", {"tut": "map_tutorial", "secret-x": "secrets"})
    assert r["placed"]["en"] == items[5]["en"] and r["moved"]["slug"] == "secret-x"
    assert r["moved"]["en"][0] > "2026-12-10" and "over target" in r["moved"]["moved_by"]


def test_never_moves_uploaded_or_gate_approved_items():
    items = full()
    items[0]["slug"], items[1]["slug"] = "secret-up", "secret-ok"
    qq = q(*items)
    store = {"secret-ok:short:youtube-en": {"state": "AUTO_APPROVED"}}
    try:
        r = run(qq, "tut", {"tut": "map_tutorial", "secret-up": "secrets", "secret-ok": "secrets"},
                uploaded={("secret-up", "short")}, store=store)
        assert r["moved"] is None or r["moved"]["slug"] not in ("secret-up", "secret-ok")
    except ValueError:
        pass  # nothing else movable: refusing is correct


def test_never_moves_a_numbered_map_short_or_a_finished_video(monkeypatch):
    """Phase 10 (Nov 27): place moved the numbered, rendered tattoo Short #7 to make room; now the new item takes the
    first FREE slot instead, and only unproduced, unnumbered concepts can make way."""
    items = full(3)
    items[1]["slug"] = "secret-mapspot"   # numbered map Short
    items[3]["slug"] = "secret-rendered"  # finished video
    monkeypatch.setattr(schedule, "_series_member", lambda it: it["slug"] == "secret-mapspot")
    monkeypatch.setattr(schedule, "_rendered", lambda it, lang: it["slug"] == "secret-rendered")
    qq = q(*items)
    r = run(qq, "tut", {"tut": "map_tutorial", "secret-mapspot": "secrets", "secret-rendered": "secrets"}, within=5)
    assert r["moved"] is None
    assert r["placed"]["en"] == [(NOW.date() + dt.timedelta(days=4)).isoformat(), "8:00 AM"]  # first free slot
    assert {i["slug"]: i["en"] for i in qq["items"]}["secret-mapspot"] == items[1]["en"]


class SwapTests(unittest.TestCase):
    def q(self):
        return {"items": [{"slug": "aa-guide", "item": "short", "en": ["2026-12-17", "8:00 AM"]},
                          {"slug": "bb-quiz", "item": "short", "en": ["2026-12-03", "6:00 PM"]},
                          {"slug": "cc-done", "item": "short", "en": ["2026-12-04", "8:00 AM"]}]}

    def test_swap_exchanges_slots_and_records_the_reason(self):
        from studio import schedule
        q = self.q()
        e = schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=q, uploaded=set(), store={},
                          write=False, now=__import__("datetime").datetime(2026, 11, 28, 20, 0), log=[],
                          kind="seasonal", evidence="Search Console: 'is ps5 pro worth it for gta 6' 30 impressions")
        self.assertEqual(q["items"][0]["en"], ["2026-12-03", "6:00 PM"])
        self.assertEqual(q["items"][1]["en"], ["2026-12-17", "8:00 AM"])
        self.assertEqual(e["why"], "holiday buying window")
        self.assertEqual(len(q["items"][0]["moves"]), 1)

    def test_swap_refuses_uploaded_approved_and_missing_reason(self):
        from studio import schedule, approvals
        now = __import__("datetime").datetime(2026, 11, 28, 20, 0)
        with self.assertRaises(ValueError):
            schedule.swap("aa-guide", "cc-done", "en", "holiday buying window", queue=self.q(),
                          uploaded={("cc-done", "short")}, store={}, write=False, now=now, log=[])
        store = {approvals.key_of("bb-quiz", "short", "youtube-en"): {"state": "AUTO_APPROVED"}}
        with self.assertRaises(ValueError):
            schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=self.q(), uploaded=set(),
                          store=store, write=False, now=now, log=[])
        with self.assertRaises(ValueError):
            schedule.swap("aa-guide", "bb-quiz", "en", "", queue=self.q(), uploaded=set(), store={}, write=False, now=now,
                          log=[])

    def test_swap_rate_limits(self):
        from studio import schedule
        now = __import__("datetime").datetime(2026, 11, 28, 20, 0)
        two = [{"at": "2026-11-27T10:00", "lang": "en", "swap": [{"slug": "x"}, {"slug": "y"}]},
               {"at": "2026-11-26T10:00", "lang": "en", "swap": [{"slug": "z"}, {"slug": "w"}]}]
        with self.assertRaises(ValueError):  # weekly cap
            schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=self.q(), uploaded=set(),
                          store={}, write=False, now=now, log=two)
        once = [{"at": "2026-11-27T10:00", "lang": "en", "swap": [{"slug": "aa-guide"}, {"slug": "y"}]}]
        with self.assertRaises(ValueError):  # same item twice in a week
            schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=self.q(), uploaded=set(),
                          store={}, write=False, now=now, log=once)
        old = [{"at": "2026-11-10T10:00", "lang": "en", "swap": [{"slug": "aa-guide"}, {"slug": "y"}]}]
        schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=self.q(), uploaded=set(),
                      store={}, write=False, now=now, log=old)


    def test_log_entries_with_a_time_zone_and_missed_slot_moves(self):
        """Dec 24: the Dec 20 missed-slot moves were logged with a time zone and without "swap", and the next swap
        crashed on them. The weekly cap counts swaps (the owner's rule: max 2 SWAPS per language per 7 days), a
        recovery into an empty slot is not one; but one move per item per week counts every kind of move."""
        from studio import schedule
        utc = dt.timezone.utc
        now = dt.datetime(2026, 11, 28, 20, 0, tzinfo=utc)
        def go(log, now=now):
            return schedule.swap("aa-guide", "bb-quiz", "en", "holiday buying window", queue=self.q(), uploaded=set(),
                                 store={}, write=False, now=now, log=log)
        def missed(slug):
            return {"at": "2026-11-27T11:22:49+00:00", "lang": "en", "slug": slug, "from": ["2026-11-26", "8:00 AM"],
                    "to": ["2026-11-29", "8:00 AM"], "kind": "missed-slot"}
        go([missed("p"), missed("q")])                             # two recoveries: not swaps, the cap is untouched
        go([missed("p"), missed("q")], now.replace(tzinfo=None))   # a clock without a time zone reads the same log
        with self.assertRaisesRegex(ValueError, "one move per item"):
            go([missed("aa-guide")])                               # already moved this week, whatever the kind
        swaps = [{"at": a, "lang": "en", "swap": [{"slug": "x" + a}, {"slug": "y" + a}]}
                 for a in ("2026-11-27T10:00:00+00:00", "2026-11-26T10:00")]
        with self.assertRaisesRegex(ValueError, "already 2 en swaps"):
            go(swaps + [missed("p")])                              # real swaps still count, in either date format
        with self.assertRaisesRegex(ValueError, "already 2 en swaps"):
            go(swaps, now.replace(tzinfo=None))


def test_free_only_never_moves_a_booking():
    """Dec 20 (owner: "protect all existing bookings"): --free-only takes the first EMPTY slot even when an earlier
    booked item would normally make way (here the over-target, unproduced secret-x on day 3)."""
    items = full(5)
    items[5]["slug"] = "secret-x"   # day 3, 6 PM: movable without free_only (see the test above)
    qq = q(*items)
    r = run(qq, "tut", {"tut": "map_tutorial", "secret-x": "secrets"}, within=7, free_only=True)
    assert r["moved"] is None
    assert r["placed"]["en"] == [(NOW.date() + dt.timedelta(days=6)).isoformat(), "8:00 AM"]
    assert next(i for i in qq["items"] if i["slug"] == "secret-x")["en"] == items[5]["en"]
