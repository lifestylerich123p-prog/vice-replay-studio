"""Owner Nov 30 claim_gate spec: FIRST_PARTY_DATA passes only for claims about our own product."""
from studio import sources


def _claim(scope=None, checked="direct", extra=()):
    c = {"claim": "our map pins 11 easter eggs", "material": True, "keywords": ["11"], "wording": "fact",
         "evidence": [{"url": "https://vicereplay.com/guides/gta-6-map-leonida-places/", "type": "first-party",
                       "checked": checked, "supports": "counted in site/map-pins.json"}, *extra]}
    if scope:
        c["scope"] = scope
    return c


def test_first_party_own_product_passes():
    status, conf, probs = sources.verdict(_claim("own_product"))
    assert (status, conf) == ("confirmed", "high") and not probs
    assert sources.basis(_claim("own_product"), status).startswith("first-party")


def test_first_party_outside_own_product_blocks():
    status, _, probs = sources.verdict(_claim())
    assert status == "unsupported" and any("own product" in p for p in probs)
    ev = sources.evaluate({"claims": [_claim()], "short": [{"text": "11 eggs"}]})
    assert ev["blockers"]


def test_first_party_must_be_read_directly():
    status, _, probs = sources.verdict(_claim("own_product", checked="search-summary"))
    assert status == "unsupported" and any("direct" in p for p in probs)


def test_first_party_not_counted_for_game_claims():
    guides = [{"url": f"https://{h}/x", "type": "guide", "checked": "search-summary", "supports": "s"}
              for h in ("a.com", "b.com")]
    c = _claim(extra=guides)
    c["kind"] = "reporting"  # Dec 1: a gameplay ("game") claim on search summaries alone is now 'unverified' (held)
    status, _, probs = sources.verdict(c)
    assert status == "reported" and any("not counted" in p for p in probs)


def test_conflict_beats_first_party():
    c = _claim("own_product")
    c["conflicting"] = True
    assert sources.verdict(c)[0] == "conflicting"


def test_gameplay_instruction_needs_a_directly_read_source():
    """Owner Nov 30 + Dec 1: search summaries alone never carry a gameplay instruction, however many and however
    the line is worded; one directly read source (or official / first-hand) is required."""
    ss = [{"url": f"https://{h}/x", "type": "guide", "checked": "search-summary", "supports": "s"}
          for h in ("a.com", "b.com", "c.com", "d.com")]
    c = {"claim": "The first hunt starts at Mount Kalaga", "material": True, "keywords": ["Mount Kalaga"],
         "wording": "hedged", "evidence": ss}
    status, _, probs = sources.verdict(c)
    assert status == "unverified" and any("search summaries" in p for p in probs)
    ev = sources.evaluate({"claims": [c], "short": [{"text": "Guides say it starts at Mount Kalaga."}]})
    assert ev["blockers"]                                  # 'Guides say' doesn't make it publishable
    direct = dict(ss[0], checked="direct")
    assert sources.verdict(dict(c, evidence=[direct] + ss[1:]))[0] != "confirmed"   # owner Dec 2: summaries never the 2nd source
    two = [dict(ss[0], checked="direct"), dict(ss[1], checked="direct")]
    assert sources.verdict(dict(c, evidence=two))[0] == "confirmed"
    assert sources.verdict(dict(c, kind="reporting"))[0] == "reported"   # reporting about players/outlets
