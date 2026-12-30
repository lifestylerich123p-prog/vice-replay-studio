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
