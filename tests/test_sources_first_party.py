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
    status, _, probs = sources.verdict(_claim(extra=guides))
    assert status == "reported" and any("not counted" in p for p in probs)


def test_conflict_beats_first_party():
    c = _claim("own_product")
    c["conflicting"] = True
    assert sources.verdict(c)[0] == "conflicting"
