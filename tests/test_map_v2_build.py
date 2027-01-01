"""Dec 7 map release (docs/DEC7-RELEASE.md), built only with VR_MAP_V2=1. Website freeze until Dec 7.

(a) flag OFF: the build is byte-identical to a build of the current main code (whole site, and by name the map pages and
    sitemaps), and nothing of v2 appears.
(b) flag ON: every category page has its language pair + hreflang + canonical, page counts = the registry's reliable
    counts, labels = registry statuses, in the sitemaps, no affiliate link on any map page, no cut claim, every internal
    link resolves to a built file.
(6) saved progress: storage keys, pin ids and numbering identical with the flag on and off.
The three builds come from tests/_mapv2_site.py (one set per test session, in temp copies of the site checkout)."""
import html as _html
import json
import re
import unicodedata
import unittest
from pathlib import Path
from urllib.parse import urlparse

from studio import mapv2
from tests import _mapv2_site as S

ROOT = Path(__file__).resolve().parent.parent
MAP_PAGES = {"en": "guides/gta-6-map-leonida-places/index.html", "es": "es/guias/mapa-gta-6/index.html"}
DOMAIN = "https://vicereplay.com"


def registry():
    return json.loads((ROOT / "content/learn/location-registry.json").read_text())


def pins_src():
    return json.loads((ROOT / "site/map-pins.json").read_text())


def expected_categories():
    """Independent of studio.mapv2: {cat: (reliable, total)} for PUBLISHED pins (kind 'pin'), from the registry."""
    out = {}
    for loc in registry()["locations"]:
        if loc["kind"] != "pin":
            continue
        r, t = out.get(loc["category"], (0, 0))
        out[loc["category"]] = (r + (loc["status"] in {"OFFICIAL_CONFIRMED", "GAMEPLAY_CONFIRMED", "INDEPENDENTLY_CORROBORATED"}), t + 1)
    return out


def text(doc):
    doc = re.sub(r"<script.*?</script>|<style.*?</style>", " ", doc, flags=re.S)
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", doc)))


def vrpins(doc):
    m = re.search(r'<script type="application/json" id="vrpins">(.*?)</script>', doc, flags=re.S)
    return json.loads(m.group(1).replace("<\\/", "</"))


class FlagOffIsTodaysSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = S.builds()
        if not cls.b["base"]:
            raise unittest.SkipTest(cls.b["base_note"])

    def test_map_pages_and_sitemaps_are_byte_identical(self):
        for rel in (*MAP_PAGES.values(), "sitemap.xml", "sitemap-es.xml", "js/vr-map.js", "js/search-en.json",
                    "js/search-es.json", "guides/index.html", "es/guias/index.html", "index.html"):
            self.assertEqual((self.b["off"] / rel).read_bytes(), (self.b["base"] / rel).read_bytes(),
                             f"{rel} differs from the main code's build (ref {self.b['ref'][:10]})")

    def test_the_whole_build_is_byte_identical(self):
        off, base = S.files(self.b["off"]), S.files(self.b["base"])
        changed = sorted(k for k in off.keys() & base.keys() if off[k] != base[k])
        self.assertEqual((sorted(off.keys() - base.keys()), sorted(base.keys() - off.keys()), changed[:20]), ([], [], []))

    def test_nothing_of_v2_without_the_flag(self):
        off = self.b["off"]
        self.assertFalse((off / "js/vr-map-v2.js").exists())
        self.assertFalse((off / "js/vr-fold.js").exists())
        self.assertFalse((off / "es/mapa").exists())
        self.assertEqual([p.name for p in (off / "map").iterdir()], ["index.html"])   # only the typed /map redirect
        for sm in ("sitemap.xml", "sitemap-es.xml"):
            self.assertNotRegex((off / sm).read_text(), r"vicereplay\.com/(map|es/mapa)/")
        for rel in MAP_PAGES.values():
            doc = (off / rel).read_text()
            self.assertIn('<script src="/js/vr-map.js"></script>', doc)
            self.assertNotIn("vr-map-v2", doc)
            self.assertNotIn("data-status=", doc)


