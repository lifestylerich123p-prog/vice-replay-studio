"""Impl 002.3 #4 (owner Dec 6): removed claims are looked for in every format, not only the script: the rendered
description (.txt), narration/captions (.timings.json), on-screen text (render manifest "shown") and the website page the
video links to. Website pages are long, so a lone common word ('ocean' in 'Ocean View Hotel') is not a hit there."""
import json

from studio import renderdeps, sources

CLAIM = {"claim": "Fan estimates count the ocean", "keywords": ["count the ocean", "cuentan el mar", "ocean", "océano"]}
COMBINED = {"claim": "Leonida is GTA 4 + GTA 5 + RDR2 combined", "keywords": ["combined", "juntos", "GTA 4", "GTA IV"]}


def _video(tmp_path, txt="TITLE\nGTA 6 map size\n\nDESCRIPTION\nHow big it is.\n", timings=None):
    v = tmp_path / "ep-short-es.mp4"
    v.write_bytes(b"v")
    v.with_suffix(".txt").write_text(txt)
    if timings is not None:
        v.with_suffix(".timings.json").write_text(json.dumps(timings))
    return v


def test_rendered_description_and_spanish_captions_are_checked(tmp_path):
    ep = {"claims_removed": [COMBINED]}
    v = _video(tmp_path, timings=[{"text": "", "text_es": "Es GTA IV, GTA V y RDR2 juntos."}])
    probs = sources.rendered_claim_problems(ep, v)
    assert any("timings.json[0].text_es" in p for p in probs)
    v2 = _video(tmp_path, txt="TITLE\nx\n\nDESCRIPTION\nBigger than GTA 4 and 5 combined.\n", timings=[])
    assert any("ep-short-es.txt" in p for p in sources.rendered_claim_problems(ep, v2))


def test_clean_render_passes(tmp_path):
    v = _video(tmp_path, timings=[{"text": "Bigger than GTA 5.", "text_es": "Más grande que GTA 5."}])
    assert sources.rendered_claim_problems({"claims_removed": [COMBINED]}, v) == []


def test_manifest_keeps_what_the_language_render_showed(tmp_path, monkeypatch):
    monkeypatch.setattr(renderdeps, "ROOT", tmp_path)
    ep = {"short": [{"text": "It's big.", "text_es": "Es enorme.", "headline": "BIG", "headline_es": "ENORME",
                     "chart": {"title": "Size", "lines": ["GTA 4 + GTA 5 combined"]},
                     "chart_es": {"title": "Tamaño", "lines": ["GTA IV + GTA V juntos"]}}]}
    v = _video(tmp_path)
    m = renderdeps.write(v, ep, "short", "es")
    assert m["shown"] == ["Es enorme.", "ENORME", "Tamaño GTA IV + GTA V juntos"]
    ep["short"][0]["chart_es"] = {"title": "Tamaño", "lines": ["Más grande que GTA V"]}   # script corrected later
    assert renderdeps.status(v, ep, "short", "es") == "stale-video"
    probs = sources.rendered_claim_problems({"claims_removed": [COMBINED]}, v)
    assert any("shown[2]" in p for p in probs)
    renderdeps.write_package(v, ep, "short", "es")          # --meta-only never refreshes the on-screen snapshot
    assert "GTA IV + GTA V juntos" in json.loads(v.with_suffix(".inputs.json").read_text())["shown"][2]


def test_cut_claim_phrase_in_a_render_is_caught(tmp_path, monkeypatch):
    monkeypatch.setattr(sources, "cut_phrases", lambda: ["new austin"])
    v = _video(tmp_path, txt="TITLE\nx\n\nDESCRIPTION\nThe New Austin book is in Millport.\n")
    assert any("cut claim 'new austin'" in p for p in sources.rendered_claim_problems({}, v))


def test_site_matching_is_strict_on_long_pages():
    assert sources._claim_hit(CLAIM, "parked outside the Ocean View Hotel in Vice Beach", strict=True) is None
    assert sources._claim_hit(CLAIM, "parked outside the Ocean View Hotel", strict=False) == "ocean"   # short texts
    assert sources._claim_hit(CLAIM, "some fan maps count the ocean around the Keys", strict=True) == "count the ocean"
    assert sources._claim_hit(COMBINED, "as big as GTA 4, GTA 5 and RDR2 combined", strict=True)
    far = "GTA 4 " + "word " * 60 + " combined"
    assert sources._claim_hit(COMBINED, far, strict=True) is None


def test_only_the_linked_page_of_each_language_is_checked(tmp_path):
    site = tmp_path / "site"
    for path, body in (("guides/gta-6-map-size", "Clean page."),
                       ("es/guias/mapa-gta-6", "Leonida es GTA IV, GTA V y RDR2 juntos."),
                       ("guides/other", "GTA 4 and GTA 5 combined")):
        (site / path).mkdir(parents=True)
        (site / path / "index.html").write_text(f"<p>{body}</p>")
    ep = {"slug": "m", "site_target": "/guides/gta-6-map-size/", "site_target_es": "/es/guias/mapa-gta-6/",
          "claims_removed": [COMBINED]}
    probs = sources.site_claim_problems(ep, site=site)
    assert len(probs) == 1 and "/es/guias/mapa-gta-6/" in probs[0]
    assert sources.site_claim_problems(ep, ("en",), site=site) == []
    assert sources.site_claim_problems({"site_target": "/guides/other/"}, site=site) == []   # nothing removed
