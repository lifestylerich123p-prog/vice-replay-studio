"""The night clock (Dec 27, 2026): its hours, words, files and hooks. The clock rules run in node (skipped without it);
the built pages are checked when a built site is there (VICEREPLAY_SITE). Browser checks: test_night_clock_browser.py."""
import gzip
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio import nightclock as night, sitelinks

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "site" / "assets"
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
NODE = shutil.which("node")
JS = ("vr-night-core.js", "vr-night.js", "vr-night-scene.js", "vr-night-bar.js")
G, M, L = "good", "maybe", "later"
#          portal rita elevator ufo-beach red-garage ghost-lady ghost-ship ufo-country
WANT = {1140: (G, L, L, L, L, L, L, L), 1260: (G, G, L, M, M, M, L, L), 1436: (G, G, G, G, M, M, M, M), 0: (G, G, G, G, G, M, M, M),
        30: (G, G, G, M, G, M, M, M), 60: (G, G, G, M, M, G, M, M), 66: (G, G, G, M, M, G, G, M), 90: (G, G, G, M, M, G, G, M),
        98: (G, G, G, M, M, G, M, M), 120: (G, G, L, M, M, G, M, G), 240: (G, G, L, M, M, M, L, G), 300: (G, G, L, L, L, L, L, G),
        360: (L,) * 8, 720: (L,) * 8}


def node(code):
    out = subprocess.run([NODE, "-e", (A / "vr-night-core.js").read_text() + "\nconst D=" + json.dumps(night.load()) + ";const N=globalThis.VRNight;console.log(JSON.stringify((()=>{" + code + "})()))"],
                         check=True, capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout)


@unittest.skipUnless(NODE, "node is not installed")
class ClockRules(unittest.TestCase):
    def test_every_secret_at_each_checked_hour(self):
        got = node("return Object.fromEntries(%s.map(m=>[m,D.secrets.map(s=>N.state(s,m,360).k)]))" % json.dumps(list(WANT)))
        for m, want in WANT.items():
            self.assertEqual(tuple(got[str(m)]), want, f"minute {m}")

    def test_whole_day_has_no_nonsense(self):
        bad = node("""const bad=[];for(let m=0;m<1440;m++)for(const s of D.secrets){const x=N.state(s,m,360);
            if(!["good","maybe","later"].includes(x.k))bad.push([s.id,m,x.k]);for(const k of ["left","wait","best","toMoment"])if(x[k]!=null&&(x[k]<0||x[k]>1440||Number.isNaN(x[k])))bad.push([s.id,m,k,x[k]]);
            if(s.wide[1]===null&&x.left!==null)bad.push([s.id,m,"a closing hour nobody gave"]);if(x.k==="later"&&!(x.wait>0))bad.push([s.id,m,"wait"])}return bad""")
        self.assertEqual(bad, [])

    def test_time_runs_pauses_and_expires(self):
        r = node("""const c={v:1,g:1439,r:1e6,p:0},p={...c,p:1};return [N.now(c,1e6+12000),N.now(p,1e6+12000),N.now(c,1e6-5000),N.stale(c,1e6+3*36e5+1),N.stale(c,1e6-61000),N.stale(c,1e6+60000),
            [null,5,"x",[],{},{v:2,g:1,r:1},{v:1,g:1440,r:1},{v:1,g:-1,r:1},{v:1,g:"a",r:1}].map(N.clean),N.fmt(0),N.fmt(1439.9),N.fmt(750)]""")
        self.assertEqual(r, [1, 1439, 1439, True, True, False, [None] * 9, "12:00 AM", "11:59 PM", "12:30 PM"])

    def test_a_moment_that_just_passed_is_now(self):
        self.assertEqual(node("const s=D.secrets.find(x=>x.id==='ufo-beach');return [1436,0,5,9].map(m=>N.state(s,m,360).toMoment)"), [4, 0, 0, 0])

    def test_steps_and_words(self):
        r = node("""const S=D.steps["gta-6-ghost-ship"],U=D.steps["gta-6-ufo-vice-beach"],w={many:"{n} min",one:"one",less:"less"};
            return [N.step(S,70,240),N.step(S,239,240).cur,N.step(S,240,240),N.step(S,20,240),N.step(U,1439,300),N.step(U,60,300),[0,9,10,14,15,120].map(g=>N.words(w,g))]""")
        self.assertEqual(r[0], {"cur": 3, "next": 4, "wait": 20})
        self.assertEqual(r[1], 6)
        self.assertEqual(r[2]["cur"], -1)              # the night is over: no step is called late
        self.assertEqual(r[3], {"cur": -1, "next": 0, "wait": 10})
        self.assertEqual(r[4], {"cur": 0, "next": 1, "wait": 1})
        self.assertEqual(r[5], {"cur": 5, "next": -1, "wait": None})
        self.assertEqual(r[6], ["less", "less", "one", "one", "2 min", "12 min"])


