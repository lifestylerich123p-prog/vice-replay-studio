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


def test_hedged_claim_needs_spanish_keywords_before_the_render():
    """Dec 22 (audit F7): "Key Cloner" never matched "clonador de llaves", so the Spanish line was never hedge-checked."""
    claim = {"claim": "The Key Cloner comes in Chapter 3", "material": True, "wording": "hedged",
             "keywords": ["Key Cloner", "Chapter 3"]}
    segs = [{"text": "You need the Key Cloner, from Chapter 3 according to guides.",
             "text_es": "Necesitas el clonador de llaves, del capítulo tres según las fuentes."}] + _ep()["short"][1:]
    segs[1] = dict(segs[1], text_es="Sigue para el lugar 2.")
    ep = _ep(short=segs, short_es={"title": "GTA 6: dónde está X"}, claims=[claim])
    block = preflight.check(ep, ("en", "es"), today=OLD)[0]
    assert any("short[0].text_es shows none of the keywords" in b and "keywords_es" in b for b in block)
    assert not any("keywords_es" in b for b in preflight.check(ep, ("en",), today=OLD)[0])  # English-only run
    fixed = _ep(short=segs, short_es=ep["short_es"], claims=[dict(claim, keywords_es=["clonador de llaves"])])
    assert not any("keywords_es" in b for b in preflight.check(fixed, ("en", "es"), today=OLD)[0])
    fact = _ep(short=segs, short_es=ep["short_es"], claims=[dict(claim, wording="fact")])
    block, advice = preflight.check(fact, ("en", "es"), today=OLD)
    assert not any("keywords_es" in b for b in block) and any("keywords_es" in a for a in advice)


def test_backup_readability_is_advice_never_a_blocker(monkeypatch, tmp_path):
    """Dec 23 (upgrade scan round 2 F5-production-backup-signal): quotes on hosts the GitHub backup's runner could not
    read in its rehearsals are reported as ADVICE (that backup holds such a Short when it must re-check the facts
    itself); the blockers are identical with or without it; no rehearsal data says "unknown", never "0"."""
    from studio import sourcecheck
    monkeypatch.setattr(sources, "evaluate", lambda ep: {"claims": [], "blockers": [], "advice": []})
    claims = [{"claim": "x", "evidence": [{"url": "https://game8.co/games/GTA-6/archives/1", "quote": "q" * 20},
                                          {"url": "https://www.gtabase.com/a", "quote": "r" * 20}]}]
    ep = _ep(claims=claims)
    acc = tmp_path / "backup-access.json"
    acc.write_text(json.dumps({"hosts": {"game8.co": {"status": "blocked", "pages": "0/4",
                                                      "statuses": {"error-202": 4}, "tested": "2026-12-23"},
                                         "www.gtabase.com": {"status": "readable", "pages": "2/2",
                                                             "statuses": {"readable": 2}, "tested": "2026-12-23"}}}))
    monkeypatch.setattr(sourcecheck, "BACKUP_ACCESS", acc)
    block, advice = preflight.check(ep, ("en",), today=NOW)
    line = [a for a in advice if a.startswith("backup: ")]
    assert line == ["backup: if the GitHub backup has to re-check this Short's facts on an outage day, it HOLDS it: "
                    "1 of 2 quotes are on hosts its runner could not read in the rehearsals: game8.co x1 (error-202, "
                    "tested 2026-12-23)"]
    assert not any(b.startswith("backup") for b in block)
    monkeypatch.setattr(sourcecheck, "BACKUP_ACCESS", tmp_path / "missing.json")
    block2, advice2 = preflight.check(ep, ("en",), today=NOW)
    assert block2 == block
    assert [a for a in advice2 if a.startswith("backup: ")][0].startswith("backup: unknown whether the GitHub backup "
                                                                          "could re-read this Short's 2 quote(s)")

    def boom(ep):
        raise TypeError("bad file")
    monkeypatch.setattr(sourcecheck, "backup_line", boom)
    block3, advice3 = preflight.check(ep, ("en",), today=NOW)
    assert block3 == block
    assert "backup: unknown (the rehearsal readability check failed: TypeError)" in advice3


