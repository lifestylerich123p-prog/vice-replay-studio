"""Owner Dec 28 ("Let try to post a how the app works video today"): one named Short may go out on one day although the
day's two routine places are taken. The permission lifts the daily cap and nothing else."""
import datetime as dt
import json

import pytest

from studio import approvals as ap
from studio import decisions
from tests.test_approvals import NOW, evaluate, world  # noqa: F401 - the tiny project of the gate's own tests

DAY = NOW.date().isoformat()
ENTRY = {"slug": "gta6-x", "item": "short", "platform": "youtube-en", "date": DAY, "owner_words": "post it today", "decision": "d1"}
DOC = {"decisions": [{"id": "d1"}]}


@pytest.fixture
def full_day(world, monkeypatch):  # noqa: F811
    other = {"item": "short", "platform": "youtube-en", "state": "SCHEDULED"}
    ap.STORE.write_text(json.dumps({f"{s}:short:youtube-en": dict(other, slug=s, publish=[DAY, t])
                                    for s, t in (("y", "8:00 AM"), ("z", "6:00 PM"))}))
    monkeypatch.setattr(decisions, "load", lambda *a: DOC)
    return world


def allow(**change):
    c = json.loads(ap.CONFIG.read_text())
    c["owner_extras"] = [dict(ENTRY, **change)]
    ap.CONFIG.write_text(json.dumps(c))


def test_the_named_short_passes_a_full_day(full_day):
    assert evaluate(full_day, publish="now")["state"] == "NEEDS_REVIEW"
    allow()
    assert evaluate(full_day, publish="now")["state"] == "AUTO_APPROVED"


@pytest.mark.parametrize("change", [{"slug": "gta6-other"}, {"date": "2026-11-26"}, {"platform": "youtube-es"},
                                    {"item": "tips"}, {"owner_words": " "}, {"decision": "not-recorded"}])
def test_anything_else_keeps_the_cap(full_day, change):
    allow(**change)
    r = evaluate(full_day, publish="now")
    assert r["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in r["reviews"]), r


def test_a_booked_slot_keeps_the_cap(full_day):
    allow()
    r = evaluate(full_day, publish=(DAY, "8:00 AM"))
    assert r["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in r["reviews"]), r


def test_quality_checks_still_decide(full_day, monkeypatch):
    allow()
    monkeypatch.setattr(ap, "gate", lambda p, *a: (["QC black frames: 1.2 s"], []))
    assert evaluate(full_day, publish="now")["state"] == "BLOCKED"
    monkeypatch.setattr(ap, "gate", lambda p, *a: ([], []))
    ap.FACTS.write_text("{}")
    assert evaluate(full_day, publish="now")["state"] == "NEEDS_REVIEW"


def test_the_real_entries_name_a_recorded_decision():
    ids = {d["id"] for d in decisions.load()["decisions"]}
    for x in ap._config_all().get("owner_extras") or []:
        assert x["decision"] in ids and x["owner_words"].strip() and x["date"], x


def test_the_extra_never_takes_a_booked_place(full_day):
    """After the extra is out, a booked Short that must be judged again still has its place."""
    allow(slug="gta6-app")
    d = json.loads(ap.STORE.read_text())
    del d["z:short:youtube-en"]
    d["gta6-app:short:youtube-en"] = {"slug": "gta6-app", "item": "short", "platform": "youtube-en", "state": "PUBLISHED",
                                      "publish": "now", "evaluated_iso": NOW.isoformat()}
    ap.STORE.write_text(json.dumps(d))
    r = evaluate(full_day, publish=(DAY, "8:00 AM"))
    assert not any("already" in x for x in r["reviews"]), r


def test_an_approval_to_post_now_ends_with_its_day(world):  # noqa: F811
    late = NOW.replace(hour=23, minute=50)
    ap.evaluate(world["ep"], "short", "youtube-en", "now", now=late)
    ap.require("gta6-x", "short", "youtube-en", publish="now", now=late.replace(minute=55))
    with pytest.raises(ap.Blocked, match="another day"):
        ap.require("gta6-x", "short", "youtube-en", publish="now", now=late + dt.timedelta(minutes=15))
