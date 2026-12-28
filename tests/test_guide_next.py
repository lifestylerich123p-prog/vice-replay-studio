"""Dec 27: the "Found it? Next one" block on guides (studio/guidenext.py + site/assets/vr-next.js), without a browser."""
import contextlib
import gzip
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import guidenext as G, mapv2, sitelinks

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
JS = (ROOT / "site/assets/vr-next.js").read_text()
CSS = (ROOT / "site/assets/vr-next.css").read_text()
SPONSOR = '<div class="box"><a href="https://www.amazon.com/dp/X" rel="sponsored noopener">x</a></div>'


def doc(*parts):
    return "<!doctype html><html><body><main>" + "".join(parts) + "</main><footer>f</footer></body></html>"


TEXT, REL = "<h2 id=\"a\">Where</h2><p>One<br>two</p>", '<h2 id="related">Related</h2><p>r</p>'
FAQ, SRC = '<h2 id="faq">Quick answers</h2><div class="box">q</div>', '<div class="sources"><h2>Sources</h2></div>'


class Lists(unittest.TestCase):
    def setUp(self):
        self.known = {lang: G.spots(lang) for lang in ("en", "es")}

    def test_pages_and_spots_follow_the_rules(self):
        names = {}
        for lang in ("en", "es"):
            on = names[lang] = G.pages(lang)
            self.assertTrue(on)
            self.assertFalse(set(on) & set(G.EXCLUDED))
            for ids in on.values():
                self.assertEqual(len(ids), len(set(ids)))
                for i in ids:
                    self.assertNotIn(self.known[lang][i]["status"], G.NOT_ON_PAGE)
        # what was agreed on Dec 27; a new guide or map link may only add to it
        self.assertLessEqual({"gta-6-christmas-house", "gta-6-rare-car-locations", "gta-6-ghost-ship", "gta-6-make-money"}, set(names["en"]))
        self.assertLessEqual({"casa-de-navidad-gta-6", "carros-raros-gta-6", "barco-fantasma-gta-6"}, set(names["es"]))
        self.assertIn("gta-6-ps5-pro-worth-it", G.EXCLUDED)

    def test_place_names_are_not_spots_and_the_total_matches_the_tracker(self):
        src = json.loads(G.PINS.read_text())
        n = sum(p["cat"] != "places" for p in src["pins"])
        self.assertEqual([len(self.known["en"]), len(self.known["es"])], [n, n])

    def test_same_ids_chapters_and_old_ids_as_the_build(self):
        import ast
        tree = ast.parse((ROOT / "tools/site_guides.py").read_text())
        ns = {"_re": re, "pin_class": lambda p: ""}
        exec(ast.unparse(next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "pin_meta")), ns)
        self.assertEqual(G.spots("en", ns["pin_meta"]), self.known["en"])

    def test_a_map_link_added_or_removed_changes_the_list(self):
        # its own unverified spot: a real one gets verified one day (it did, Dec 27) and stopped a release
        known = {k: dict(v) for k, v in self.known["en"].items()}
        known["cool-dog-on-a-jet-ski"]["status"] = "UNVERIFIED"
        for i in ("ocelot-jugular", "christmas-house"):
            known[i]["status"] = "INDEPENDENTLY_CORROBORATED"
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "x.json"
            link = '<a href="/guides/gta-6-map-leonida-places/?layer=cars#%s">m</a>'
            for ids in (["ocelot-jugular"], ["ocelot-jugular", "christmas-house"], ["cool-dog-on-a-jet-ski", "ambrosia-raceway"], []):
                f.write_text(json.dumps({"slug": "x", "lang": "en", "sections": [["a", link % i] for i in ids + ids]}))
                want = [i for i in ids if i in ("ocelot-jugular", "christmas-house")]
                self.assertEqual(G.pages("en", known, folder=t), {"x": want} if want else {})

    def test_the_list_the_script_loads(self):
        for lang in ("en", "es"):
            on = G.pages(lang)
            raw = G.spots_json(lang, self.known[lang], on)
            self.assertLess(len(gzip.compress(raw.encode())), 6 * 1024)
            reg = mapv2.pin_records(mapv2.load_registry())
            for n, i, name, area, x, y, ch, old, ok, guide in json.loads(raw)["spots"]:
                self.assertEqual(bool(ok), reg[i]["status"] in G.SUGGEST, i)
                self.assertTrue(name and area and 0 < x < 1 and 0 < y < 1, i)
                self.assertNotRegex(name, r"\bcoches?\b")
                if guide:
                    self.assertIn(i, on[guide.strip("/").split("/")[-1]])
                    self.assertTrue(guide.startswith("/es/guias/" if lang == "es" else "/guides/"))