class DataAndFiles(unittest.TestCase):
    def test_the_data_has_no_problems(self):          # sources, pins, languages, step times against the checklists, cut claims, lengths
        self.assertEqual(night.problems(night.load()), [])

    def test_problems_are_noticed(self):
        d = night.load()
        d["secrets"][0]["es"]["guide"] = "/guides/gta-6-easter-eggs/"
        d["secrets"][1]["sources"] = []
        d["steps"]["gta-6-ghost-ship"][0] = 31
        got = " ".join(night.problems(d))
        for part in ("other language", "rita: no source", "step 1 says 30"):
            self.assertIn(part, got)

    def test_missing_closing_hours_stay_missing(self):
        self.assertEqual([s["id"] for s in night.load()["secrets"] if s["wide"][1] is None], ["rita", "ufo-country"])

    def test_both_languages_say_the_same_things(self):
        def shape(x):
            return {k: shape(v) for k, v in x.items()} if isinstance(x, dict) else len(x) if isinstance(x, (list, tuple)) else 0
        en, es = shape(night.W["en"]), shape(night.W["es"])
        es["t"].pop("look1")                          # "la 1:30", "las 2:30": Spanish only
        self.assertEqual(en, es)
        self.assertNotRegex(json.dumps(night.W["es"], ensure_ascii=False), r"\b(coche|ustedes|vosotros|vale)\b")

    def test_scripts_fit_the_page_policy(self):
        for f in JS:
            s = (A / f).read_text()
            self.assertNotRegex(s, r"\beval\(|new Function|innerHTML|insertAdjacentHTML|document\.write|onclick\s*=|https?://|importScripts|fetch\(", f)
            for name in re.findall(r'"/e/([a-z]+)/"', s):
                self.assertIn(name, sitelinks.EVENTS)
            self.assertNotRegex(s, r'"/e/"\s*\+', f)

    def test_only_two_words_in_the_drawing(self):
        self.assertEqual(set(re.findall(r'word\(q, "([^"]+)"', (A / "vr-night-scene.js").read_text())), {"MOTEL", "PSYCHIC"})

    def test_sizes(self):
        z = lambda *fs: sum(len(gzip.compress((A / f).read_bytes(), 9)) for f in fs) / 1024
        self.assertLess(z("vr-night-core.js", "vr-night.js"), 9)
        self.assertLess(z("vr-night-scene.js"), 17)   # the plan said 13; the richer drawing takes 16 and loads after the page
        self.assertLess(z("vr-night.css"), 3)
        self.assertLess(z("vr-night-bar.js"), 3.5)
        self.assertLess((A / "night" / "poster.webp").stat().st_size, 45 * 1024)
        for f in ("og-en.jpg", "og-es.jpg"):
            self.assertLess((A / "night" / f).stat().st_size, 200 * 1024)


