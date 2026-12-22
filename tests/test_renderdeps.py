"""Dec 22 (audit F5): the render manifest's on-screen text ("shown") holds every word on a card, not only its
text/title/sub/lines, so a cut or removed claim on a map label or a list row is found in the render too."""
from studio import renderdeps


def test_shown_text_has_labels_items_and_options_per_language():
    ep = {"short": [{"text": "Find the book.", "text_es": "Busca el libro.",
                     "chart": {"type": "map", "at": "Millport", "label": "New Austin book", "bg": "photo:x.jpg"},
                     "chart_es": {"type": "list", "title": "Lugares", "items": [["El desagüe", 2]], "locale": "es"}},
                    {"text": "Quiz.", "chart": {"type": "quiz", "q": "Which station?", "options": ["Rebel", "Flash"]}}]}
    en = renderdeps.shown_text(ep, "short", "en")
    assert en == ["Find the book.", "New Austin book", "Quiz.", "Which station? Rebel Flash"]
    es = renderdeps.shown_text(ep, "short", "es")
    assert "Lugares" in es and "El desagüe 2" in es
    assert not any("photo:" in t or "Millport" in t or "kinetic" in t for t in en + es)  # layout keys are not text
