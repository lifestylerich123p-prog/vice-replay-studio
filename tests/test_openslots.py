"""Dec 27 (decision full-autonomy-dec27): empty publishing slots are visible three weeks ahead, not one day."""
import datetime as dt

from studio import approvals, openslots

CFG = {"en": {"slots": ["8:00 AM", "12:00 PM", "9:00 PM"], "routine_slots": ["8:00 AM"], "howto_slots": ["12:00 PM"], "lane_slots": ["9:00 PM"]},
       "es": {"routine_slots": ["12:30 PM"], "howto_slots": [], "lane_slots": []}}
DAY = dt.date(2027, 1, 4)


def test_gaps_name_each_empty_slot_once_with_its_kind():
    items = [{"slug": "a", "item": "short", "en": ["2027-01-05", "8:00 AM"], "es": ["2027-01-05", "12:30 PM"]},
             {"slug": "b", "item": "short", "en": ["2027-01-06", "12:00 PM"], "es": None},
             {"slug": "long", "item": "main", "en": ["2027-01-06", "8:00 AM"]},          # a long video holds no Short slot
             {"slug": "c", "item": "short", "es_only": True, "en": ["2027-01-05", "12:00 PM"], "es": ["2027-01-06", "12:30 PM"]}]
    rows = openslots.gaps(items, DAY, CFG, days=2, lane_days=1)
    assert rows == [("2027-01-05", "12:00 PM", "en", "How-To"), ("2027-01-05", "9:00 PM", "en", "without GTA 6"),
                    ("2027-01-06", "8:00 AM", "en", "routine")]
    assert openslots.lines(rows, 2, 1)[0] == "EN routine: 1 empty slot(s) in the next 2 days, first 2027-01-06 8:00 AM"
    assert openslots.lines([], 2, 1) == []


def test_real_config_keeps_the_kinds_apart():
    for p in ("youtube-en", "youtube-es"):
        c = approvals.auto_cfg(p)
        kinds = [t for _, key in openslots.KINDS for t in c[key]]
        assert len(kinds) == len(set(kinds)) and sorted(kinds + c["trial_slots"]) == sorted(c["slots"])


def test_after_a_posting_time_test_the_slot_is_at_its_old_time_again():
    """Jan 1: the 5:13 AM helper saw Jan 28 and 29 10:00 AM as empty although their 6:00 PM slots were booked."""
    cfg = {"en": {"routine_slots": ["8:00 AM", "10:00 AM"], "slot_test": {"to": "2027-01-06", "new": "10:00 AM", "old": "6:00 PM"}}}
    both = [{"slug": "a", "en": ["2027-01-05", "8:00 AM"]}, {"slug": "b", "en": ["2027-01-06", "8:00 AM"]},
            {"slug": "c", "en": ["2027-01-07", "8:00 AM"]}, {"slug": "d", "en": ["2027-01-08", "8:00 AM"]},
            {"slug": "e", "en": ["2027-01-09", "8:00 AM"]}]
    more = [{"slug": "f", "en": ["2027-01-07", "6:00 PM"]}, {"slug": "g", "en": ["2027-01-08", "10:00 AM"]}]  # either time holds it
    assert openslots.gaps(both + more, DAY, cfg, days=5, lane_days=0) == [
        ("2027-01-05", "10:00 AM", "en", "routine"), ("2027-01-06", "10:00 AM", "en", "routine"), ("2027-01-09", "6:00 PM", "en", "routine")]


def test_the_runway_counts_the_same_slots():
    from studio import reserve
    now = dt.datetime(2027, 1, 6, 1, 0, tzinfo=approvals.ET)
    items = [{"slug": s, "item": "short", "en": [d, t]} for s, d, t in (
        ("a", "2027-01-06", "8:00 AM"), ("b", "2027-01-06", "10:00 AM"), ("c", "2027-01-07", "8:00 AM"),
        ("d", "2027-01-07", "6:00 PM"), ("e", "2027-01-08", "8:00 AM"), ("f", "2027-01-08", "10:00 AM"))]
    times = {"en": ["8:00 AM", "10:00 AM"], "es": ["12:30 PM"]}
    test = {"en": {"to": "2027-01-06", "new": "10:00 AM", "old": "6:00 PM"}}
    rw = reserve.runway({"items": items}, {}, {"reserves": {}}, {}, now, times, days=5, slot_tests=test)
    assert rw["en"]["covered_slots"] == 6 and rw["en"]["first_gap"] == ["2027-01-09", "8:00 AM"]
    assert reserve.runway({"items": items}, {}, {"reserves": {}}, {}, now, times, days=5)["en"]["first_gap"] == ["2027-01-07", "10:00 AM"]
