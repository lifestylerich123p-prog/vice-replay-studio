"""Owner Dec 8 (growth-monetization-dec8): validate claims and the gate's text checks BEFORE rendering
(studio/preflight.py), so a script problem costs a fix, not a re-render. No check is new or weaker: the pre-render
check calls the gate's own functions."""
import datetime as dt
import json

from studio import approvals, preflight, sources

OLD = dt.date(2026, 11, 1)    # before config claims_required_from (2026-11-30)
NOW = dt.date(2026, 12, 8)


def _ep(**kw):
    ep = {"slug": "gta6-x", "short_title": "GTA 6 x location #GTA6 #Shorts", "short_description": "Where x is.",
          "sources": ["A - a", "B - b"],
          "short": [{"text": "X is in Key Lento, by the pier.", "chart": {"type": "kinetic", "lines": ["X: KEY LENTO"]}},
                    {"text": "Follow for spot 2.", "chart": {"type": "map", "at": "Key Lento"}}]}
    ep.update(kw)
    return ep


def test_clean_script_passes():
    assert preflight.check(_ep(), ("en",), today=OLD)[0] == []


def test_claims_are_validated_before_the_render():
    """The ledger is needed before rendering (the gate needs it before publishing anyway), and its blockers stop it."""
    block = preflight.check(_ep(), ("en",), today=NOW)[0]
    assert any("no claim ledger" in b for b in block)
    assert any("fewer than 2 sources" in b for b in preflight.check(_ep(sources=["A"]), ("en",), today=OLD)[0])


def test_uses_the_gates_own_claim_rules(monkeypatch):
    """Same function as studio.approvals.checks: a blocker there is a blocker here (no parallel rule set to drift)."""
    monkeypatch.setattr(sources, "evaluate", lambda ep: {"claims": [], "blockers": ["unsupported material claim: 'x'"],
                                                         "advice": []})
    block = preflight.check(_ep(claims=[{"claim": "x"}]), ("en",), today=NOW)[0]
    assert block == ["claims: unsupported material claim: 'x'"]


def test_spanish_screen_title_and_voice_checks(monkeypatch):
    segs = [dict(s, text_es="Está en Key Lento.", headline_es="THE AIRPORT") for s in _ep()["short"]]
    ep = _ep(short=segs, short_es={"title": "Dónde está X"})
    block = preflight.check(ep, ("en", "es"), today=OLD)[0]
    assert any("English words on the Spanish Short's screen" in b for b in block)
    assert any("Spanish title doesn't mention GTA 6" in b for b in block)
    # an English-only run (studio.ship --no-es) doesn't stop on the Spanish render's problems
    assert preflight.check(ep, ("en",), today=OLD)[0] == []
    monkeypatch.setattr(approvals, "piper_unclear", lambda segs, voice: ["segment 1: 'guías'"])
    ok = _ep(short=[dict(s, text_es="Está aquí.") for s in _ep()["short"]], short_es={"title": "GTA 6: dónde está X"})
    assert any("can't say clearly" in b for b in preflight.check(ok, ("es",), today=OLD)[0])


def test_emoji_on_card_and_english_title():
    segs = [{"text": "Comment below.", "chart": {"type": "kinetic", "lines": ["Comment 👇"]}}] + _ep()["short"][1:]
    assert any("emoji on a card" in b for b in preflight.check(_ep(short=segs), ("en",), today=OLD)[0])
    assert any("doesn't mention GTA 6" in b
               for b in preflight.check(_ep(short_title="Where is x #Shorts"), ("en",), today=OLD)[0])


def test_first_try_rate_is_logged(tmp_path):
    log = tmp_path / "preflight-log.jsonl"
    preflight.log("a", ["QA: x"], path=log)
    preflight.log("a", [], path=log)          # a fixed second try doesn't change a's first result
    preflight.log("b", [], path=log)
    preflight.log("c", ["claims: y"], skipped="owner hotfix", path=log)
    s = preflight.stats(log)
    assert "1/3 episodes (33%) passed on the first check" in s and "skipped 1x" in s
    rec = json.loads(log.read_text().splitlines()[-1])
    assert rec["skipped"] == "owner hotfix" and rec["pass"] is False
