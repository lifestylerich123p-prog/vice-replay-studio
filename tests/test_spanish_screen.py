"""Owner Nov 29: every on-screen line of a Spanish Short is Spanish ("THE AIRPORT" reached a Spanish render)."""
from studio.approvals import english_on_spanish


def test_english_headline_on_spanish_short_is_flagged():
    segs = [{"headline": "THE AIRPORT", "headline_es": "THE AIRPORT", "chart_es": {"type": "map", "label": "≈ aeropuerto"}}]
    assert english_on_spanish(segs)
    segs[0]["headline_es"] = "EL AEROPUERTO"
    assert english_on_spanish(segs) == []


def test_missing_spanish_headline_falls_back_to_english_and_is_flagged():
    assert english_on_spanish([{"headline": "NEXT ONE", "chart_es": {"type": "kinetic", "lines": ["EL SIGUIENTE"]}}])


def test_game_place_names_are_allowed():
    segs = [{"headline_es": "LITTLE CUBA", "chart_es": {"type": "kinetic", "lines": ["PORT VICE CITY", "DOWNTOWN"]}},
            {"headline_es": "KEY LENTO", "chart_es": {"type": "text", "text": "Chuck's Tackle & Shot", "sub": "según las guías"}}]
    assert english_on_spanish(segs) == []


def test_card_sub_lines_are_checked_too():
    assert english_on_spanish([{"headline_es": "PESCA", "chart_es": {"type": "text", "text": "Atrapas", "sub": "according to guides"}}])


def test_console_and_service_names_are_allowed():
    """Nov 30: "XBOX ONE: SÍ" was flagged because "one" is on the English word list."""
    segs = [{"headline_es": "PS4: NO", "chart_es": {"type": "kinetic", "lines": ["XBOX ONE: SÍ", "POR LA NUBE"]}},
            {"headline_es": "NUBE", "chart_es": {"type": "text", "text": "Xbox Series X|S y PS Portal", "sub": "con PlayStation Plus Premium o Game Pass"}}]
    assert english_on_spanish(segs) == []


def test_english_next_to_a_console_name_is_still_flagged():
    assert english_on_spanish([{"headline_es": "XBOX ONE", "chart_es": {"type": "text", "text": "Xbox One works in the cloud"}}])


def test_emoji_on_a_card_is_flagged_in_both_languages():
    """Dec 7 (lesson L-emoji-on-card): the card fonts have no emoji glyphs, so '🏦 OR 😭' rendered as two empty boxes."""
    from studio.approvals import emoji_on_card
    assert emoji_on_card([{"headline": "PLAN THE GETAWAY", "chart": {"type": "kinetic", "lines": ["DID IT WORK?", "🏦 OR 😭"]}}])
    assert emoji_on_card([{"headline_es": "LISTO ✅", "chart_es": {"type": "kinetic", "lines": ["¿TE SALIÓ?"]}}])
    assert emoji_on_card([{"headline": "OK", "chart": {"type": "list", "items": [{"name": "Bank 🏦"}]}}])
    assert emoji_on_card([{"headline": "PLAN THE GETAWAY", "headline_es": "PLANEA LA HUIDA",
                           "chart": {"type": "kinetic", "lines": ["DID IT WORK?", "YES OR NO?"]},
                           "chart_es": {"type": "kinetic", "lines": ["¿TE SALIÓ?", "¿SÍ O NO?"]}}]) == []