def test_total_and_absence_claims_ask_for_a_listed_search():
    """Dec 24: 'one guide only', 'both ways' and 'las fuentes coinciden en dos formas' were wrong three times in one night
    (three guides reported a third Thrax spot). Advice until the episode says what was searched."""
    ep = _ep(short_description="The only way to get it, and guides agree.")
    ep["short_es"] = dict(ep.get("short_es") or {}, description="Las fuentes coinciden en dos formas de conseguirlo.")
    block, advice = preflight.check(ep, ("en",), today=OLD)
    hit = [a for a in advice if a.startswith("total:")]
    assert len(hit) == 1 and "The only way" in hit[0] and "Las fuentes coinciden" in hit[0]
    assert not [b for b in block if "total" in b]          # never a blocker
    ep["total_search"] = "Dec 24: site search on 6 guides for other spots, none found"
    assert not [a for a in preflight.check(ep, ("en",), today=OLD)[1] if a.startswith("total:")]
    # ordinary sentences stay quiet
    for text in ("Two ways to get it, according to guides.", "Dos formas de conseguirlo, según las guías.", "Only at night.",
                 "Push it all the way in.", 'Every spot is in the playlist "GTA 6 Map: Where to Find It"'):
        assert not preflight.total_claims({"short_description": text})


def test_the_qa_fact_flags_stop_the_script_before_the_render():
    """Dec 25: "confirmed" with no official source passed here and only stopped at studio.vice publish, after the render."""
    on_pc = [{"text": "Mods on PC can switch off trophies.", "chart": {"type": "kinetic", "lines": ["MODS ON PC"]}},
             {"text": "Follow for spot 2.", "chart": {"type": "map", "at": "Key Lento"}}]
    urls = ["https://one.example/a", "https://two.example/b"]
    block = preflight.check(_ep(short=on_pc, sources=urls, claim_status="confirmed"), ("en",), today=OLD)[0]
    assert any("no official source" in b for b in block)
    assert any("without a claim status" in b for b in preflight.check(_ep(short=on_pc, sources=urls), ("en",), today=OLD)[0])
    assert preflight.check(_ep(short=on_pc, sources=urls, claim_status="community-found"), ("en",), today=OLD)[0] == []


def test_a_spoken_line_left_over_from_the_old_text_is_named():
    """Dec 28: 5 of 31 reworded Shorts kept the old voice-only line; the captions and the voice would have disagreed."""
    def lines(written, spoken, a="text_es", b="say_es"):
        return preflight.old_spoken_lines(_ep(short=[{a: written, b: spoken}]))
    old = lines("Ahora, en tu celular o tu PC, abre Bluetooth y elige el control.",
                "Elígelo en la lista de Blútuz de ese dispositivo.")
    assert len(old) == 1 and "celular" in old[0] and "say_es" in old[0]
    assert "laboratorio" in lines("Luego otro correo, en el laboratorio submarino.", "Luego otro correo.")[0]
    # spelled for the voice on purpose: names, numbers, accents, split words
    assert lines("En Capri, el salón es Hair By Clair.", "En Capri, el salón es Jer Bai Cler.") == []
    assert lines("Con los cinco, el código es 1010.", "Con los cinco, el código es diez diez.") == []
    assert lines("One database copied it.", "One data base copied it.", "text", "say") == []
    ep = _ep()
    ep["short"][0].update(text_es="Ahora abre la lista.", say_es="Elígelo.")
    block, advice = preflight.check(ep, ("es",), today=OLD)
    assert [b for b in block if b.startswith("voice:")] and not [a for a in advice if a.startswith("voice:")]
    ep["short"][0].update(text_es="Ahora abre la lista.", say_es="Ahora abre el menú.")   # one word: could be on purpose
    block, advice = preflight.check(ep, ("es",), today=OLD)
    assert [a for a in advice if a.startswith("voice:")] and not [b for b in block if "voice" in b]


def test_a_spanish_line_the_voice_garbles_is_a_blocker_before_the_render():
    ep = _ep(short_es={"title": "x"})
    ep["short"][0].update(text_es="GTA 6 tiene cinco capítulos.")
    assert [b for b in preflight.check(ep, ("es",), today=OLD)[0] if "starts with 'GTA'" in b]
    assert not [b for b in preflight.check(ep, ("en",), today=OLD)[0] if "starts with 'GTA'" in b]


def test_a_quote_that_starts_with_the_map_lists_number_is_named():
    """Dec 29: GTABase renumbered its map list and two booked Shorts would have been held for a fact that never changed."""
    def ep(url, quote):
        return _ep(claims=[{"claim": "x", "evidence": [{"url": url, "quote": quote}]}])
    spots = "https://www.gtabase.com/gta-6/map/?feature=scoop-container"
    assert preflight.numbered_quotes(ep(spots, "#330 SCOOP Container: Port Gellhorn #2 C3 Port Gellhorn"))
    assert not preflight.numbered_quotes(ep(spots, "SCOOP Container: Port Gellhorn #2 C3 Port Gellhorn"))
    assert not preflight.numbered_quotes(ep("https://www.powerpyx.com/gta-6-all-golf-course-locations/", "#4 – Leaf Links"))
