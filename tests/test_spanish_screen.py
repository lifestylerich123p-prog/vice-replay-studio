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