class FlagOnPages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = S.builds()
        cls.on = cls.b["on"]
        cls.exp = expected_categories()
        cls.qual = sorted(c for c, (r, _t) in cls.exp.items() if r >= 5)
        cls.reg = {loc["id"]: loc for loc in registry()["locations"] if loc["kind"] == "pin"}

    def page(self, cat, lang):
        return self.on / mapv2.category_path(cat, lang) / "index.html"

    def cat_pages(self):
        return sorted(self.on.glob("map/*/index.html")) + sorted(self.on.glob("es/mapa/*/index.html"))

    def map_and_cat_pages(self):
        return self.cat_pages() + [self.on / p for p in MAP_PAGES.values()]

    def test_pages_exist_for_exactly_the_categories_with_5_reliable_pins(self):
        self.assertTrue(self.qual, "no category qualifies: the test would prove nothing")
        made = {str(p.relative_to(self.on).parent) + "/" for p in self.cat_pages()}
        want = {mapv2.category_path(c, lang) for c in self.qual for lang in ("en", "es")}
        self.assertEqual(made, want)

    def test_every_page_has_its_language_pair_hreflang_and_canonical(self):
        for cat in self.qual:
            en, es = mapv2.category_path(cat, "en"), mapv2.category_path(cat, "es")
            for lang, path, other in (("en", en, es), ("es", es, en)):
                doc = self.page(cat, lang).read_text()
                self.assertIn(f'<html lang="{lang}">', doc)
                self.assertIn(f'<link rel="canonical" href="{DOMAIN}/{path}">', doc)
                self.assertIn(f'<link rel="alternate" hreflang="en" href="{DOMAIN}/{en}">', doc)
                self.assertIn(f'<link rel="alternate" hreflang="es" href="{DOMAIN}/{es}">', doc)
                self.assertIn(f'<link rel="alternate" hreflang="x-default" href="{DOMAIN}/{en}">', doc)
                self.assertIn(f'href="/{other}"', doc, f"{path} doesn't link its {('es' if lang == 'en' else 'en')} pair")

    def test_counts_on_pages_equal_the_registry(self):
        for cat in self.qual:
            n, m = self.exp[cat]
            for lang, word in (("en", "of"), ("es", "de")):
                doc = self.page(cat, lang).read_text()
                self.assertIn(f'data-reliable="{n}" data-total="{m}"', doc)
                self.assertRegex(text(doc), rf"\b{n} {word} {m}\b")
                rows = re.findall(r'<li id="([a-z0-9-]+)" data-status="([A-Z_]*)">', doc)
                self.assertEqual(len(rows), m)
                self.assertEqual(sum(1 for _i, st in rows if st in mapv2.RELIABLE), n)
            for lang in ("en", "es"):   # the map pages' category line says the same number
                self.assertRegex(text((self.on / MAP_PAGES[lang]).read_text()),   # all of them, then how many are cross-checked
                                 rf"\({'' if m == n else f'{m}, '}{n} (cross-checked|contrastad[oa]s)\)")

    def test_labels_come_only_from_the_registry_status(self):
        for p in self.cat_pages():
            lang = "es" if "/es/" in str(p) else "en"
            for pid, st, label in re.findall(
                    r'<li id="([a-z0-9-]+)" data-status="([A-Z_]*)">.*?<small class="vrst vrst-\w+" data-status="\2">'
                    r'<span aria-hidden="true">[^<]*</span>([^<]*)</small>', p.read_text()):
                self.assertEqual(st, self.reg[pid]["status"], pid)
                self.assertEqual(_html.unescape(label), mapv2.STATUS_LABELS[st][lang])
        for lang, rel in MAP_PAGES.items():
            doc = (self.on / rel).read_text()
            data = vrpins(doc)
            for pin in data["pins"]:
                loc = self.reg[pin["id"]]
                self.assertEqual(pin.get("st"), loc["status"], pin["id"])
                self.assertEqual(bool(pin.get("ap")), loc["status"] == "APPROXIMATE" or loc["coord"]["precision"] not in
                                 {"landmark/street", "district", "official map label"}, pin["id"])
                row = re.search(rf'<li id="{pin["id"]}-item">.*?</li>', doc).group(0)
                self.assertIn(f'data-status="{loc["status"]}"', row)
                self.assertIn(_html.escape(mapv2.STATUS_LABELS[loc["status"]][lang]), row)
            self.assertEqual(set(data["st"]), set(mapv2.STATUS_LABELS))
            self.assertIn('<script src="/js/vr-fold.js"></script><script src="/js/vr-map-v2.js"></script>', doc)

    def test_category_pages_are_in_the_sitemaps_with_the_flag_on(self):
        sm, sm_es = (self.on / "sitemap.xml").read_text(), (self.on / "sitemap-es.xml").read_text()
        for cat in self.qual:
            for lang in ("en", "es"):
                self.assertIn(f"<loc>{DOMAIN}/{mapv2.category_path(cat, lang)}</loc>", sm)
            self.assertIn(f"<loc>{DOMAIN}/{mapv2.category_path(cat, 'es')}</loc>", sm_es)
            self.assertNotIn(f"<loc>{DOMAIN}/{mapv2.category_path(cat, 'en')}</loc>", sm_es)

    def test_no_affiliate_link_on_any_map_page(self):
        aff = json.loads((ROOT / "site/affiliates.json").read_text()).get("merchants", {})
        hosts = {"amazon.", "amzn.to", "amzn.com"} | {urlparse(u).hostname for m in aff.values()
                                                       for u in [m.get("tracking_url")] + [x.get("url") for x in (m.get("links") or {}).values()]
                                                       if u and urlparse(u).hostname}
        for p in self.map_and_cat_pages():
            doc = p.read_text()
            hrefs = re.findall(r'href="([^"]+)"', doc)
            bad = [h for h in hrefs if any(x in (urlparse(_html.unescape(h)).hostname or "") for x in hosts)]
            self.assertEqual(bad, [], f"{p.relative_to(self.on)}: affiliate link(s)")
            self.assertNotIn('rel="sponsored', doc, p)
            self.assertNotIn("data-merchant", doc, p)
            self.assertNotRegex(doc, r"[?&]tag=[\w-]+", p)

    def test_no_cut_claim_on_map_pages(self):
        cut = [c["phrase"] for c in json.loads((ROOT / "content/learn/cut-claims.json").read_text())["claims"]
               if c.get("status") != "confirmed"]
        self.assertTrue(cut)
        for p in self.map_and_cat_pages():
            t = text(p.read_text()).lower()
            self.assertEqual([c for c in cut if c.lower() in t], [], p.relative_to(self.on))

    def test_every_internal_link_resolves_to_a_built_file(self):
        for p in self.map_and_cat_pages():
            doc = p.read_text()
            for u in re.findall(r'(?:href|src)="([^"]+)"', doc):
                u = _html.unescape(u)
                if u.startswith(DOMAIN):
                    u = u[len(DOMAIN):] or "/"
                if not u.startswith("/") or u.startswith("//"):
                    continue
                path = urlparse(u).path
                f = self.on / path.lstrip("/")
                f = f / "index.html" if path.endswith("/") else f
                self.assertTrue(f.is_file(), f"{p.relative_to(self.on)} links {u}: no built file")

    def test_search_upgraded_only_with_the_flag(self):
        for rel in ("guides/index.html", "es/guias/index.html", "es/index.html", "index.html"):
            on, off = (self.on / rel).read_text(), (self.b["off"] / rel).read_text()
            self.assertIn("VRF.e1(a,c)", on, rel)
            self.assertNotIn("VRF", off, rel)
        for rel in ("guides/index.html", "es/guias/index.html"):
            self.assertIn("VRF.match(c._vrh||(c._vrh=VRF.fold(c.textContent)),t)", (self.on / rel).read_text())

    def test_search_index_carries_registry_names_and_category_pages(self):
        es = json.loads((self.on / "js/search-es.json").read_text())["items"]
        en = json.loads((self.on / "js/search-en.json").read_text())["items"]
        for cat in self.qual:
            self.assertIn("/" + mapv2.category_path(cat, "es"), {i[3] for i in es})
            self.assertIn("/" + mapv2.category_path(cat, "en"), {i[3] for i in en})
        # Every place is found by every word of its English AND Spanish name in both files. The matcher reads the title and
        # the search words together, word by word (Jan 1: a word already in the title isn't written a second time).
        fold = lambda x: set(re.findall(r"[a-z0-9$]+", "".join(c for c in unicodedata.normalize("NFD", x.lower()) if not unicodedata.combining(c))))
        checked = 0
        for items in (en, es):
            rows = {i[3].split("#")[1]: fold(i[2] + " " + i[4]) for i in items if i[0] in ("spot", "place")}
            self.assertIn("giant-crab", rows)
            for pin, have in rows.items():
                for name in (self.reg.get(pin) or {}).get("name_en"), (self.reg.get(pin) or {}).get("name_es"):
                    if name:
                        checked += 1
                        self.assertEqual(fold(name) - have, set(), f"{pin}: {name}")
        self.assertGreater(checked, 200)
        self.assertTrue(all(not i[3].startswith("/es/") for i in en))
        self.assertTrue(all(i[3].startswith("/es/") for i in es))


