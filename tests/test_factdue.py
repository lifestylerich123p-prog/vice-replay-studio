"""Jan 1: the nightly prep's fact re-check list, computed with the gate's own 2-day rule."""
import datetime as dt
import re
from pathlib import Path

from studio import factdue

ROOT = Path(__file__).resolve().parent.parent
NOW = dt.datetime(2026, 12, 31, 2, 4, tzinfo=factdue.ET)


def test_the_two_shorts_the_prep_missed_on_dec_31_are_listed():
    """Stamped Dec 30, one language already uploaded, the other booked Jan 2: three days, so the gate held them."""
    items = [{"slug": "alien", "item": "short", "en": ["2027-01-02", "8:00 AM"], "es": ["2027-01-01", "7:00 PM"]},
             {"slug": "infernus", "item": "short", "en": ["2027-01-01", "10:00 AM"], "es": ["2027-01-02", "12:30 PM"]},
             {"slug": "fresh", "item": "short", "en": ["2027-01-02", "12:00 PM"]},
             {"slug": "never", "item": "short", "es": ["2027-01-01", "4:00 PM"]},
             {"slug": "later", "item": "short", "en": ["2027-01-03", "8:00 AM"]},
             {"slug": "past", "item": "short", "en": ["2026-12-30", "8:00 AM"]},
             {"slug": "no-slot", "item": "short"}]
    stamps = {"alien": {"date": "2026-12-30"}, "infernus": {"date": "2026-12-30"}, "fresh": {"date": "2026-12-31"}}
    up = {("alien", "youtube-es"), ("infernus", "youtube-en")}
    got = factdue.due(items, stamps, NOW, uploaded=lambda it, p: (it["slug"], p) in up)
    assert [(s, lang) for s, lang, _, _ in got] == [("never", "es"), ("alien", "en"), ("infernus", "es")]


def test_a_check_dated_in_the_future_counts_as_none():
    items = [{"slug": "a", "item": "short", "en": ["2027-01-01", "8:00 AM"]}]
    assert factdue.due(items, {"a": {"date": "2027-12-31"}}, NOW, uploaded=lambda *_: False)


def test_the_window_is_the_gates_window():
    gate = (ROOT / "studio/approvals.py").read_text()
    assert re.search(rf"\(target - dt\.date\.fromisoformat\(fc\)\)\.days > {factdue.WINDOW}:", gate)


def test_the_nightly_prep_uses_the_list():
    assert "python -m studio.factdue" in (ROOT / "docs/NIGHTLY-PREP.md").read_text()
