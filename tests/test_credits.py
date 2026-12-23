"""Owner Nov 26 Phase 3: verified balance vs ledger, never an estimate shown as exact (studio/credits.py)."""
import datetime as dt

import pytest

from studio import credits as cr

T0 = dt.datetime(2026, 11, 26, 19, 0, tzinfo=dt.timezone.utc)
ROWS = [{"t": "2026-11-26T14:19:21Z", "job": "voice:a:es", "act": "claim", "credits": 4, "what": "x"},
        {"t": "2026-11-26T14:20:50Z", "job": "voice:a:es", "act": "done", "credits": 4, "balance": "?"},
        {"t": "2026-11-26T20:00:00Z", "job": "voice:b:es", "act": "claim", "credits": 3},
        {"t": "2026-11-26T20:05:00Z", "job": "voice:b:es", "act": "done", "credits": 3},
        {"t": "2026-11-26T21:00:00Z", "job": "image:c:thumb", "act": "claim", "credits": 2},
        {"t": "2026-11-26T21:01:00Z", "job": "image:c:thumb", "act": "release", "reason": "provider error"},
        {"t": "2026-11-26T22:00:00Z", "job": "voice:d:es", "act": "claim", "credits": 5}]


def test_fresh_reading_with_no_spend_since_is_verified():
    snaps = [{"t": "2026-11-26T19:03:48Z", "remaining": 74}]
    s = cr.summary(rows=ROWS[:2], snaps=snaps, now=T0 + dt.timedelta(hours=1))
    assert s["balance"]["verified"] and s["balance"]["remaining"] == 74


def test_spend_after_the_reading_makes_it_an_estimate_not_a_balance():
    snaps = [{"t": "2026-11-26T19:03:48Z", "remaining": 74}]
    s = cr.summary(rows=ROWS, snaps=snaps, now=T0 + dt.timedelta(hours=4))
    b = s["balance"]
    assert not b["verified"] and b["remaining"] is None and b["estimate"] == 71 and b["spent_since"] == 3
    assert "UNVERIFIED" in cr.lines(s)[0] and "ESTIMATE 71" in cr.lines(s)[0]


def test_old_reading_is_unverified():
    snaps = [{"t": "2026-11-20T10:00:00Z", "remaining": 90}]
    assert not cr.summary(rows=[], snaps=snaps, now=T0)["balance"]["verified"]
    assert "UNVERIFIED, no provider reading" in cr.lines(cr.summary(rows=[], snaps=[], now=T0))[0]


def test_ledger_pending_failed_per_day_and_episode():
    led = cr.ledger_summary(ROWS, now=T0 + dt.timedelta(hours=10))
    assert [p["job"] for p in led["pending"]] == ["voice:d:es"]
    assert led["failed"][0]["job"] == "image:c:thumb" and led["failed"][0]["credits_claimed"] == 2
    assert led["per_day"]["2026-11-26"] == 7 and led["per_episode"] == {"a": 4, "b": 3}


def test_reconcile_flags_spend_outside_the_ledger():
    snaps = [{"t": "2026-11-26T19:00:00Z", "remaining": 74}, {"t": "2026-11-26T23:00:00Z", "remaining": 61}]
    led = cr.ledger_summary(ROWS)
    r = cr.reconcile(snaps, led["spends"])[0]
    assert r["balance_drop"] == 13 and r["ledger_spent"] == 3 and r["unexplained"] == 10 and "outside" in r["note"]


def test_record_appends_a_provider_reading(tmp_path):
    p = tmp_path / "c.jsonl"
    cr.record(74, purchased=74, sub_remaining=0, path=p, t=T0)
    assert cr.snapshots(p)[0]["remaining"] == 74 and cr.snapshots(p)[0]["source"].startswith("everygen")


# Dec 23 (upgrade scan round 2 DH-5): a plan reset since the reading leaves no estimate; an unreachable ledger is never
# 0 spends or "matches the ledger"; the session brief labels the reading VERIFIED/UNVERIFIED with its date.
DEC8 = {"t": "2026-12-08T20:17:37Z", "source": "everygen get_credit_balance", "remaining": 56, "purchased_remaining": 56,
        "subscription_remaining": 0, "subscription_used": 500, "subscription_max": 500}