class Place(unittest.TestCase):
    def at(self, *parts):
        d = doc(*parts)
        i = G.place(d)
        return None if i is None else d[i:]

    def test_before_related_then_quick_answers_then_sources(self):
        self.assertTrue(self.at(TEXT, REL, FAQ, SRC).startswith(REL))
        self.assertTrue(self.at(TEXT, FAQ, SRC).startswith(FAQ))
        self.assertTrue(self.at(TEXT, SRC).startswith(SRC))
        self.assertIsNone(self.at(TEXT))

    def test_never_next_to_an_affiliate_link_or_inside_a_box(self):
        self.assertTrue(self.at(TEXT, SPONSOR, REL, TEXT, FAQ, SRC).startswith(FAQ))
        self.assertTrue(self.at(TEXT, '<h2 id="related">Related</h2>', SPONSOR, TEXT, FAQ).startswith(FAQ))
        self.assertIsNone(self.at(TEXT, SPONSOR, REL, SPONSOR, FAQ))
        self.assertIsNone(self.at(TEXT, SPONSOR, FAQ))
        self.assertTrue(self.at(TEXT, "<div>" + REL + "</div>", FAQ).startswith(FAQ))


class Install(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.site = Path(self.tmp.name)
        self.pages = {}
        for path in ("guides/gta-6-ghost-ship", "guides/gta-6-rare-car-locations", "guides/gta-6-where-is", "es/guias/carros-raros-gta-6"):
            f = self.site / path / "index.html"
            f.parent.mkdir(parents=True)
            f.write_text(doc("<!--vr-sig 0123abc-->", TEXT, REL, FAQ))
            self.pages[f] = f.read_text()

    def tearDown(self):
        self.tmp.cleanup()

    def files(self):
        return {str(f.relative_to(self.site)): f.read_bytes() for f in self.site.rglob("*") if f.is_file()}

    def test_on_twice_is_the_same_and_off_gives_the_pages_back(self):
        self.assertEqual(G.install(self.site, on=True), 3)
        once = self.files()
        self.assertEqual(G.install(self.site, on=True), 3)
        self.assertEqual(self.files(), once)
        guides = [r[9] for r in json.loads(once["js/spots-en.json"])["spots"] if r[9]]
        self.assertTrue(guides)   # only guides that exist and carry the block
        self.assertLessEqual(set(guides), {"/guides/gta-6-ghost-ship/", "/guides/gta-6-rare-car-locations/"})
        self.assertEqual(G.install(self.site, on=False), 0)
        self.assertEqual({f: f.read_text() for f in self.pages}, self.pages)
        self.assertEqual(sorted(self.files()), sorted(str(f.relative_to(self.site)) for f in self.pages))

    def test_a_page_without_a_clear_place_is_skipped_and_named(self):
        f = self.site / "guides/gta-6-ghost-ship/index.html"
        f.write_text(doc(TEXT, SPONSOR, FAQ))
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            self.assertEqual(G.install(self.site, on=True), 2)
        self.assertIn("gta-6-ghost-ship", said.getvalue())
        self.assertNotIn("NEXT", f.read_text())

    def test_build_runs_it_after_dates_and_before_the_security_policy(self):
        src = (ROOT / "tools/site_guides.py").read_text()
        self.assertLess(src.index("fix_lastmod(), "), src.index("_next.install("))
        self.assertLess(src.index("_next.install("), src.index("_csp.apply("))

    def test_the_date_rule_does_not_see_the_block(self):
        """The next build compares its page without the block with the published page that has it."""
        import ast
        tree = ast.parse((ROOT / "tools/site_guides.py").read_text())
        ns = {"_re": re, "nice_date": lambda d, lang: d}
        exec(ast.unparse(next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "carry_guide_date")), ns)
        page = doc('<!--vr-sig 0123abc-->{"dateModified": "2026-12-20"}<p class="meta">Updated x · y</p>', TEXT, FAQ)
        known = G.spots("en")
        i = G.place(page)
        published = page[:i] + G.block("en", ["christmas-house"], known) + page[i:]
        self.assertEqual(ns["carry_guide_date"](page, published, "2026-12-28"), (page, None))


class Words(unittest.TestCase):
    def test_both_languages_say_the_same_things(self):
        self.assertEqual(set(G.T["en"]), set(G.T["es"]))
        for k in G.T["en"]:
            self.assertEqual(re.findall(r"\{\w+\}", G.T["en"][k]), re.findall(r"\{\w+\}", G.T["es"][k]), k)
        self.assertLessEqual(set(G.JS_WORDS), set(G.T["en"]))
        self.assertEqual(set(re.findall(r"\bT\.(\w+)", JS)) | {"mark", "near", "nearby", "found"}, set(G.JS_WORDS))

    def test_no_distance_time_or_cut_claims(self):
        text = " ".join(v for t in G.T.values() for v in t.values())
        self.assertNotRegex(text.lower(), r"\b(km|miles?|millas?|metros|minut\w+|seconds?|easy|quick|fácil|rápido|coche|vosotros)\b")
        cut = json.loads((ROOT / "content/learn/cut-claims.json").read_text())["claims"]
        for c in cut:
            for ph in [c["phrase"]] if c.get("phrase") else c.get("phrases", []):
                self.assertNotIn(ph.lower(), text.lower())

    def test_block_markup(self):
        known = G.spots("en")
        known["christmas-house"]["name"] = 'A "quoted" & <b> name'
        for ids in (["christmas-house"], ["christmas-house", "ocelot-jugular"]):
            b = G.block("en", ids, known)
            self.assertNotIn("<b> name", b)
            self.assertNotRegex(b, r"\son\w+=|style=|javascript:|https?://")
            self.assertEqual(b.count('aria-pressed="false"'), len(ids))
            self.assertIn('href="/progress/"', b)
            data = re.search(r'class="vrn-data">(.*?)</script>', b).group(1)
            self.assertEqual(json.loads(data)["total"], len(known))


