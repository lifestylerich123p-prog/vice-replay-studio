"""studio.growth ranking (Dec 25: the audit crashed on a 3-day-old Short whose view count was still missing)."""
import datetime as dt

from studio.growth import rank, slot_test, slots


def _v(vid, age, at72, views):
    return {"id": vid, "age_h": age, "at_72h": at72, "views": views}


def test_a_short_without_a_view_count_is_left_out_not_a_crash_and_not_a_zero():
    got = rank([_v("missing", 90, None, None), _v("small", 90, 10, 12), _v("big", 200, None, 1000), _v("young", 40, None, 500)])
    assert [v["id"] for v in got] == ["big", "small"]


def test_the_72_hour_number_wins_over_the_estimate_and_a_real_zero_stays():
    got = rank([_v("zero", 100, 0, 5), _v("known", 100, 50, 9000), _v("estimate", 144, None, 200)])
    assert [v["id"] for v in got] == ["estimate", "known", "zero"]


def test_posting_hours_are_compared_on_map_shorts_only_and_only_with_five_of_each():
    """Dec 29: 6 PM looked far weaker than 8 AM, but console tutorials filled 6 PM: the kind of Short must match."""
    now = dt.datetime(2026, 12, 29, tzinfo=dt.timezone.utc)

    def at(hour_utc, views, kind, day=20):
        return {"published": f"2026-12-{day}T{hour_utc}:00:00+00:00", "at_24h": views, "category": kind}
    mornings = [at(13, 700, "location") for _ in range(5)]
    evenings = [at(23, 100, "tutorial") for _ in range(9)]
    got = slots(mornings + evenings, lambda v: v["category"], now)
    assert got["hours"]["08 AM"]["at_24h"] == 700 and got["hours"]["06 PM"] == {"n": 9, "at_24h": 100, "maps_n": 0, "maps_24h": None}
    assert "5 of each needed" in got["reading"]
    evenings += [at(23, 200, "secrets") for _ in range(5)]
    assert "06 PM gets less than half" in slots(mornings + evenings, lambda v: v["category"], now)["reading"]
    same = [at(23, 600, "secrets") for _ in range(5)]
    assert "no big difference" in slots(mornings + same, lambda v: v["category"], now)["reading"]
    tiny = [dict(v, at_24h=v["at_24h"] // 80) for v in mornings + evenings]
    assert "too few views" in slots(tiny, lambda v: v["category"], now)["reading"]
    old = [dict(v, published="2026-11-20T13:00:00+00:00") for v in mornings]  # outside the window; a missing count is no zero
    assert slots(old + [at(13, None, "location")], lambda v: v["category"], now)["hours"] == {}


def test_the_slot_test_is_read_with_the_rule_fixed_before_it_began():
    """Owner Dec 29 'Test 10 AM'."""
    test = {"from": "2026-12-31", "to": "2027-01-13", "new": "10:00 AM", "old": "6:00 PM", "beside": "8:00 AM"}

    def s(day, hour_utc, views, kind="location"):
        return {"published": f"{day}T{hour_utc}:00:00+00:00", "at_24h": views, "category": kind}

    def run(new, beside=800, n=10):
        before = [s(f"2026-12-{d}", 23, 235) for d in range(10, 20)] + [s(f"2026-12-{d}", 13, 870) for d in range(10, 20)]
        during = [s(f"2027-01-{d:02d}", 15, new) for d in range(1, n + 1)] + [s(f"2027-01-{d:02d}", 13, beside) for d in range(1, 11)]
        return slot_test(before + during + [s("2027-01-05", 15, 9000, "how-to"), s("2027-01-20", 15, 9000)], lambda v: v["category"], test)
    assert run(500)["result"] == "PASS" and run(500)["new"] == {"n": 10, "at_24h": 500}   # how-tos and later days don't count
    assert run(200)["result"] == "NO PASS"                     # not better than 6 PM was
    assert run(300, beside=2000)["result"] == "NO PASS"        # everything grew, the hour is still the weak one
    assert run(500, n=9)["result"].startswith("NOT READY")
