"""studio.growth ranking (Dec 25: the audit crashed on a 3-day-old Short whose view count was still missing)."""
from studio.growth import rank


def _v(vid, age, at72, views):
    return {"id": vid, "age_h": age, "at_72h": at72, "views": views}


def test_a_short_without_a_view_count_is_left_out_not_a_crash_and_not_a_zero():
    got = rank([_v("missing", 90, None, None), _v("small", 90, 10, 12), _v("big", 200, None, 1000), _v("young", 40, None, 500)])
    assert [v["id"] for v in got] == ["big", "small"]


def test_the_72_hour_number_wins_over_the_estimate_and_a_real_zero_stays():
    got = rank([_v("zero", 100, 0, 5), _v("known", 100, 50, 9000), _v("estimate", 144, None, 200)])
    assert [v["id"] for v in got] == ["estimate", "known", "zero"]
