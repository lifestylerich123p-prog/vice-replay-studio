"""Owner Nov 30 ("VISUAL ASSETS AND WEBSITE DESIGN IMPROVEMENTS"): the owner's illustrations are registered, only the
publishable ones are in the repo, and every page that shows one labels it as an illustration (EN/ES), with alt text,
real width/height and modern formats."""
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


def entry():
    d = json.loads((ROOT / "rights/registry.json").read_text())
    def find(o):
        if isinstance(o, dict):
            if o.get("id") == "owner-ai-art-2026-11-30":
                return o
            o = list(o.values())
        if isinstance(o, list):
            for v in o:
                r = find(v)
                if r:
                    return r
    return find(d)


class OwnerArt(unittest.TestCase):
    def test_every_file_in_owner_art_is_registered_and_published(self):
        e = entry()
        self.assertIsNotNone(e)
        published = {Path(i["file"]).name for i in e["items"] if i.get("file") and i["status"] == "published"}
        on_disk = {p.name for p in (ROOT / "assets/owner-art").glob("*")}
        self.assertEqual(on_disk, published)          # reference-only images are never stored in the public repo
        for i in e["items"]:
            self.assertRegex(i["sha256_original"], r"^[0-9a-f]{64}$")
            if i["status"] != "published":
                self.assertIsNone(i["file"])

    def test_builder_crops_only_registered_art(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        names = set(re.findall(r'^\s+"([a-z-]+)": \(\d', src[src.index("ART = {"):src.index("ART_WIDTHS")], re.M))
        self.assertTrue(names)
        for n in names:
            self.assertTrue((ROOT / "assets/owner-art" / f"{n}.jpg").exists(), n)

    @unittest.skipUnless((SITE / "index.html").exists(), "site checkout not present")
    def test_pages_label_the_illustrations(self):
        for path, label in (("index.html", "Illustration"), ("guides/index.html", "Illustration"),
                            ("es/index.html", "Ilustración"), ("about/index.html", "Illustration, not real people"),
                            ("es/acerca/index.html", "Ilustración: no son personas reales")):
            html = (SITE / path).read_text()
            if "/img/art/" not in html:
                continue
            self.assertIn(label, html, path)
            for img in re.findall(r'<img src="/img/art/[^>]+>', html):
                self.assertRegex(img, r'width="\d+" height="\d+"', path)
                self.assertRegex(img, r'alt="[^"]{20,}"', path)
            self.assertIn('type="image/avif"', html, path)

    def test_provenance_is_recorded_without_overclaiming(self):
        """Owner Nov 30: generator OpenAI ChatGPT image generation, model version not confirmed, 0 Everygen credits,
        not Rockstar art / gameplay / the game map, commercial use subject to OpenAI terms, never 'exclusive'."""
        e = entry()
        self.assertIn("OpenAI ChatGPT", e["generator"])
        self.assertEqual(e["generator_model_version"], "not confirmed")
        self.assertEqual(e["everygen_credits_consumed"], 0)
        for k in ("official_rockstar_artwork", "verified_gameplay_screenshot", "actual_game_map", "paid_third_party_generator"):
            self.assertIs(e[k], False, k)
        self.assertIn("https://openai.com/policies/terms-of-use/", e["terms_urls"])
        self.assertIn("not guaranteed exclusive", e["copyright_status"])


if __name__ == "__main__":
    unittest.main()


def test_every_drawn_scene_has_its_own_name():
    """Dec 24: a second `A.back` silently replaced the controller drawing; the saved pictures would have changed at the next redraw."""
    import collections
    import json
    import re
    from pathlib import Path
    art = Path(__file__).resolve().parents[1] / "tools" / "art"
    files = re.findall(r'src="(room\d*\.js)"', (art / "scene.html").read_text())  # Dec 27: scenes live in several files
    assert sorted(files) == sorted(f.name for f in art.glob("room*.js"))
    names = [n for f in files for n in re.findall(r"^A\.(\w+) = ", (art / f).read_text(), re.M)]
    assert [n for n, k in collections.Counter(names).items() if k > 1] == []
    pictures = json.loads((art / "backgrounds.json").read_text())
    assert [n for n, k in collections.Counter(p["name"] for p in pictures).items() if k > 1] == []
    assert sorted({p["scene"] for p in pictures} - set(names)) == ["art3d"]
    code = "".join((art.parent / "art3d" / f).read_text() for f in ("mini.py", "items.py"))  # Dec 29: our 3D miniatures
    minis = [p for p in pictures if p["scene"] == "art3d"]
    assert minis and all(p["name"] == "mini-" + p["opts"]["of"] and f'"{p["opts"]["of"]}": ' in code for p in minis)
    assert not re.search(r"import_scene|wm\.open|\.glb|\.obj\b|urllib|requests", code)  # every shape is ours: nothing loaded or downloaded