class ProgressPreserved(unittest.TestCase):
    """Players' saved progress is keyed by pin id in localStorage: v2 must read exactly what today's site wrote."""
    KEYS = re.compile(r'var KEY = "[^"]+", HIDE = "[^"]+", FAV = "[^"]+", CHAP = "[^"]+";')

    @classmethod
    def setUpClass(cls):
        cls.b = S.builds()

    def test_storage_key_format_is_unchanged(self):
        v1 = (ROOT / "site/assets/vr-map.js").read_text()
        v2 = (ROOT / "site/assets/vr-map-v2.js").read_text()
        self.assertEqual(self.KEYS.findall(v1), ['var KEY = "vr-map-found", HIDE = "vr-map-hide-found", FAV = "vr-map-saved", CHAP = "vr-map-chapter";'])
        self.assertEqual(self.KEYS.findall(v2), self.KEYS.findall(v1))
        fn = "var found = load(KEY, {}), hideFound = load(HIDE, false), fav = load(FAV, {})"
        self.assertEqual([ln for ln in v1.splitlines() if fn in ln], [ln for ln in v2.splitlines() if fn in ln], fn)
        # Dec 7 live audit: v2's load() also survives saved values of the wrong shape ("null", broken text) that stopped
        # the whole map, and save() reports a refused write (tests/test_map_v2_browser.py checks both in a browser).
        # What is written, and how a well-formed value is read, stay exactly v1's.
        for js in (v1, v2):
            self.assertIn("localStorage.setItem(k, JSON.stringify(v))", js)
            self.assertIn("localStorage.getItem(k)", js)
        self.assertIn("try { v = JSON.parse(raw); }", v2)
        self.assertIn("if (v && typeof v === \"object\") return v;", v2)
        built = self.b["on"] / "js"
        self.assertEqual((built / "vr-map.js").read_bytes(), (ROOT / "site/assets/vr-map.js").read_bytes())
        self.assertEqual(self.KEYS.findall((built / "vr-map-v2.js").read_text()), self.KEYS.findall(v1))

    def test_every_pin_id_and_number_is_the_same_with_the_flag_on_and_off(self):
        src = [p["id"] for p in pins_src()["pins"]]
        snap = set(json.loads((ROOT / "content/learn/pin-ids-snapshot.json").read_text())["ids"])
        for lang, rel in MAP_PAGES.items():
            on = [(p["n"], p["id"], tuple(p.get("old", []))) for p in vrpins((self.b["on"] / rel).read_text())["pins"]]
            off = [(p["n"], p["id"], tuple(p.get("old", []))) for p in vrpins((self.b["off"] / rel).read_text())["pins"]]
            self.assertEqual(on, off, lang)
            self.assertEqual([i for _n, i, _o in on], src)
            self.assertEqual(sorted(snap - {i for _n, i, o in on} - {x for _n, _i, o in on for x in o}), [])
            for _n, pid, _o in on:   # the #pin-id deep link target on the page stays
                self.assertIn(f'<li id="{pid}-item"><a href="#{pid}" data-pin=', (self.b["on"] / rel).read_text())

    def test_the_progress_dashboard_and_backup_code_are_untouched(self):
        for rel in ("progress/index.html", "es/progreso/index.html", "js/vr-progress.js"):
            self.assertEqual((self.b["on"] / rel).read_bytes(), (self.b["off"] / rel).read_bytes(), rel)


if __name__ == "__main__":
    unittest.main()
