"""Dec 23 upgrade scan round 2: GH-1 (the evaluate command never writes a record at a near slot the Short doesn't hold),
GH-4 (the Spanish gate also checks, and binds, the description YouTube really gets) and GH-6 (a Short held private on
purpose in approved_queue.json is recognised by verify, its record untouched)."""
import datetime as dt
import json

import pytest

from studio import approvals as ap
from studio import decisions, reserve  # decisions imported here, outside any test's captured stderr (its print default)
from tests.test_approvals import NOW, SLOT, _sched, _spanish, _verify_world, world  # noqa: F401

ES_SLOT = ("2026-11-28", "12:30 PM")


def _today():
    return dt.datetime.now(ap.ET).date()


def _day(n):
    return (_today() + dt.timedelta(days=n)).isoformat()


def _cli(monkeypatch, *argv):
    monkeypatch.setattr(decisions, "loaded", lambda *a, **k: None)  # reads the live config/decisions.json
    monkeypatch.setattr("sys.argv", ["approvals", "evaluate", *argv])
    ap.main()


# ---------- GH-1: unbooked near slots ----------

def test_unbooked_near_rules():
    today = dt.date(2026, 12, 23)
    q = {"items": [{"slug": "a", "item": "short", "en": ["2026-12-29", "8:00 AM"]},
                   {"slug": "h", "item": "short", "es_held": {"slot": ["2026-12-28", "12:30 PM"], "why": "audit"}}]}
    near = lambda *x: ap.unbooked_near(*x, today=today, queue=q)  # noqa: E731
    assert near("a", "short", "youtube-en", ("2026-12-29", "8:00 AM")) == ""            # booked there
    assert near("a", "short", "youtube-en", ("2026-12-29", "08:00 am")) == ""           # any spelling of it
    assert "does not hold the EN slot 2026-12-29 6:00 PM" in near("a", "short", "youtube-en", ("2026-12-29", "6:00 PM"))
    assert near("a", "short", "youtube-es", ("2026-12-29", "12:30 PM"))                 # English booking only
    assert near("h", "short", "youtube-es", ("2026-12-28", "12:30 PM"))                 # a hold is not a booking
    assert near("x", "short", "youtube-en", ("2026-12-20", "8:00 AM"))                  # passed: still a real day
    # Dec 23 (round 2 review): a passed slot says so, never "-3 day(s) away"
    passed = near("x", "short", "youtube-en", ("2026-12-20", "8:00 AM"))
    assert "that slot has passed (2026-12-20)" in passed and "day(s) away" not in passed
    # the parking slot (exactly PARK_DAYS calendar days ahead) and beyond are allowed; the day before is not
    park = (today + dt.timedelta(days=reserve.PARK_DAYS)).isoformat()
    eve = (today + dt.timedelta(days=reserve.PARK_DAYS - 1)).isoformat()
    assert near("x", "short", "youtube-en", (park, "8:00 AM")) == ""
    assert "44 day(s) away" in near("x", "short", "youtube-en", (eve, "8:00 AM"))
    # left to the gate as before: "now", no slot, long videos, other platforms
    for args in (("x", "short", "youtube-en", "now"), ("x", "short", "youtube-en", None),
                 ("x", "main", "youtube-en", ("2026-12-29", "7:00 AM")), ("x", "short", "instagram", ("2026-12-29", "8:00 AM"))):
        assert near(*args) == "", args


def test_cli_without_at_at_an_unbooked_near_slot_is_a_dry_run(world, monkeypatch, capsys):  # noqa: F811
    near = [_day(3), "8:00 AM"]
    ap.STORE.write_text(json.dumps({"gta6-x:short:youtube-en": {"slug": "gta6-x", "item": "short",
                                                                "platform": "youtube-en", "state": "NEEDS_REVIEW",
                                                                "publish": near}}))
    before = ap.STORE.read_bytes()
    with pytest.raises(SystemExit) as e:
        _cli(monkeypatch, str(world["ep"]))
    assert ap.STORE.read_bytes() == before                                       # nothing written
    assert "python -m studio.reserve parking gta6-x --lang en" in str(e.value.code)
    assert "book it first" in str(e.value.code)
    out = capsys.readouterr().out
    assert "DRY RUN" in out and "Nothing written" in out and "the gate would say NEEDS_REVIEW" in out


def test_cli_with_at_at_an_unbooked_near_slot_is_a_dry_run(world, monkeypatch, capsys):  # noqa: F811
    for lang, plat, t in (("en", "youtube-en", "6:00 PM"), ("es", "youtube-es", "12:30 PM")):
        with pytest.raises(SystemExit) as e:
            _cli(monkeypatch, str(world["ep"]), "--platform", plat, "--at", f"{_day(2)} {t}")
        assert f"studio.reserve parking gta6-x --lang {lang}" in str(e.value.code)
    assert not ap.STORE.exists()                                                  # no record was ever written