class Script(unittest.TestCase):
    def test_small_quiet_and_policy_safe(self):
        self.assertLess(len(gzip.compress(JS.encode())), 4 * 1024)
        self.assertNotRegex(JS, r"\beval\(|new Function|innerHTML|https?://|sendBeacon|XMLHttpRequest|document\.write")
        self.assertNotRegex(CSS, r"https?://|@import")
        names = re.findall(r"(\w+): 1", re.search(r"EVENTS = \{(.*?)\}", JS).group(1))
        self.assertEqual(sorted(names), ["mark", "next", "uncompleted"])
        self.assertLessEqual(set(names), set(sitelinks.EVENTS))
        self.assertIn('localStorage.getItem("vr-no-count")', JS)
        self.assertEqual(re.findall(r"localStorage\.setItem\((\w+)", JS), ["KEY"])   # the only thing it ever writes
        self.assertNotIn("removeItem", JS)
        self.assertNotIn("vr-map-saved", JS)

    def test_contrast(self):
        def lum(h):
            c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            c = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in c]
            return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]
        for a, b in (("#ffffff", "#d6006f"), ("#0d0717", "#ff1f8e"), ("#00e5d2", "#21123a"), ("#b7a9cf", "#170d26"), ("#0d0717", "#00e5d2")):
            hi, lo = sorted((lum(a), lum(b)), reverse=True)
            self.assertGreaterEqual((hi + .05) / (lo + .05), 4.5, (a, b))

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_choosing_the_next_spot(self):
        code = r"""
const {choose, has} = require(process.argv[1]), assert = require('assert');
const s = (n, id, x, y, o = {}) => [n, id, id, 'area', x, y, o.ch || 0, o.old || [], o.no ? 0 : 1, o.g || ''];
const L = {w: 100, h: 200, spots: [s(1, 'here', .5, .5), s(2, 'a', .5, .6), s(3, 'b', .65, .5), s(4, 'c', .7, .5, {g: '/guides/c/'}),
  s(5, 'd', .5, .51, {no: 1}), s(6, 'e', .9, .5, {ch: 3, g: '/guides/e/'}), s(7, 'f', .95, .5, {old: ['f-old']}), s(8, 'g', .99, .5)]};
const ids = (...a) => choose(L, ...a).spots.map(x => x[1]);
// y counts double here (the map is taller than wide): b (15) is nearer than a (20); c (20) ties with a and has a guide
assert.deepEqual(ids({}, ['here'], 0, 'here'), ['c', 'b', 'a', 'e', 'f']);
assert.equal(choose(L, {}, ['here'], 0, 'here').near, 'b');
assert.deepEqual(ids({}, ['here'], 0, 'here'), ids({}, ['here'], 0, 'here'));
assert.deepEqual(ids({c: 1, 'f-old': 1, stranger: 1}, ['here'], 0, 'here'), ['e', 'b', 'a', 'g']);
assert.deepEqual(ids({c: 1}, ['here'], 2, 'here'), ['b', 'a', 'f', 'g']);
assert.ok(!ids({}, ['here', 'c'], 0, 'here').includes('c'));
assert.deepEqual(choose(L, {a: 1, b: 1, c: 1, e: 1, f: 1, g: 1}, ['here'], 0, 'here'), {near: '', spots: []});
assert.ok(has({old: 1}, 'new', ['old']) && !has({other: 1}, 'new', ['old']));
"""
        r = subprocess.run(["node", "-e", code, str(ROOT / "site/assets/vr-next.js")], capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])


class Built(unittest.TestCase):
    """The built site, when it has the block."""
    def setUp(self):
        self.pages = {f: f.read_text() for d in G.FOLDER.values() for f in sorted((SITE / d).glob("*/index.html")) if "<!--NEXT-->" in f.read_text()}
        if not self.pages:
            self.skipTest("no built site with the block")

    def test_every_page_carries_one_block_in_a_quiet_place(self):
        for f, d in self.pages.items():
            self.assertNotIn(f.parent.name, G.EXCLUDED)
            self.assertEqual((d.count("<!--NEXT-->"), d.count("<!--/NEXT-->")), (1, 1), f)
            clean = G.remove(d)
            self.assertEqual(clean[:d.index("<!--NEXT-->")], d[:G.place(clean)], f)   # rebuilt at the same spot: before what the rule says

    def test_lists_point_at_built_pages(self):
        for lang in ("en", "es"):
            rows = json.loads((SITE / f"js/spots-{lang}.json").read_text())["spots"]
            for g in {r[9] for r in rows if r[9]}:
                self.assertIn("<!--NEXT-->", (SITE / g.strip("/") / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
