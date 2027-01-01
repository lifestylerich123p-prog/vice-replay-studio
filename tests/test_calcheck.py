"""Phase 5 #1: dates, weekdays, slots and time zones in the queue are checked mechanically."""
import datetime as dt

import pytest

from studio import calcheck

NOW = dt.datetime(2026, 11, 26, 15, 0, tzinfo=calcheck.ET)


def test_labels_and_utc():
    assert calcheck.label("2026-11-30") == "Mon Nov 30" and calcheck.label("2026-11-29") == "Sun Nov 29"
    assert calcheck.to_utc("2026-11-27", "7:00 PM").strftime("%Y-%m-%d %H:%M") == "2026-11-28 00:00"


def test_wrong_weekday_note_and_off_plan_slot_are_flagged():
    q = {"items": [{"slug": "x", "item": "short", "en": ["2026-11-30", "8:00 AM"], "note": "moved to Sun Nov 30"},
                   {"slug": "y", "item": "short", "en": ["2026-11-29", "11:11 AM"]},
                   {"slug": "z", "item": "short", "es": ["2026-11-31", "12:30 PM"]}]}
    problems, rows = calcheck.check(queue=q, store={}, now=NOW)
    text = "\n".join(problems)
    assert "Nov 30 is a Mon" in text and "not a plan slot" in text and "not a valid date" in text


def test_gate_slot_mismatch_is_flagged():
    q = {"items": [{"slug": "x", "item": "short", "en": ["2026-11-30", "8:00 AM"]}]}
    store = {"x:short:youtube-en": {"state": "AUTO_APPROVED", "publish": ["2026-11-29", "8:00 AM"]}}
    problems, _ = calcheck.check(queue=q, store=store, now=NOW)
    assert any("gate approved" in p for p in problems)


# Dec 23 (upgrade scan round 2 TB-1): weekday notes in every month, the year taken from the item's own slot.
# Hermetic: plan slots and the upload registries are stubbed (no config or content/learn reads).


@pytest.fixture
def hermetic(monkeypatch, tmp_path):
    from studio import approvals
    slots = {"youtube-en": ["8:00 AM", "6:00 PM"], "youtube-es": ["12:30 PM", "7:00 PM"]}
    monkeypatch.setattr(approvals, "auto_cfg", lambda plat: {"slots": slots[plat]})
    monkeypatch.setattr(calcheck, "ROOT", tmp_path)   # no uploads.json / uploads-es.json there


def _notes(items, now):
    problems, _ = calcheck.check(queue={"items": items}, store={}, now=now)
    return [p for p in problems if "note '" in p]


def test_right_label_in_late_2027_is_not_flagged(hermetic):   # Nov 26, 2027 is a Friday
    now = dt.datetime(2027, 11, 20, 9, 0, tzinfo=calcheck.ET)
    assert _notes([{"slug": "a", "en": ["2027-11-26", "8:00 AM"], "note": "posts Fri Nov 26"}], now) == []


def test_wrong_label_in_march_is_flagged(hermetic):   # Mar 15, 2027 is a Monday (March was never checked)
    now = dt.datetime(2027, 3, 1, 9, 0, tzinfo=calcheck.ET)
    got = _notes([{"slug": "b", "en": ["2027-03-15", "8:00 AM"], "note": "posts Sun Mar 15"}], now)
    assert len(got) == 1 and "Mar 15 is a Mon" in got[0]


def test_past_2026_notes_keep_their_year_when_checked_later(hermetic):
    now = dt.datetime(2027, 12, 1, 9, 0, tzinfo=calcheck.ET)
    items = [{"slug": "c", "en": ["2026-11-28", "8:00 AM"], "note": "went out Sat Nov 28"},
             {"slug": "d", "es": ["2026-12-30", "12:30 PM"], "why": "moved from Wed Dec 30 to Sat Jan 2"}]   # Jan 2 2027 = Sat
    assert _notes(items, now) == []


def test_2026_cases_unchanged(hermetic):
    items = [{"slug": "x", "en": ["2026-11-30", "8:00 AM"], "note": "moved to Sun Nov 30"},
             {"slug": "y", "en": ["2027-01-04", "8:00 AM"], "note": "Sun Jan 4"},
             {"slug": "z", "en": ["2026-12-26", "8:00 AM"], "note": "Sat Dec 26, then Mon Jan 4"}]
    got = _notes(items, NOW)
    assert len(got) == 2 and "Nov 30 is a Mon" in got[0] and "Jan 4 is a Mon" in got[1]


def test_item_without_a_slot_reads_notes_against_today(hermetic):
    now = dt.datetime(2027, 5, 10, 9, 0, tzinfo=calcheck.ET)
    assert _notes([{"slug": "n", "note": "maybe Thu May 13"}], now) == []           # May 13, 2027 is a Thursday
    assert "May 13 is a Thu" in _notes([{"slug": "n", "note": "maybe Wed May 13"}], now)[0]


def test_impossible_date_is_a_problem_not_a_crash(hermetic):
    got = _notes([{"slug": "p", "en": ["2026-11-30", "8:00 AM"], "note": "Mon Nov 31"},
                  {"slug": "q", "en": ["2026-11-30", "8:00 AM"], "note": "Mon Feb 29"}], NOW)   # 2025-2027: no Feb 29
    assert len(got) == 2 and all("not a real date" in g for g in got)
    # a leap year within reach of the slot is a real date: Feb 29, 2028 is a Tuesday
    assert _notes([{"slug": "r", "en": ["2028-02-20", "8:00 AM"], "note": "Tue Feb 29"}],
                  dt.datetime(2028, 2, 1, tzinfo=calcheck.ET)) == []


def test_explicit_year_override():
    assert calcheck.note_date(1, 4, dt.date(2026, 12, 1)) == dt.date(2027, 1, 4)    # nearest the anchor
    assert calcheck.note_date(1, 4, dt.date(2026, 12, 1), year=2026) == dt.date(2026, 1, 4)
    assert calcheck.note_date(11, 31, dt.date(2026, 12, 1)) is None


# Dec 31: four January Shorts at 6:00 PM were reported as "outside the test week; the gate will hold it" because 6 PM was
# a test-week time that week. It is a routine time again after the 10 AM test, so those bookings were right.
@pytest.mark.parametrize("week_on", [True, False])
def test_old_time_is_a_plan_slot_again_after_the_slot_test(monkeypatch, tmp_path, week_on):
    from studio import approvals, trial
    ts = ["6:00 PM"] if week_on else []
    monkeypatch.setattr(approvals, "auto_cfg", lambda plat: {
        "slots": ["8:00 AM", "10:00 AM"] + ts, "trial_slots": ts,
        "slot_test": {"from": "2026-12-31", "to": "2027-01-13", "new": "10:00 AM", "old": "6:00 PM"}})
    monkeypatch.setattr(trial, "cfg", lambda config=None: {
        "on": True, "from": "2026-12-30", "to": "2027-01-03", "slots": {"en": ["6:00 PM"]}, "per_day": 2, "types": ["size"]})
    monkeypatch.setattr(calcheck, "ROOT", tmp_path)
    now = dt.datetime(2026, 12, 31, 9, 0, tzinfo=calcheck.ET)
    def problems(day):
        return calcheck.check(queue={"items": [{"slug": "x", "item": "short", "en": [day, "6:00 PM"]}]}, store={}, now=now)[0]
    assert problems("2027-01-28") == []
    assert any("the gate will hold it" in p for p in problems("2027-01-08"))   # inside the 10 AM test: really not a slot
    if week_on:
        assert any("the gate will hold it" in p for p in problems("2027-01-02"))   # still a test slot: no test episode here
