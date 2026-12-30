"""Dec 28: the look (studio/skin/, docs/SKIN.md). The guard every part has to pass: skipped pages stay byte for byte, a second
build changes nothing, no words, links, titles or dates move, a hand edit of a dressed page is never lost silently, and the
styles stand in the page. Then the same guard on the built site next to this checkout, against its page data."""
import html
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import csp, skin
from studio.skin import cards

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
BUILD = (ROOT / "tools/site_guides.py").read_text()
SKIPPED = "guides/gta-6-ps5-pro-worth-it/index.html"
CARD = ('<a class="card pic" href="/{b}/{s}/"><img src="/og/t/{s}.webp" width="480" height="252" alt="{t}" loading="lazy">'
        '<span><b>{t}</b><small>About {t}</small></span></a>')


def words(doc):
    m = re.search(r"(?s)<main>(.*)</main>", doc)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", m.group(1))).split())


def page(body, lang="en", head=""):
    return f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>t</title>{head}</head>\n<body><main>{body}</main></body></html>'


def small_site(d):
    cards = "".join(CARD.format(b="guides", s=s, t=t) for s, t in (("gta-6-masks", "GTA 6 Masks"), ("gta-6-gyms", "GTA 6 Gyms")))
    docs = {"index.html": page(f'<h1>Home</h1><div class="cards">{cards}</div>'), "gear/index.html": page("<h1>Gear</h1>"),
            "guides/index.html": page(f'<h1>Guides</h1><h2 class="cat">\U0001f3ae Tips</h2><div class="cards">{cards}</div>'),
            "guides/gta-6-masks/index.html": page("<!--vr-sig abc--><h1>Masks</h1>"), SKIPPED: page(f'<div class="cards">{cards}</div>'),
            "v/ig/index.html": page("x"), "e/mark/index.html": page("x"), "offline/index.html": page("x"),
            "map/index.html": page("x", head='<meta http-equiv="refresh" content="0;url=/">')}
    for rel, doc in docs.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(doc)
    return docs