def test_cli_writes_at_a_booked_slot_the_parking_slot_or_now(world, monkeypatch):  # noqa: F811
    booked = [_day(4), "8:00 AM"]
    ap.QUEUE.write_text(json.dumps({"items": [{"slug": "gta6-x", "item": "short", "en": booked}]}))
    _cli(monkeypatch, str(world["ep"]), "--at", " ".join(booked))
    assert ap._load()["gta6-x:short:youtube-en"]["publish"] == booked
    park = list(reserve.parking_slot("en", _today(), {"items": []}))
    _cli(monkeypatch, str(world["ep"]), "--at", " ".join(park))
    rec = ap._load()["gta6-x:short:youtube-en"]
    assert rec["publish"] == park and rec["state"] == "NEEDS_REVIEW"              # far out: waits for the fact window
    _cli(monkeypatch, str(world["ep"]), "--at", "now")
    assert ap._load()["gta6-x:short:youtube-en"]["publish"] == "now"


# ---------- GH-4: the description YouTube gets ----------

@pytest.fixture
def no_cut_registry(tmp_path, monkeypatch):
    from studio import affscan, sources
    monkeypatch.setattr(sources, "CUT_FILE", tmp_path / "cut-claims.json")
    monkeypatch.setattr(affscan, "allowed", lambda prop, c=None: False)   # YouTube is not a listed Associates property
    return sources.CUT_FILE


def test_es_gate_scans_the_sent_description_too(world, monkeypatch, no_cut_registry):  # noqa: F811
    from studio import youtube_es
    _spanish(world)
    assert ap.evaluate(world["ep"], "short", "youtube-es", ES_SLOT, now=NOW)["state"] == "AUTO_APPROVED"
    # an Amazon link only in the uploader's own lines: the rendered -es.txt alone would have passed
    monkeypatch.setattr(youtube_es, "SITE_ES", "🌴 Guías: https://www.amazon.com/dp/B000TEST01")
    r = ap.evaluate(world["ep"], "short", "youtube-es", ES_SLOT, now=NOW)
    assert r["state"] == "BLOCKED"
    assert any(b.startswith("sent description: Amazon link") for b in r["blockers"]), r["blockers"]


def test_es_gate_finds_a_cut_claim_in_the_sent_description(world, monkeypatch, no_cut_registry):  # noqa: F811
    from studio import youtube_es
    no_cut_registry.write_text(json.dumps({"claims": [{"phrase": "pays nothing"}]}))
    monkeypatch.setattr(youtube_es, "NOT_AFFILIATED", "Canal de fans. Dato: the fish pays nothing.")
    _spanish(world)
    r = ap.evaluate(world["ep"], "short", "youtube-es", ES_SLOT, now=NOW)
    assert any(b == "sent description: cut claim 'pays nothing' (content/learn/cut-claims.json)" for b in r["blockers"]), r


def test_es_approval_is_bound_to_the_sent_description(world, monkeypatch, no_cut_registry):  # noqa: F811
    from studio import youtube_es
    ep = _spanish(world)
    rec = ap.evaluate(world["ep"], "short", "youtube-es", ES_SLOT, now=NOW)
    sent = youtube_es.final_description(ep, ep["short_es"])
    assert rec["state"] == "AUTO_APPROVED" and rec["sent_description_sha256"] == ap.sent_description_sha256(sent)
    ap.require("gta6-x", "short", "youtube-es", publish=ES_SLOT, now=NOW, description=sent)
    ap.require("gta6-x", "short", "youtube-es", publish=ES_SLOT, now=NOW)            # other callers: as before
    monkeypatch.setattr(youtube_es, "NOT_AFFILIATED", "Otro texto legal.")          # a code change after the gate
    with pytest.raises(ap.Blocked, match="evaluate again"):
        ap.require("gta6-x", "short", "youtube-es", publish=ES_SLOT, now=NOW,
                   description=youtube_es.final_description(ep, ep["short_es"]))
    assert ap._load()["gta6-x:short:youtube-es"]["state"] == "NEEDS_REVIEW"


def test_es_record_without_the_sent_hash_is_evaluated_again(world, no_cut_registry):  # noqa: F811
    from studio import youtube_es
    ep = _spanish(world)
    ap.evaluate(world["ep"], "short", "youtube-es", ES_SLOT, now=NOW)
    d = ap._load()
    d["gta6-x:short:youtube-es"].pop("sent_description_sha256")                    # evaluated before Dec 23
    ap._save(d)
    with pytest.raises(ap.Blocked, match="evaluate again"):
        ap.require("gta6-x", "short", "youtube-es", publish=ES_SLOT, now=NOW,
                   description=youtube_es.final_description(ep, ep["short_es"]))


