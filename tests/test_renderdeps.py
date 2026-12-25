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


def test_a_corrected_drawing_makes_the_render_stale_but_other_videos_keep_their_fingerprint(tmp_path, monkeypatch):
    """Dec 25 (review V1): eight finished Shorts still showed a drawing that had been corrected under the same name."""
    monkeypatch.setattr(renderdeps, "ROOT", tmp_path)
    (tmp_path / "media" / "art").mkdir(parents=True)
    pic = tmp_path / "media" / "art" / "hole-near.jpg"
    pic.write_bytes(b"old")
    ep = {"short": [{"text": "a", "chart": {"type": "kinetic", "lines": ["A"], "bg": "photo:media/art/hole-near.jpg"}}]}
    before = renderdeps.video_inputs(ep)
    pic.write_bytes(b"corrected")
    assert renderdeps.h(before) != renderdeps.h(renderdeps.video_inputs(ep))
    plain = renderdeps.video_inputs({"short": [{"text": "a", "chart": {"type": "kinetic", "bg": "photo:media/official/x.jpg"}}]})
    assert "art" not in plain


def test_the_lane_changes_the_render():
    seg = {"short": [{"text": "a"}]}
    assert renderdeps.h(renderdeps.video_inputs(seg)) != renderdeps.h(renderdeps.video_inputs({**seg, "lane": "console"}))