DEC23 = dt.datetime(2026, 12, 23, 14, 40, tzinfo=dt.timezone.utc)


@pytest.fixture
def no_live_files(monkeypatch, tmp_path):
    """Dec 23 (round 2 review, DH-5c): summary() runs audit_check() on content/learn/everygen-audit.json and lines()
    reads content/learn/everygen-attribution.json; both point away from the live files here."""
    monkeypatch.setattr(cr, "audit_check", lambda: None)
    monkeypatch.setattr(cr, "ROOT", tmp_path)


def test_plan_reset_since_the_reading_gives_no_estimate(no_live_files):
    s = cr.summary(rows=[], snaps=[DEC8], now=DEC23)
    b = s["balance"]
    assert not b["verified"] and b["estimate"] is None and b["remaining"] is None and b["plan_reset"] == "2026-12-12"
    first = cr.lines(s)[0]
    assert "UNVERIFIED" in first and "reset on 2026-12-12" in first and "ESTIMATE" not in first and "no estimate" in first


def test_no_plan_or_no_reset_crossed_keeps_the_estimate(no_live_files):
    no_plan = dict(DEC8, subscription_max=0)
    assert cr.summary(rows=[], snaps=[no_plan], now=DEC23)["balance"]["estimate"] == 56
    legacy = {k: v for k, v in DEC8.items() if not k.startswith("subscription_m")}   # plan unknown: old behaviour
    assert cr.summary(rows=[], snaps=[legacy], now=DEC23)["balance"]["estimate"] == 56
    before_reset = dt.datetime(2026, 12, 11, 23, 0, tzinfo=dt.timezone.utc)
    s = cr.summary(rows=[], snaps=[DEC8], now=before_reset)
    assert s["balance"]["estimate"] == 56 and "plan_reset" not in s["balance"]


def test_reset_day_arithmetic(no_live_files):
    r = cr.plan_reset_since
    assert r([DEC8], "2026-12-08T20:17:37Z", dt.datetime(2026, 12, 12, 0, 1, tzinfo=dt.timezone.utc)) == dt.date(2026, 12, 12)
    assert r([DEC8], "2026-12-13T08:00:00Z", dt.datetime(2027, 1, 11, 23, 0, tzinfo=dt.timezone.utc)) is None
    assert r([DEC8], "2026-12-13T08:00:00Z", dt.datetime(2027, 1, 12, 9, 0, tzinfo=dt.timezone.utc)) == dt.date(2027, 1, 12)
    assert r([DEC8], "2026-12-31T23:00:00Z", dt.datetime(2027, 2, 1, tzinfo=dt.timezone.utc)) == dt.date(2027, 1, 12)
    # a reading taken on the 12th itself: before or after the reset is unknown, so it counts (stricter)
    on_day = r([DEC8], "2026-12-12T15:00:00Z", dt.datetime(2026, 12, 12, 16, 0, tzinfo=dt.timezone.utc))
    assert on_day == dt.date(2026, 12, 12)
    s = cr.summary(rows=[], snaps=[dict(DEC8, t="2026-12-12T15:00:00Z")],
                   now=dt.datetime(2026, 12, 12, 16, 0, tzinfo=dt.timezone.utc))
    assert not s["balance"]["verified"] and "the day of the last reading" in cr.lines(s)[0]


