"""Dec 7 map release (VR_MAP_V2=1, docs/DEC7-RELEASE.md): fast checks that need no site build.

(c) Search: the browser matcher is site/assets/vr-fold.js; studio/mapv2.py mirrors it in Python. The SAME cases run
    through both: the Python mirror always, the shipped JS file in Node when `node` is installed (no browser needed).
Also: labels never say more than the registry status, category rules, the v2 search-script rewrites, the vr-map.js fork
guard, and the privacy rules the v1 map already had (only fixed event names, nothing stored beyond progress)."""
import ast
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

from studio import locintel, mapv2

ROOT = Path(__file__).resolve().parent.parent
V1 = (ROOT / "site/assets/vr-map.js").read_text()
V2 = (ROOT / "site/assets/vr-map-v2.js").read_text()
FOLD = ROOT / "site/assets/vr-fold.js"

# (hay as written on the site, query, should match)
MATCH_CASES = [
    ("Barnacle Beauties (peluquería)", "peluqueria", True),        # accent-insensitive
    ("Barnacle Beauties (peluquería)", "PELUQUERÍA", True),
    ("Barnacle Beauties (peluquería)", "peluqeria", True),         # one letter missing (9 letters)
    ("Barnacle Beauties (peluquería)", "peluqeuria", True),        # two neighbours swapped
    ("Barnacle Beauties (peluquería)", "peluqxeria", True),        # one letter extra
    ("Barnacle Beauties (peluquería)", "pelxqxeria", False),       # two edits
    ("Barnacle Beauties (peluquería)", "peluq", True),             # partial word
    ("Barnacle Beauties (peluquería)", "peluqer", True),           # typo while still typing (prefix)
    ("Cochera de Vice City", "cochera", True),
    ("Cochera de Vice City", "Cocherá", True),
    ("Cochera de Vice City", "cocera", True),                      # 6 letters, one missing
    ("The Inked Mermaid (tattoo shop)", "tatoo", True),            # 5 letters, one missing
    ("The Inked Mermaid (tattoo shop)", "tattoo shop", True),
    ("The Inked Mermaid (tattoo shop)", "shop tattoo", True),      # word order doesn't matter
    ("The Inked Mermaid (tattoo shop)", "tattoo garage", False),   # every word must match
    ("Giant crab", "crab", True),
    ("Giant crab", "crav", False),                                 # 4 letters: no typo allowed
    ("Giant crab", "craab", True),                                 # 5 letters: one extra letter allowed
    ("UFO abduction", "ufp", False),
    ("Mount Kalaga National Park", "gta 6 kalaga", True),          # filler words ignored
    ("Mount Kalaga National Park", "gta 6", True),                 # only filler = no filter
    ("Mount Kalaga National Park", "", True),
    ("Pantera morada (animal único)", "unico", True),
    ("Pantera morada (animal único)", "ÚNICO", True),
    ("Año nuevo", "ano", True),                                    # ñ folds to n
    ("Dirt Merchants & Wasteland Off-Road", "off road", True),     # punctuation is a space
    ("Dirt Merchants & Wasteland Off-Road", "off-road", True),
    ("Dirt Merchants & Wasteland Off-Road", "offroad", False),     # words are matched one by one: no joining
    ("Euroform Automotive", "eurofrom", True),                     # swap
    ("Euroform Automotive", "automotriz", False),
]
E1_CASES = [("abc", "abc", True), ("abc", "abd", True), ("abc", "ab", True), ("ab", "abc", True), ("abc", "bac", True),
            ("abcd", "abdc", True), ("abc", "cab", False), ("abc", "a", False), ("", "a", True), ("", "", True),
            ("garage", "garaje", True), ("garage", "garajes", False), ("tattoo", "tatoo", True), ("abcd", "badc", False)]