def test_es_upload_meta_is_what_the_uploader_sends():
    ep = {"es": {"title": "nunca enviado"}, "short_es": {"title": "t"}, "shorts": [{"id": "news", "es": {"title": "n"}}]}
    assert ap.es_upload_meta(ep, "short") == {"title": "t"}
    assert ap.es_upload_meta(ep, "news") == {"title": "n"}
    assert ap.es_upload_meta({"es": {"title": "x"}}, "short") == {}                  # the uploader never sends ep['es']
    # the hash is of what upload() sends: subscribe line, YouTube-safe characters, first 4,900 characters
    from studio.youtube_upload import with_subscribe, yt_safe
    import hashlib
    d = "Uno > dos\n\nresto"
    assert ap.sent_description_sha256(d) == hashlib.sha256(yt_safe(with_subscribe(d, "es"))[:4900].encode()).hexdigest()


# ---------- GH-6: held private on purpose ----------

HELD = "Zz0_heldvid"
LIVE = "Zz0_liveid1"


def _held_world(world, monkeypatch, answer, hold=True, hold_slot=("2026-11-28", "7:00 PM")):  # noqa: F811
    from studio import youtube_es
    monkeypatch.setattr(youtube_es, "config", lambda: {})
    monkeypatch.setattr(youtube_es, "token_for", lambda *a: "tok")
    held = _sched(HELD, t="7:00 PM", slug="gta6-held", platform="youtube-es")
    recs = {"gta6-held:short:youtube-es": held, "gta6-x:short:youtube-en": _sched(LIVE)}
    items = [{"slug": "gta6-x", "item": "short", "en": list(SLOT)}, {"slug": "gta6-held", "item": "short"}]
    if hold:
        items[1]["es_held"] = {"slot": list(hold_slot), "why": "semantic audit: 2 lines lack sources", "at": "2026-11-27"}
    ap.QUEUE.write_text(json.dumps({"items": items}))
    calls = _verify_world(world, monkeypatch, recs, answer)
    return calls, held


def _answer(held_status):
    return lambda m, u: {"items": [v for v in ({"id": LIVE, "status": {"privacyStatus": "public"}},
                                               {"id": HELD, "status": held_status} if held_status else None)
                                   if v and v["id"] in u]}


def _log(world):  # noqa: F811
    p = world["out"] / "verify.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def test_gh6_a_queue_hold_that_youtube_confirms_is_one_line_and_no_log(world, monkeypatch):  # noqa: F811
    _, held = _held_world(world, monkeypatch, _answer({"privacyStatus": "private", "uploadStatus": "processed"}))
    lines = ap.verify(now=dt.datetime(2026, 11, 28, 20, 0, tzinfo=ap.ET))
    assert not any("NOT PUBLIC" in x for x in lines), lines
    by_design = [x for x in lines if "held private by design" in x]
    assert len(by_design) == 1 and HELD in by_design[0] and "semantic audit" in by_design[0], lines
    assert any(x.startswith("PUBLISHED") and LIVE in x for x in lines), lines   # the others are verified as before
    store = ap._load()
    assert store["gta6-held:short:youtube-es"] == held                         # record left exactly as it was
    assert store["gta6-x:short:youtube-en"]["state"] == "PUBLISHED"
    assert [e["video"] for e in _log(world)] == [LIVE]                           # no log row for the hold


@pytest.mark.parametrize("case", ["no hold", "other slot", "scheduled again", "gone"])
def test_gh6_anything_else_is_still_not_public(world, monkeypatch, case):  # noqa: F811
    status = {"privacyStatus": "private", "uploadStatus": "processed"}
    if case == "scheduled again":
        status["publishAt"] = "2026-11-29T00:00:00Z"                              # private WITH a publish time
    _held_world(world, monkeypatch, _answer(None if case == "gone" else status), hold=case != "no hold",
                hold_slot=("2026-11-29", "7:00 PM") if case == "other slot" else ("2026-11-28", "7:00 PM"))
    lines = ap.verify(now=dt.datetime(2026, 11, 28, 20, 0, tzinfo=ap.ET))
    assert any("NOT PUBLIC" in x and HELD in x for x in lines), (case, lines)
    assert not any("held private by design" in x for x in lines), (case, lines)
    assert HELD in [e["video"] for e in _log(world)]


def test_gh6_a_hold_needs_a_reason_and_a_slot():
    q = {"items": [{"slug": "a", "item": "short", "es_held": {"slot": ["2026-12-01", "7:00 PM"], "why": "audit"}},
                   {"slug": "b", "item": "short", "en_held": {"slot": ["2026-12-01", "8:00 AM"], "why": " "}},
                   {"slug": "c", "item": "short", "en_held": {"why": "no slot"}},
                   {"slug": "d", "item": "short", "es_held": "text only"}]}
    assert set(ap.queue_holds(q)) == {("a", "short", "youtube-es")}