def test_a_full_plan_read_on_the_reset_day_is_a_basis(no_live_files):
    """Dec 23 (round 2 review, DH-5a): a reading ON the 12th that shows the plan full (remaining == max, or used 0
    when remaining wasn't reported) already holds the reset, so it can be VERIFIED that day; the next reset (Jan 12)
    still ends it. A reading on the 12th with the plan used up stays "before or after: unknown"."""
    full = {"t": "2026-12-12T15:00:00Z", "remaining": 556, "purchased_remaining": 56, "subscription_remaining": 500,
            "subscription_used": 0, "subscription_max": 500}
    later = dt.datetime(2026, 12, 12, 18, 0, tzinfo=dt.timezone.utc)
    assert cr.plan_reset_since([full], full["t"], later) is None
    s = cr.summary(rows=[], snaps=[full], now=later)
    assert s["balance"]["verified"] and s["balance"]["remaining"] == 556 and "plan_reset" not in s["balance"]
    assert "556 credits VERIFIED" in cr.lines(s)[0]
    no_rem = {k: v for k, v in full.items() if k != "subscription_remaining"}               # used 0 says it too
    assert cr.plan_reset_since([no_rem], no_rem["t"], later) is None
    jan = dt.datetime(2027, 1, 12, 9, 0, tzinfo=dt.timezone.utc)
    assert cr.plan_reset_since([full], full["t"], jan) == dt.date(2027, 1, 12)              # the next reset counts
    used = dict(full, subscription_remaining=120, subscription_used=380)
    assert cr.plan_reset_since([used], used["t"], later) == dt.date(2026, 12, 12)          # strict, as before
    odd = dict(full, subscription_remaining=120)                                           # used 0 but not full
    assert cr.plan_reset_since([odd], odd["t"], later) == dt.date(2026, 12, 12)


def test_unreachable_ledger_without_any_reading_is_never_zero(monkeypatch):
    """Dec 23 (round 2 review, DH-5b): with no provider reading, balance.spent_since kept its default 0 even when the
    ledger was unreachable (`credits show --json`); it is LEDGER_DOWN then, and None (nothing to count from) when
    the ledger was read but no reading exists."""
    from studio import everygen_claim
    monkeypatch.setattr(everygen_claim, "fetch_ledger", lambda: (_ for _ in ()).throw(RuntimeError("down")))
    monkeypatch.setattr(cr, "audit_check", lambda: None)
    b = cr.summary(snaps=[], now=T0)["balance"]
    assert b["spent_since"] == cr.LEDGER_DOWN and b["estimate"] is None and not b["verified"]
    assert cr.summary(rows=[], snaps=[], now=T0)["balance"]["spent_since"] is None


def test_unreachable_ledger_is_never_read_as_zero(monkeypatch):
    from studio import everygen_claim

    def down():
        raise RuntimeError("github unreachable")
    monkeypatch.setattr(everygen_claim, "fetch_ledger", down)
    monkeypatch.setattr(cr, "audit_check", lambda: None)
    snaps = [{"t": "2026-11-20T10:00:00Z", "remaining": 90}, {"t": "2026-11-26T10:00:00Z", "remaining": 74}]
    s = cr.summary(snaps=snaps, now=T0)
    b = s["balance"]
    assert b["estimate"] is None and not b["verified"] and "unreachable" in b["spent_since"]
    out = cr.lines(s)
    text = "\n".join(out)
    import re
    assert not re.search(r"today 0|this month 0|spends since then 0|matches the ledger|ESTIMATE", text), text
    assert "unreachable" in out[0] and out[1].startswith("  ledger unreachable: github unreachable")
    assert s["reconcile"][0]["note"].startswith("unavailable") and s["reconcile"][0]["unexplained"] is None
    assert "balance -16, ledger unavailable" in text   # the provider readings still show their own drop


def test_unreachable_ledger_with_a_fresh_reading_is_not_verified(monkeypatch):
    from studio import everygen_claim
    monkeypatch.setattr(everygen_claim, "fetch_ledger", lambda: (_ for _ in ()).throw(OSError()))
    monkeypatch.setattr(cr, "audit_check", lambda: None)
    s = cr.summary(snaps=[{"t": "2026-11-26T18:00:00Z", "remaining": 74}], now=T0)
    assert not s["balance"]["verified"] and s["ledger_error"] == "OSError"   # an empty message still counts as down


def test_brief_line_labels_and_dates_the_reading():
    stale = cr.brief_line([DEC8], DEC23)
    assert stale.startswith("Everygen: UNVERIFIED") and "2026-12-08T20:17Z" in stale and "15 d old" in stale
    assert "reset on 2026-12-12" in stale
    fresh = cr.brief_line([dict(DEC8, t="2026-12-23T10:00:00Z")], DEC23)
    assert "VERIFIED only if no paid call followed it" in fresh and "5 h old" in fresh and "UNVERIFIED" not in fresh
    assert "UNVERIFIED, no provider reading" in cr.brief_line([], DEC23)