class Links(unittest.TestCase):
    """install() on small copies: adds, repeats without change, takes everything out when switched off."""
    PAGE = '<main><h1>x</h1><p class="lede">Intro.</p><ul class="list" style="list-style:none;padding-left:0"><li><input type="checkbox"></li></ul><ul class="list" style="list-style:none;padding-left:0">' + '<li><label><input type="checkbox"><span>s</span></label></li>' * 7 + "</ul></main>"

    def test_twice_the_same_and_off_again(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            root, site = t / "root", t / "site"
            shutil.copytree(ROOT / "site", root / "site", ignore=shutil.ignore_patterns("assets", "help"))
            (root / "config").mkdir()
            for p in ("guides/gta-6-ghost-ship", "es/guias/ovni-gta-6-vice-beach", "guides/gta-6-easter-eggs"):
                (site / p).mkdir(parents=True)
                (site / p / "index.html").write_text(self.PAGE)
            read = lambda: {f: f.read_text() for f in site.rglob("*.html")}
            before = read()
            self.assertEqual(night.install(site, root), 3)
            once = read()
            night.install(site, root)
            self.assertEqual(read(), once)
            ship = once[site / "guides/gta-6-ghost-ship/index.html"]
            self.assertIn('href="/night/"', ship)
            self.assertGreater(ship.index('id="nb-data"'), ship.rindex("</ul>"))   # after the checklist, before the rest: no jump
            self.assertIn('href="/es/noche/"', once[site / "es/guias/ovni-gta-6-vice-beach/index.html"])
            self.assertNotIn("nb-data", once[site / "guides/gta-6-easter-eggs/index.html"])
            (root / "config/night-clock.json").write_text('{"enabled": false}')
            self.assertEqual(night.install(site, root), 0)
            self.assertEqual(read(), before)

    def test_switched_off_pages_are_a_noindex_note(self):
        with tempfile.TemporaryDirectory() as t:
            t = Path(t)
            (t / "config").mkdir()
            (t / "config/night-clock.json").write_text('{"enabled": false}')

            def page(path, title, desc, body, **k):
                (t / path).mkdir(parents=True)
                (t / path / "index.html").write_text('<meta name="robots" content="index,follow">' + body)
            self.assertEqual(night.build(t, page, t), [])
            self.assertEqual(night.search_items("en", t), [])
            self.assertIn("noindex", (t / "night/index.html").read_text())
            self.assertIn("/es/guias/secretos-gta-6/", (t / "es/noche/index.html").read_text())


@unittest.skipUnless(night.enabled() and (SITE / "night" / "index.html").exists(), "no built site with the night clock")
class BuiltSite(unittest.TestCase):
    def test_links_resolve(self):
        for p in night.PATHS.values():
            doc = (SITE / p / "index.html").read_text()
            data = json.loads(re.search(r'id="nc-data">(.*?)</script>', doc, re.S)[1])
            urls = {s[k] for s in data["secrets"] for k in ("guide", "map") if s[k]} | set(re.findall(r'href="(/[^"#]*(?:#[^"]*)?)"', doc))
            for u in urls:
                path, _, frag = u.partition("#")
                f = SITE / path.lstrip("/")
                self.assertTrue(f.is_file() or (f / "index.html").exists(), u)
            self.assertNotIn("sponsored", doc)
            self.assertNotRegex(doc, r'style="|onclick=|media/official')
            self.assertEqual(doc.count('rel="alternate" hreflang='), 3)
            self.assertEqual(len(data["secrets"]), 8)
            for img in re.findall(r'(?:src|content)="(?:https://vicereplay.com)?(/(?:img|og)/[^"]+)"', doc):
                self.assertTrue((SITE / img.lstrip("/")).exists(), img)

    def test_links_in_and_bars(self):
        hold = {"guides/gta-6-easter-eggs": 1, "es/guias/secretos-gta-6": 1, "guides/gta-6-map-leonida-places": 1, "es/guias/mapa-gta-6": 1, "guides": 1, "es/guias": 1, "progress": 1,
                "es/progreso": 1, "links": 1, "": 1, "es": 1, "guides/gta-6-secret-missions": 1, "es/guias/misiones-secretas-gta-6": 1}
        hold.update({f"{h}/{g}": 2 for h, gs in (("guides", night.load()["pairs"]), ("es/guias", night.load()["pairs"].values())) for g in gs})
        for p, n in hold.items():
            doc = (SITE / p / "index.html").read_text()
            self.assertEqual(len(night.MARK.findall(doc)), n, p)
            self.assertIn('href="/es/noche/"' if p.startswith("es") else 'href="/night/"', doc, p)

    def test_a_second_install_changes_nothing(self):
        files = [SITE / p / "index.html" for p in ("guides/gta-6-ghost-ship", "", "es", "links", "es/progreso")]
        with tempfile.TemporaryDirectory() as t:
            for f in files:
                g = Path(t) / f.relative_to(SITE)
                g.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(f, g)
            night.install(t)   # the built pages carry the look (studio/skin/), so the first run here writes the plain cards again
            first = {f: (Path(t) / f.relative_to(SITE)).read_text() for f in files}
            night.install(t)
            for f in files:
                self.assertEqual((Path(t) / f.relative_to(SITE)).read_text(), first[f], f)

    def test_in_the_sitemaps_and_the_search(self):
        maps = "".join(f.read_text() for f in SITE.glob("sitemap*.xml"))
        for lang, p in night.PATHS.items():
            self.assertIn(f"https://vicereplay.com/{p}<", maps)
            self.assertIn(f'"/{p}"', (SITE / f"js/search-{lang}.json").read_text())


@unittest.skipUnless(not night.enabled() and (SITE / "night" / "index.html").exists(), "the night clock is on")
class SwitchedOffSite(unittest.TestCase):
    """The off switch must be publishable: with it the tests above rest and the built site must carry nothing of the clock."""
    def test_nothing_is_left(self):
        for p in night.PATHS.values():
            self.assertIn("noindex", (SITE / p / "index.html").read_text())
        for f in [*SITE.glob("sitemap*.xml"), *SITE.glob("js/search-*.json"), *SITE.glob("**/index.html")]:
            if f.parent.relative_to(SITE).as_posix() not in ("night", "es/noche"):
                self.assertNotRegex(f.read_text(), r"NIGHTLINK|/night/|/es/noche/|vr-night", f)


if __name__ == "__main__":
    unittest.main()