class Guard(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.site = Path(t.name) / "site"
        self.docs = small_site(self.site)
        self.cfg, self.saved = Path(t.name) / "skin.json", Path(t.name) / "handmade"
        self.switch()

    def switch(self, on=True, **parts):
        cfg = json.loads(skin.CONFIG.read_text())
        cfg["enabled"] = on
        cfg["skip"] = [SKIPPED]
        cfg["parts"] = {p: p == "cards" for p in skin.PARTS} | parts
        self.cfg.write_text(json.dumps(cfg))

    def files(self):
        return {f.relative_to(self.site).as_posix(): f.read_bytes() for f in self.site.rglob("*") if f.is_file()}

    def build(self):
        """What tools/site_guides.py does: hand-made pages back, the other pages written again, then the look and the policy."""
        skin.begin(self.site, self.saved)
        for rel, doc in self.docs.items():
            if rel not in skin.HANDMADE:
                (self.site / rel).write_text(doc)
        n = skin.install(self.site, words, self.cfg, self.saved)
        csp.apply(self.site)
        return n

    def test_only_the_right_pages_get_it_and_the_skipped_ones_stay_as_they_are(self):
        self.assertEqual(skin.install(self.site, words, self.cfg, self.saved), 4)
        for rel in (SKIPPED, "v/ig/index.html", "e/mark/index.html", "offline/index.html", "map/index.html"):
            self.assertEqual((self.site / rel).read_text(), self.docs[rel], rel)
        doc = (self.site / "guides/index.html").read_text()
        self.assertEqual(doc.count('<style id="vr-skin">'), 1)
        self.assertNotRegex(doc, r'<link rel="stylesheet" href="/(?:skin|fonts)/')   # no page waits for a file of the look
        self.assertIn('<body class="sk sk-list">', doc)

    def test_a_second_build_changes_nothing(self):
        self.build()
        first = self.files()
        self.build()
        self.assertEqual(self.files(), first)

    def test_switched_off_the_site_is_as_before(self):
        plain = self.files()
        skin.install(self.site, words, self.cfg, self.saved)
        self.switch(on=False)
        skin.begin(self.site, self.saved)
        for rel, doc in self.docs.items():
            if rel not in skin.HANDMADE:
                (self.site / rel).write_text(doc)
        self.assertEqual(skin.install(self.site, words, self.cfg, self.saved), 0)
        self.assertEqual(self.files(), plain)

    def test_a_hand_edit_of_a_dressed_page_stops_the_build(self):
        self.build()
        f = self.site / "index.html"
        f.write_text(f.read_text().replace("Home", "My edit"))
        with self.assertRaisesRegex(SystemExit, "index.html was edited"):
            skin.begin(self.site, self.saved)
        self.assertIn("My edit", f.read_text())

    def test_the_date_check_compares_the_words_without_the_look(self):
        self.build()
        published = (self.site / "index.html").read_text()
        self.assertNotEqual(words(published), words(self.docs["index.html"]))   # the look added a fact line
        self.assertTrue(skin.same_words(published, self.docs["index.html"], words))
        self.assertFalse(skin.same_words(published, self.docs["index.html"].replace("Home", "New words"), words))
        self.assertTrue(skin.same_words(self.docs["index.html"], self.docs["index.html"], words))   # published before the look
        self.assertNotIn("vr-words", (self.site / "guides/gta-6-masks/index.html").read_text())   # guides have their own fingerprint

    def test_the_pages_without_the_look_never_reach_the_site(self):
        self.build()
        self.assertEqual({(self.saved / rel).read_text() for rel in skin.HANDMADE}, {self.docs[rel] for rel in skin.HANDMADE})
        self.assertFalse([f for f in self.files() if f.startswith("skin/") and not re.fullmatch(r"skin/(?:files\.json|[a-z]+-[0-9a-f]{8}\.js)", f)])
        shutil.rmtree(self.saved)   # a studio without them must stop, not publish a page dressed twice
        with self.assertRaisesRegex(SystemExit, "site/handmade/index.html is missing"):
            skin.begin(self.site, self.saved)

    def git(self, *args, at=None):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null", "-C", str(at or self.site), *args], capture_output=True, text=True, check=True).stdout

    def scripts(self):
        return sorted(f.name for f in (self.site / "skin").glob("*.js"))

    def release(self, text, commit=True):
        """A build with another script, and its release. Returns the script's name."""
        read, used = skin._read, []
        with mock.patch.object(skin, "_read", lambda f: f"/*{text}*/" if Path(f).name == "demo.js" else read(f)), \
                mock.patch.object(cards, "install", lambda site, ctx: used.append(ctx.script("demo")), create=True):
            self.build()
        if commit:
            self.git("add", "-A")
            self.git("commit", "-qm", text[:20], "--allow-empty")
        return used[0].removeprefix(skin.LOOK)

    def test_the_last_published_scripts_stay(self):
        """A page opened before a release still asks for its script. Three versions stay, and a clone builds the same."""
        self.git("init", "-q")
        a, b, c, d = (self.release(x) for x in "abcd")
        self.assertEqual(self.scripts(), sorted([b, c, d]))
        self.assertEqual(self.release("d"), d)   # the same look once more: nothing moves
        self.assertEqual(self.scripts(), sorted([b, c, d]))
        for draft in "wxyz":   # versions that were never published push nothing out
            last = self.release(draft, commit=False)
        self.assertEqual(self.scripts(), sorted([last, d, c]))
        clone = self.site.parent / "clone"
        self.git("clone", "-q", str(self.site), str(clone))
        self.release("e", commit=False)
        here, self.site = self.files(), clone
        self.release("e", commit=False)
        there = self.files()
        self.assertEqual({k: v for k, v in there.items() if not k.startswith(".git/")}, {k: v for k, v in here.items() if not k.startswith(".git/")})

    def test_the_kept_scripts_have_a_limit(self):
        self.git("init", "-q")
        with mock.patch.object(skin, "KEEP_KB", 100):
            names = [self.release(x * 45_000) for x in "abc"]
        self.assertEqual(self.scripts(), sorted(names[1:]))

    def test_old_styles_and_pictures_leave_the_site(self):
        (self.site / "skin").mkdir()
        (self.site / "skin/skin-00000000.css").write_text("old")
        skin.install(self.site, words, self.cfg, self.saved)
        self.assertEqual(list((self.site / "skin").glob("*.css")), [])   # styles stand in the pages
        self.assertTrue((self.site / "img/g/masks-sq.avif").exists())


class Setup(unittest.TestCase):
    def test_every_part_has_a_module_a_switch_and_only_known_ones(self):
        cfg = json.loads(skin.CONFIG.read_text())
        self.assertEqual(set(cfg["parts"]), set(skin.PARTS))
        for p in skin.PARTS:
            self.assertTrue((ROOT / f"studio/skin/{p}.py").exists(), p)
        self.assertEqual(cfg["skip"], [])   # Dec 30: the title test on the PS5 Pro guide is read; a page goes back in only for a running test

    def test_the_place_in_the_build(self):
        at = [BUILD.index(x) for x in ("_skin.begin(SITE)", "def refresh_home", 'fix_lastmod(), "updated"', "_look.install(SITE)", "_skin.install(SITE, page_words)", "_csp.apply(SITE)")]
        self.assertEqual(at, sorted(at))
        self.assertIn("_skin.same_words(before, now, page_words)", BUILD)

    def test_styles_load_nothing_from_outside_and_stay_small(self):
        text = skin.stylesheet(skin.PARTS)
        self.assertNotRegex(text, r"@import|https?://|expression\(")
        self.assertLess(len(text.encode()) / 1024, 56, "the styles of every part together (no page carries them all: tests/test_speed_budget.py)")
        self.assertEqual(text.count("{"), text.count("}"))

    def test_a_page_carries_only_the_parts_it_uses(self):
        guide = skin.stylesheet(skin.PARTS, '<body class="sk-wide sk sk-guide"><div class="gh"></div><table></table>')
        for part, has in {"base": True, "menu": True, "cards": True, "tables": True, "guidetop": True, "home": False, "progress": False, "rest": False}.items():
            self.assertEqual(skin._part(part) in guide, has, part)
        self.assertLess(len(guide.encode()) / 1024, 26)

    def test_the_font_faces_of_the_look(self):
        """Body text never changes its font while someone reads (optional); headings take Anton when it comes. A page of
        HEADING_FIT gets a narrower stand-in with the same line height."""
        swap = {m[1]: m[2] for m in re.finditer(r"font-family:'(\w+)';[^}]*font-display:(\w+)", skin.font_faces())}
        self.assertEqual(swap, {"Anton": "swap", "Montserrat": "optional"})
        face = lambda css: {k: float(v) for k, v in re.findall(r"([\w-]+):([\d.]+)%", css.split("'Anton Fallback'")[1].split("}")[0])}
        plain, fit = face(skin.font_faces()), face(skin.font_faces(80))
        self.assertEqual(fit["size-adjust"], 80)
        for k in ("ascent-override", "descent-override"):
            self.assertAlmostEqual(fit[k] * 80, plain[k] * plain["size-adjust"], delta=1)


@unittest.skipUnless((SITE / "skin").is_dir(), "no built site with the look")
class BuiltSite(unittest.TestCase):
    def test_skipped_pages_have_no_trace_of_it(self):
        for rel in json.loads(skin.CONFIG.read_text())["skip"]:
            doc = (SITE / rel).read_text()
            self.assertNotIn("<!--SKIN-->", doc)
            self.assertNotIn("/img/g/", doc)

    def test_the_headings_with_a_stand_in_of_their_own(self):
        for rel in skin.HEADING_FIT:
            self.assertIn("size-adjust:%.2f%%" % skin.HEADING_FIT[rel], (SITE / rel).read_text(encoding="utf-8"))

    def test_the_hand_made_pages_can_be_put_back(self):
        self.assertFalse((SITE / "skin/originals.json").exists())   # copies without the look are the studio's, not the public's
        for rel in skin.HANDMADE:
            doc = (SITE / rel).read_text()
            self.assertEqual(skin.FINISHED.findall(doc), [skin._finished(doc)], rel)
            self.assertNotIn("<!--SKIN-->", (skin.ORIGINALS / rel).read_text(), rel)

    def test_every_page_finds_its_scripts(self):
        names = {n for f in SITE.rglob("*.html") for n in re.findall(r'"/skin/([^"]+)"', f.read_text())}
        listed = {n for x in json.loads((SITE / "skin/files.json").read_text()).values() for n in x}
        self.assertTrue(names)   # styles stand in the pages; the progress page has a script
        self.assertFalse(names - listed)
        self.assertEqual({f.name for f in (SITE / "skin").iterdir()}, listed | {"files.json"})

    def test_no_title_heading_description_or_link_is_lost(self):
        """Each hand-made page against its own version without the look; the other pages: tests/test_skin_cards.py."""
        for rel in skin.HANDMADE:
            now, was = (SITE / rel).read_text(), skin.before(SITE, rel)
            if not was:
                self.skipTest("the site was built somewhere else")
            for what in (r"<title>.*?</title>", r'<meta name="description" content="[^"]*"', r'<link rel="canonical"[^>]*>', r'rel="alternate" hreflang[^>]*>'):
                self.assertEqual(re.findall(what, now), re.findall(what, was), rel)
            links = lambda d: {re.sub(r"\?.*", "", a).replace("@ViceReplayTV-q8s", "@vicereplaytv-q8s") for a in re.findall(r'<a [^>]*href="([^"]+)"', d)}
            self.assertFalse(links(was) - links(now), rel)
            body = lambda d: re.sub(r"(?s)<script.*?</script>|<style.*?</style>", "", d).split("<body", 1)[1].split(">", 1)[1]   # menus may stand in the header
            plain = lambda d: set(re.sub(r"[^\w ]", " ", html.unescape(re.sub(r"<[^>]+>", " ", body(d)))).lower().split())
            self.assertFalse(plain(was) - plain(now), rel)


def browser_check(mode, timeout=240, site=SITE):
    """{name: True | what went wrong} of tools/skin_check.js; skips without node, Playwright or a built site."""
    if not shutil.which("node") or not (site / "skin").is_dir():
        raise unittest.SkipTest("needs node and a built site with the look")
    env = dict(os.environ)
    if not env.get("NODE_PATH") and shutil.which("npm"):
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    if subprocess.run(["node", "-e", "require('playwright')"], env=env, capture_output=True).returncode:
        raise unittest.SkipTest("needs Playwright")
    r = subprocess.run(["node", str(ROOT / "tools/skin_check.js"), str(site), mode], env=env, capture_output=True, text=True, timeout=timeout)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise AssertionError(f"skin_check.js {mode} ended without an answer:\n{r.stdout[-800:]}\n{r.stderr[-800:]}")


class InTheBrowser(unittest.TestCase):
    def test_every_kind_of_page(self):
        bad = {k: v for k, v in browser_check("base").items() if v is not True}
        self.assertFalse(bad, json.dumps(bad, indent=1))


if __name__ == "__main__":
    unittest.main()