FOLD_CASES = [("Peluquería", "peluqueria"), ("COCHERÁ", "cochera"), ("  Año—Nuevo!  ", "ano nuevo"),
              ("One-Eyed Willie's", "one eyed willie s"), ("Ünico ñandú", "unico nandu"), ("$250K", "250k"), (None, "")]


def node():
    return shutil.which("node")


def run_js(code):
    return subprocess.run([node(), "-e", code], capture_output=True, text=True, timeout=60, check=True).stdout


def site_literal(name):
    """A string constant from tools/site_guides.py WITHOUT running it (importing it builds the whole site)."""
    for n in ast.parse((ROOT / "tools/site_guides.py").read_text()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == name:
            return ast.literal_eval(n.value)
    raise KeyError(name)


class SearchMatcherPython(unittest.TestCase):
    def test_the_site_copy_drops_only_our_notes(self):
        out = mapv2.without_notes(V2)
        self.assertNotRegex(out, r"(?m)^\s*//")
        keep = [x for x in V2.split("\n") if not x.strip().startswith("//")]
        self.assertEqual(out.split("\n"), keep)                       # every other line is the same, in the same order
        tpl = "var a = `\n// shown to a visitor\n`;\n"
        self.assertEqual(mapv2.without_notes(tpl), tpl)
        self.assertEqual(mapv2.without_notes('var u = "https://x";\n  // note\nb();\n'), 'var u = "https://x";\nb();\n')

    def test_fold(self):
        for s, want in FOLD_CASES:
            self.assertEqual(mapv2.fold(s), want, s)

    def test_one_edit(self):
        for a, b, want in E1_CASES:
            self.assertEqual(mapv2.e1(a, b), want, (a, b))
            self.assertEqual(mapv2.e1(b, a), want, (b, a))

    def test_match(self):
        for hay, q, want in MATCH_CASES:
            self.assertEqual(mapv2.match(mapv2.fold(hay), q), want, (hay, q))

    def test_typos_only_for_words_of_5_letters_or_more(self):
        self.assertEqual(mapv2.MIN_TYPO, 5)
        self.assertFalse(mapv2.match(mapv2.fold("shoe store"), "shoo"))    # 4 letters
        self.assertTrue(mapv2.match(mapv2.fold("shoe store"), "storr"))    # 5 letters


@unittest.skipUnless(node(), "node is not installed: the JS side of the matcher is checked in the browser test only")
class SearchMatcherJsParity(unittest.TestCase):
    """The file the browser runs gives the same answers as the Python mirror, case by case."""

    def run_cases(self):
        cases = json.dumps({"m": MATCH_CASES, "e": E1_CASES, "f": [[s, w] for s, w in FOLD_CASES]})
        out = run_js(f"const V=require({json.dumps(str(FOLD))});const c={cases};"
                     "console.log(JSON.stringify({m:c.m.map(x=>V.match(V.fold(x[0]),x[1])),"
                     "e:c.e.map(x=>[V.e1(x[0],x[1]),V.e1(x[1],x[0])]),f:c.f.map(x=>V.fold(x[0])),"
                     "min:V.MIN_TYPO,stop:Object.keys(V.STOP).sort()}))")
        return json.loads(out)

    def test_same_answers_as_python(self):
        r = self.run_cases()
        self.assertEqual(r["m"], [mapv2.match(mapv2.fold(h), q) for h, q, _w in MATCH_CASES])
        self.assertEqual(r["m"], [w for _h, _q, w in MATCH_CASES])
        self.assertEqual(r["e"], [[w, w] for _a, _b, w in E1_CASES])
        self.assertEqual(r["f"], [w for _s, w in FOLD_CASES])
        self.assertEqual(r["min"], mapv2.MIN_TYPO)
        self.assertEqual(r["stop"], sorted(mapv2.STOP))

    def test_rewritten_site_scripts_are_valid_javascript(self):
        for name, fn in (("SEARCH_JS", mapv2.search_js_v2), ("VS_JS", mapv2.vs_js_v2)):
            src = fn(site_literal(name))
            for body in re.findall(r"<script>(.*?)</script>", src, flags=re.S):
                subprocess.run([node(), "--check", "-"], input=body, text=True, check=True, capture_output=True)
        for f in ("vr-map-v2.js", "vr-fold.js"):
            subprocess.run([node(), "--check", str(ROOT / "site/assets" / f)], check=True, capture_output=True)


class SearchScriptRewrites(unittest.TestCase):
    def test_guide_list_filter_uses_the_shared_matcher(self):
        old = site_literal("SEARCH_JS")
        new = mapv2.search_js_v2(old)
        self.assertIn("toLowerCase().indexOf(t)", old)
        self.assertNotIn("toLowerCase().indexOf(t)", new)
        self.assertIn("VRF.match(", new)
        self.assertTrue(new.startswith("<script>") and FOLD.read_text() in new)

    def test_universal_search_typo_rule_is_5_letters_and_shared(self):
        old = site_literal("VS_JS")
        new = mapv2.vs_js_v2(old)
        self.assertEqual(old.count("t.length>3&&e1(w,t)"), 2)
        self.assertEqual(new.count("t.length>=VRF.MIN_TYPO&&e1(w,t)"), 2)
        self.assertIn("function e1(a,c){return VRF.e1(a,c)}", new)
        self.assertIn("if(!window.VRF){", new)          # one copy of the matcher per page

    def test_a_changed_production_script_fails_loudly(self):
        with self.assertRaises(SystemExit):
            mapv2.search_js_v2("<script>something else</script>")
        with self.assertRaises(SystemExit):
            mapv2.vs_js_v2("<script>function e2(){}</script>")


class Labels(unittest.TestCase):
    def test_every_status_has_plain_words_in_both_languages(self):
        self.assertEqual(set(mapv2.STATUS_LABELS), set(locintel.STATUSES))
        for st, lab in mapv2.STATUS_LABELS.items():
            self.assertTrue(lab["en"] and lab["es"], st)
            self.assertTrue(mapv2.STATUS_MEANING[st]["en"] and mapv2.STATUS_MEANING[st]["es"], st)
        want = {"OFFICIAL_CONFIRMED": "Official", "GAMEPLAY_CONFIRMED": "Tested by us",
                "INDEPENDENTLY_CORROBORATED": "2+ independent sources agree", "APPROXIMATE": "Approximate area",
                "CONFLICTING": "Sources disagree", "COMMUNITY_REPORTED": "Reported by guides, not yet re-checked"}
        for st, en in want.items():
            self.assertEqual(mapv2.STATUS_LABELS[st]["en"], en)

    def test_labels_never_overstate(self):
        self.assertEqual(mapv2.RELIABLE, locintel.RELIABLE)
        strong = re.compile(r"official|oficial|tested|probado|confirm|verif|✔", re.I)
        for st in locintel.STATUSES:
            html = mapv2.status_html(st, "en") + mapv2.status_html(st, "es")
            if st not in locintel.RELIABLE:
                plain = re.sub(r"<[^>]+>", "", html).lower()
                for negated in ("not yet re-checked", "sin volver a comprobar", "not verified", "sin verificar"):
                    plain = plain.replace(negated, "")
                self.assertNotRegex(plain, strong, st)
            self.assertIn(f'data-status="{st}"', html)
        self.assertIn("Tested by us", mapv2.status_html("GAMEPLAY_CONFIRMED", "en"))
        self.assertEqual([s for s in locintel.STATUSES if "Tested" in mapv2.STATUS_LABELS[s]["en"]], ["GAMEPLAY_CONFIRMED"])
        self.assertEqual(mapv2.status_html("SOMETHING_ELSE", "en"), "")

    def test_approximate_marker_and_precision_notes(self):
        f = mapv2.pin_fields
        self.assertEqual(f({"status": "APPROXIMATE", "coord": {"precision": "district"}}, "en"), {"st": "APPROXIMATE", "pr": "district", "ap": 1})
        self.assertEqual(f({"status": "INDEPENDENTLY_CORROBORATED", "coord": {"precision": "region"}}, "en"),
                         {"st": "INDEPENDENTLY_CORROBORATED", "pr": "region", "ap": 1})
        self.assertEqual(f({"status": "OFFICIAL_CONFIRMED", "coord": {"precision": "official map label"}}, "es"), {"st": "OFFICIAL_CONFIRMED"})
        self.assertEqual(f({"status": "COMMUNITY_REPORTED", "coord": {"precision": "district"}}, "en"), {"st": "COMMUNITY_REPORTED", "pr": "district"})
        self.assertEqual(f({"status": "CONFLICTING", "coord": {}}, "en"), {"st": "CONFLICTING", "pr": "unknown", "ap": 1})
        self.assertEqual(f(None, "en"), {})

    def test_the_map_script_shows_registry_labels_and_never_the_old_guide_count_label(self):
        self.assertIn('(p.st && ST[p.st] ? "<br>" + ST[p.st] : "")', V2)
        self.assertNotIn("T.vs[p.vs]", V2)
        self.assertNotIn("Verified in our gameplay", V2)
        self.assertIn('className: "vrpin" + (p.ap ? " vrapprox" : "")', V2)


def fake_registry(statuses):
    return {"locations": [{"id": f"p{i}", "kind": "pin", "category": "mods", "status": s, "coord": {"precision": "district"}}
                          for i, s in enumerate(statuses)] + [{"id": "c1", "kind": "candidate", "category": "mods",
                                                               "status": "INDEPENDENTLY_CORROBORATED"}]}


class Categories(unittest.TestCase):
    CATS = [{"id": "mods", "en": "Mod shops", "es": "Talleres de tuneo"}]

    def pins(self, n):
        return [{"id": f"p{i}", "cat": "mods", "at": "Capri", "src": ["A", "B"], "en": {"t": f"Shop {i}", "d": "Mod shop."},
                 "es": {"t": f"Taller {i}", "d": "Taller."}, **({"videos": ["ep"]} if i == 0 else {})} for i in range(n)]

    def test_5_reliable_published_pins_make_a_page_candidates_dont_count(self):
        four = ["INDEPENDENTLY_CORROBORATED"] * 4 + ["COMMUNITY_REPORTED"]
        s = mapv2.category_summary(self.pins(5), self.CATS, fake_registry(four))
        self.assertEqual((s[0]["reliable"], s[0]["total"]), (4, 5))
        self.assertEqual(mapv2.qualifying(s), [])
        five = ["OFFICIAL_CONFIRMED", "GAMEPLAY_CONFIRMED"] + ["INDEPENDENTLY_CORROBORATED"] * 3 + ["APPROXIMATE"]
        s = mapv2.category_summary(self.pins(6), self.CATS, fake_registry(five))
        self.assertEqual([x["cat"] for x in mapv2.qualifying(s)], ["mods"])
        self.assertEqual((s[0]["reliable"], s[0]["total"], s[0]["approx"]), (5, 6, 1))

    def test_page_body(self):
        st = ["INDEPENDENTLY_CORROBORATED"] * 5 + ["APPROXIMATE"]
        s = mapv2.category_summary(self.pins(6), self.CATS, fake_registry(st))[0]
        vids = {"p0": {"en": {"id": "abcdefghijk", "long": False}}, "p1": {"en": {"id": "zzzzzzzzzzz", "long": False}}}
        body = mapv2.category_body(s, "en", vids, lambda v: True, "2026-12-01")
        self.assertIn('data-reliable="5" data-total="6"', body)
        self.assertIn("5 of 6 mod shops cross-checked</b>. Labels: 2+ independent sources agree (5) · Approximate area (1).", body)
        self.assertNotIn("Official", re.sub(r"<[^>]+>", "", body.split('class="vrcat-labels"')[0]))  # no label it doesn't carry
        self.assertIn('href="/guides/gta-6-map-leonida-places/?layer=mods"', body)
        self.assertIn('href="/guides/gta-6-map-leonida-places/#p0"', body)
        self.assertIn("youtube.com/shorts/abcdefghijk", body)
        self.assertNotIn("zzzzzzzzzzz", body)                       # p1 lists no episode "videos": not ours to link
        self.assertNotIn("abcdefghijk", mapv2.category_body(s, "en", vids, lambda v: False, "2026-12-01"))  # not public
        self.assertNotRegex(body, r"amazon|amzn|sponsored|tag=|<img|<picture")   # licensing hold: no affiliate, no images
        es = mapv2.category_body(s, "es", vids, lambda v: True, "2026-12-01")
        self.assertIn("5 de 6 talleres contrastados", es)
        self.assertIn('href="/es/guias/mapa-gta-6/?layer=mods"', es)
        self.assertIn("Zona aproximada", es)

    def test_every_category_has_slugs_and_text_in_both_languages(self):
        cats = {c["id"] for c in json.loads((ROOT / "site/map-pins.json").read_text())["cats"]}
        self.assertEqual(set(mapv2.CATEGORY_SLUGS), cats)
        for c in cats:
            for lang in ("en", "es"):
                t = mapv2.CATEGORY_TEXT[c][lang]
                self.assertTrue(all(t.get(k) for k in ("title", "h1", "desc", "intro", "noun")), (c, lang))
                self.assertLessEqual(len(t["title"]), 62, (c, lang))
                self.assertIn("GTA 6", t["title"] + t["h1"])
            self.assertTrue(mapv2.category_path(c, "en").startswith("map/") and mapv2.category_path(c, "es").startswith("es/mapa/"))

    def test_real_registry_today(self):
        """The real data: which categories qualify today (informative; the build tests check the pages)."""
        src = json.loads((ROOT / "site/map-pins.json").read_text())
        q = mapv2.qualifying(mapv2.category_summary(src["pins"], src["cats"], mapv2.load_registry()))
        for s in q:
            self.assertGreaterEqual(s["reliable"], mapv2.MIN_CATEGORY_RELIABLE)


class FlagAndFork(unittest.TestCase):
    def test_flag_is_off_unless_set(self):
        # Dec 7 (lesson L-release-state-test): this test asserted the PRE-release state (switch off) and failed the
        # release run the moment studio.mapv2_release switched the map on, rolling the release back. The flag logic is
        # now tested against both switch positions; the real switch only has to agree with enabled({}).
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            for on in (False, True):
                cfg_path = Path(tmp) / f"map-v2-{on}.json"
                cfg_path.write_text(json.dumps({"enabled": on}))
                self.assertIs(mapv2.enabled({}, config=cfg_path), on)
                self.assertFalse(mapv2.enabled({"VR_MAP_V2": "0"}, config=cfg_path))
                self.assertTrue(mapv2.enabled({"VR_MAP_V2": "1"}, config=cfg_path))
            self.assertFalse(mapv2.enabled({}, config=Path(tmp) / "missing.json"))
        for v in ("", "0", "false", "no", "off", "2"):
            self.assertFalse(mapv2.enabled({"VR_MAP_V2": v}), v)
        for v in ("1", "true", "YES", " on "):
            self.assertTrue(mapv2.enabled({"VR_MAP_V2": v}), v)
        src = (ROOT / "tools/site_guides.py").read_text()
        self.assertIn('v = os.environ.get("VR_MAP_V2")', src, "the switch in tools/site_guides.py changed shape")
        self.assertIn('"config", "map-v2.json"', src)
        self.assertEqual(src.count("from studio import mapv2"), 1)
        self.assertRegex(src, r"if MAP_V2:\n    from studio import mapv2 as _mapv2")   # not even imported with the flag off
        import datetime as dt
        cfg = json.loads((ROOT / "config/map-v2.json").read_text())
        self.assertEqual(mapv2.enabled({}), bool(cfg.get("enabled")), "unset VR_MAP_V2 = the config switch")
        if dt.date.today() < dt.date(2026, 12, 7):   # website feature freeze: the switch stays OFF until the release
            self.assertFalse(cfg.get("enabled"), "config/map-v2.json may be switched on only from Dec 7 (studio.mapv2_release)")
            self.assertFalse(mapv2.enabled({}), "no VR_MAP_V2 in the environment = the config switch (off before Dec 7)")

    def test_vr_map_js_is_unchanged_since_the_fork(self):
        """vr-map-v2.js is a fork: if vr-map.js changed before the release, port the change into vr-map-v2.js and
        update studio/mapv2.py FORKED_FROM_SHA256."""
        self.assertEqual(mapv2.sha256(mapv2.MAP_JS_V1), mapv2.FORKED_FROM_SHA256)

    def test_v2_keeps_the_v1_rules_players_rely_on(self):
        for rule in ("NOTRACK = {places: 1}", "var start = (day * 101) % tracked.length;",
                     "Straight-line order between pins, not in-game roads.", "!(myChap && p.ch && p.ch > myChap)",
                     "(p.old || []).forEach(function (o) { bySlug[o] = p.n; });",
                     'var h = decodeURIComponent((location.hash || "").slice(1));'):
            self.assertIn(rule, V1)
            self.assertIn(rule, V2)

    def test_privacy_same_fixed_events_nothing_new_stored_or_sent(self):
        from studio import sitelinks
        names = re.findall(r"vrEvent\(([^)]*)\)", V2)
        self.assertTrue(names)
        for n in names:
            if n != "name":
                self.assertRegex(n, r'^"[a-z]+"$')
                self.assertIn(n.strip('"'), sitelinks.EVENTS)
        self.assertEqual(sorted(set(re.findall(r'vrEvent\("([a-z]+)"\)', V2))), sorted(set(re.findall(r'vrEvent\("([a-z]+)"\)', V1))))
        self.assertEqual(re.findall(r"localStorage\.\w+\([^)]*\)", V2), re.findall(r"localStorage\.\w+\([^)]*\)", V1))
        for js in (V2, FOLD.read_text()):
            self.assertNotRegex(js, r"fetch\(|XMLHttpRequest|sendBeacon|document\.cookie|opendata")
        self.assertIn('localStorage.getItem("vr-no-count")', V2)


if __name__ == "__main__":
    unittest.main()


def test_search_words_keeps_names_and_phrases_and_drops_filler():
    """The Spanish map's hidden English search text (Dec 31): what people type is still found, the filler is gone."""
    from studio import mappins
    got = mappins.search_words("The middle of Buckskin Swamp: search the mudbanks around the sunken shack. Pays $13,750; you're Bret's #1.")
    assert "Buckskin Swamp" in got and "sunken shack" in got and "$13,750" in got and "Bret's" in got
    assert not {"the", "of", ":"} & set(got.lower().split())


def test_spanish_pins_are_found_by_their_english_name_and_listed_words():
    import json
    import re
    from pathlib import Path

    import pytest

    page = Path("/home/user/vicereplay-site/es/guias/mapa-gta-6/index.html")
    if not page.exists():
        pytest.skip("no website checkout here")
    root = Path(__file__).resolve().parent.parent
    built = {p["id"]: p for p in json.loads(re.search(r'id="vrpins"[^>]*>(.*?)</script>', page.read_text(), re.S)[1])["pins"]}
    for pin in json.loads((root / "site" / "map-pins.json").read_text())["pins"]:
        got = built.get(pin.get("id"))
        if got:
            for want in [pin["en"]["t"], *pin.get("aliases", [])]:
                assert want.lower() in " ".join([got["t"], got["d"], got["k"]]).lower(), (pin["id"], want)
