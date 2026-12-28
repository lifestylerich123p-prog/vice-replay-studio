"""Website promo system (owner Nov 29, "Tracker promotion and website growth upgrade"): timing, safe zone, language,
claims, the promo episode itself, and the guards that keep the card renderer and other renders untouched."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

from studio import promo, renderdeps

ROOT = Path(__file__).resolve().parent.parent
EP = ROOT / "episodes" / "gta6-tracker-promo.json"


class Timeline(unittest.TestCase):
    BEATS = [{"id": "a", "min": 2.0, "actions": [{"at": 0.4}]}, {"id": "b", "min": 1.0, "actions": []}]

    def test_narration_sets_length_but_never_below_min(self):
        beats, lines, end, total = promo.plan_timeline(self.BEATS, [1.0, 3.0, 2.0], lead=0.1, gap=0.3, end_tail=0.4)
        self.assertEqual((beats[0]["start"], beats[0]["end"]), (0.0, 2.0))          # min wins over 1.0 + 0.4
        self.assertAlmostEqual(beats[1]["end"], 2.0 + 3.4, places=3)                 # narration wins over min
        self.assertAlmostEqual(beats[0]["actions"][0]["t"], 0.4)                     # absolute action time
        self.assertAlmostEqual(end, 5.4, places=3)
        self.assertAlmostEqual(total, 5.4 + 0.1 + 2.0 + 0.4, places=2)
        self.assertEqual(len(lines), 3)

    def test_languages_get_their_own_timing(self):
        en = promo.plan_timeline(self.BEATS, [1.0, 1.0, 1.0])[3]
        es = promo.plan_timeline(self.BEATS, [2.5, 2.5, 2.5])[3]
        self.assertGreater(es, en)

    def test_bad_inputs_refused(self):
        with self.assertRaises(ValueError):
            promo.plan_timeline(self.BEATS, [1.0, 1.0])                              # end card duration missing
        with self.assertRaises(ValueError):
            promo.plan_timeline([{"id": "x", "min": 0.5, "actions": [{"at": 0.45}]}], [0.1, 1.0])  # tap after beat


class SafeZoneLanguageClaims(unittest.TestCase):
    def test_safe_zone_and_button_rail(self):
        ok = {"head": {"x0": 40, "y0": 110, "x1": 320, "y1": 150}, "counter": {"x0": 65, "y0": 345, "x1": 295, "y1": 414}}
        self.assertEqual(promo.safe_violations(ok), [])
        bad = {"low": {"x0": 40, "y0": 400, "x1": 200, "y1": 430},                   # below y 1248 px
               "rail": {"x0": 200, "y0": 320, "x1": 330, "y1": 350},                  # under the like/comment buttons
               "high": {"x0": 40, "y0": 80, "x1": 200, "y1": 100}}                    # above y 288 px
        self.assertEqual(sorted(promo.safe_violations(bad)), ["high", "low", "rail"])

    def test_language_gate(self):
        self.assertEqual(promo.language_problems(["Marca lo que encontraste", "Sin spoilers: elige tu capítulo",
                                                  "vicereplay.com/es/progreso", "Tu compañero para GTA 6"], "es"), [])
        self.assertTrue(promo.language_problems(["Track your vehicles"], "es"))
        self.assertTrue(promo.language_problems(["Registra tus vehículos"], "en"))
        self.assertEqual(promo.language_problems(["Stop losing track", "Your GTA 6 companion"], "en"), [])

    def test_claims_never_imply_official_completion(self):
        for bad in ("Track 100% of GTA 6", "the official completion list", "Completa el juego al 100 %", "endorsed by Rockstar"):
            self.assertTrue(promo.FORBIDDEN.search(bad), bad)
        # the English disclaimer passes the pattern; the Spanish one says "no oficial", so QA exempts the legal line
        self.assertFalse(promo.FORBIDDEN.search("Unofficial fan site · not affiliated with Rockstar Games"))
        self.assertTrue(promo.FORBIDDEN.search("Sitio de fans no oficial · sin relación con Rockstar Games"))
        self.assertFalse(promo.FORBIDDEN.search("not affiliated with Rockstar Games"))

    def test_transcript_normalisation(self):
        self.assertEqual(promo.norm("Start tracking at ViceReplay.com, GTA VI"), "start tracking at vice replay com gta 6")
        self.assertEqual(promo.norm("en Vice Replay punto com, GTA seis"), "en vice replay com gta 6")
        self.assertLess(promo.wer("a b c d", "a b x d"), 0.3)


class PromoEpisode(unittest.TestCase):
    def setUp(self):
        self.ep = json.loads(EP.read_text())
        self.tpl = promo.TEMPLATES[self.ep["promo"]["template"]]

    def test_words_cover_every_beat_in_both_languages(self):
        ids = [b["id"] for b in self.tpl["beats"]]
        stamps = {a["stamp"] for b in self.tpl["beats"] for a in b.get("actions", []) if a.get("stamp")}
        for lang in ("en", "es"):
            w = self.ep["promo"][lang]
            self.assertEqual(len(w["lines"]), len(ids) + 1, lang)                    # one line per beat + the end card
            self.assertEqual(set(w["captions"]), set(ids), lang)
            self.assertTrue(stamps <= set(w["stamps"]), lang)
            shown = list(w["captions"].values()) + list(w["stamps"].values()) + list(w["counter"].values()) + \
                [w["end"][k] for k in ("tagline", "free")]
            self.assertEqual(promo.language_problems(shown, lang), [], lang)
            self.assertFalse([t for t in w["lines"] + shown if promo.FORBIDDEN.search(t)], lang)
            self.assertIn("rockstar", w["end"]["legal"].lower())
        self.assertTrue(self.ep["promo"]["es"]["end"]["url"].startswith("vicereplay.com/es/"))
        self.assertFalse(self.ep["promo"]["en"]["end"]["url"].startswith("vicereplay.com/es/"))
        self.assertNotIn("sin cuenta", " ".join(self.ep["promo"]["es"]["lines"]).lower())  # heard as "cincuenta"

    def test_gate_layout_fields(self):
        self.assertEqual(self.ep["renderer"], "promo")
        self.assertEqual([s["text"] for s in self.ep["short"]], self.ep["promo"]["en"]["lines"])
        self.assertEqual([s["text_es"] for s in self.ep["short"]], self.ep["promo"]["es"]["lines"])
        self.assertIn("GTA 6", self.ep["short_title"])
        self.assertIn("GTA 6", self.ep["short_es"]["title"])
        self.assertLessEqual(len(self.ep["short_title"]), 60)
        self.assertGreaterEqual(len(self.ep["sources"]), 2)
        self.assertTrue(all(isinstance(s, str) and "https://" in s for s in self.ep["sources"]))  # "Name: URL" strings

    def test_pages_and_destinations_exist_in_the_site_build(self):
        if not (promo.SITE / "index.html").exists():
            self.skipTest("no site checkout")
        for lang, page in self.tpl["page"].items():
            self.assertTrue((promo.SITE / page.strip("/") / "index.html").exists(), page)
            url = self.ep["promo"][lang]["end"]["url"]
            self.assertTrue((promo.SITE / url.split("/", 1)[1] / "index.html").exists(), url)

    def test_tracker_privacy_wording_is_precise(self):
        if not (promo.SITE / "progress" / "index.html").exists():
            self.skipTest("no site checkout")
        en = (promo.SITE / "progress" / "index.html").read_text()
        es = (promo.SITE / "es" / "progreso" / "index.html").read_text()
        self.assertIn("never sent to us", en)            # the page loads cookieless page counts: "nothing" was wrong
        self.assertNotIn("nothing is sent to us", en)
        self.assertIn("nunca nos llega", es)
        self.assertNotIn("no nos llega nada", es)

    def test_formats_backlog_covers_the_owner_list(self):
        ids = [f["id"] for f in promo.FORMATS]
        self.assertEqual(len(ids), len(set(ids)))
        for need in ("map-demo", "location-tracking", "vehicles", "chapter-filter", "secrets", "feature-update", "tutorial", "weekly"):
            self.assertIn(need, ids)


class AppEpisode(unittest.TestCase):
    """Dec 28 (owner: a Short that shows how the app works): several real pages, one spot, tools/app_render.js."""

    def setUp(self):
        self.ep = json.loads((ROOT / "episodes" / "gta6-app-how-it-works.json").read_text())
        self.tpl = promo.TEMPLATES["app"]

    def plan(self, lang, platform="youtube"):
        import tempfile
        d = Path(tempfile.mkdtemp())
        return promo.build_plan(self.ep, lang, "http://127.0.0.1:1", [1.5] * (len(self.tpl["beats"]) + 1), d, d / "v.mp4", platform)

    def test_words_cover_every_step_and_claim_nothing_more(self):
        ids = [b["id"] for b in self.tpl["beats"]]
        self.assertEqual([b.get("step") for b in self.tpl["beats"]], [None, 1, 2, 3, 4, 5])
        for lang in ("en", "es"):
            w = self.ep["promo"][lang]
            self.assertEqual((len(w["lines"]), set(w["captions"])), (len(ids) + 1, set(ids)), lang)
            shown = list(w["captions"].values()) + list(w["stamps"].values()) + [w["end"]["tagline"], w["end"]["free"]]
            self.assertEqual(promo.language_problems(shown, lang), [], lang)
            self.assertFalse([t for t in w["lines"] + shown if promo.FORBIDDEN.search(t)], lang)
        self.assertEqual([s["text"] for s in self.ep["short"]], self.ep["promo"]["en"]["lines"])
        self.assertEqual([s["text_es"] for s in self.ep["short"]], self.ep["promo"]["es"]["lines"])

    def test_plan_is_filled_in_and_seeds_a_player_who_has_not_found_the_spot(self):
        for lang, page in (("en", "/progress/"), ("es", "/es/progreso/")):
            p = self.plan(lang)
            self.assertNotRegex(json.dumps(p["beats"]), r"\{(query|chip|spot|progress)\}")
            self.assertEqual((p["seed"]["skip"], p["seed"]["data_page"]), (self.tpl["spot"], page))
            self.assertTrue(p["url"].endswith(self.tpl["page"][lang]))
            self.assertIsNone(p["end"]["bio"])
            self.assertTrue(self.plan(lang, "instagram")["end"]["bio"])

    def test_the_filmed_pages_and_the_spot_exist(self):
        if not (promo.SITE / "index.html").exists():
            self.skipTest("no site checkout")
        pins = json.loads((ROOT / "site" / "map-pins.json").read_text())
        pins = pins if isinstance(pins, list) else pins["pins"]
        self.assertIn(self.tpl["spot"], [x["id"] for x in pins])
        for key in ("page", "map", "progress"):
            for page in self.tpl[key].values():
                self.assertTrue((promo.SITE / page.strip("/") / "index.html").exists(), page)

    def test_renders_never_count_as_visits(self):
        js = (ROOT / "tools" / "app_render.js").read_text()
        self.assertIn("route(/cloudflareinsights", js)
        self.assertIn(r"\/e\/[a-z-]+", js)


class PlatformVariants(unittest.TestCase):
    """Owner Nov 29: openings, watermark, 'Link in bio' only where the profile link is active, GTA 6 never split."""

    def plan(self, lang, platform):
        import tempfile
        ep = json.loads(EP.read_text())
        n = len(promo.TEMPLATES["tracker"]["beats"]) + 1
        d = Path(tempfile.mkdtemp())
        return promo.build_plan(ep, lang, "http://127.0.0.1:1", [2.0] * n, d, d / "v.mp4", platform)

    def test_openings_and_watermark(self):
        en, es = self.plan("en", "youtube"), self.plan("es", "youtube")
        self.assertEqual(en["beats"][0]["caption"], "Free GTA\u00a06 progress tracker")
        self.assertEqual(es["beats"][0]["caption"], "Controla tu progreso en GTA\u00a06 gratis")
        self.assertEqual(en["watermark"], "vicereplay.com")
        self.assertTrue(all("GTA 6" not in b["caption"] for b in en["beats"] + es["beats"]))  # always the no-break space

    def test_link_in_bio_only_where_the_profile_link_is_active(self):
        self.assertTrue(promo.PLATFORMS["instagram"]["bio"])
        self.assertFalse(promo.PLATFORMS["youtube"]["bio"])                     # also the TikTok file: no website in bio
        self.assertEqual(self.plan("en", "instagram")["end"]["bio"], "Link in bio")
        self.assertEqual(self.plan("es", "instagram")["end"]["bio"], "Link en la bio")
        self.assertIsNone(self.plan("en", "youtube")["end"]["bio"])
        self.assertEqual(promo.variant_name("x", "es", "instagram"), "x-short-es-ig")
        self.assertEqual(promo.variant_name("x", "en", "youtube"), "x-short")    # the publishing gate's own file name

    def test_bio_page_leads_with_the_tracker(self):
        page = promo.SITE / "links" / "index.html"
        if not page.exists():
            self.skipTest("no site checkout")
        h = page.read_text()
        self.assertIn('href="/progress/"', h)
        self.assertIn('href="/es/progreso/"', h)
        self.assertLess(h.index('href="/progress/"'), h.index("<h2>Latest</h2>"))


class Guards(unittest.TestCase):
    def test_free_voice_cache_is_never_filed_as_everygen(self):
        import fnmatch
        reg = json.loads((ROOT / "rights" / "registry.json").read_text())
        everygen = next(e for e in reg if e["id"] == "everygen-voice")["match"]
        for lang, rid in (("en", "kokoro-voice"), ("es", "piper-voice")):
            f = f"media/voice-local/gta6-tracker-promo/{lang}/line1.wav"
            self.assertFalse(any(fnmatch.fnmatch(f, m) for m in everygen), f)       # paid voice ledger stays clean
            rec = next(e for e in reg if e["id"] == rid)
            self.assertTrue(any(fnmatch.fnmatch(f, m) for m in rec["match"]), f)
        self.assertIn('"voice-local"', (ROOT / "studio" / "promo.py").read_text())

    def test_card_renderer_refuses_a_promo_episode(self):
        r = subprocess.run([sys.executable, "-m", "studio.make_video", str(EP), "--short"], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("studio.promo render", r.stdout + r.stderr)

    def test_promo_key_changes_only_promo_fingerprints(self):
        plain = {"slug": "x", "short": [{"text": "a"}]}
        self.assertNotIn("promo", renderdeps.video_inputs(plain)["episode"])        # other episodes: unchanged hash
        with_promo = dict(plain, promo={"template": "tracker"})
        self.assertNotEqual(renderdeps.h(renderdeps.video_inputs(plain)), renderdeps.h(renderdeps.video_inputs(with_promo)))


if __name__ == "__main__":
    unittest.main()


class LateCheckpoints(unittest.TestCase):
    """Impl 002.3 (Dec 6): TikTok is read through the main chat only; a first reading at 7 d must not fill the 72 h
    checkpoint with 7-day numbers."""

    def _track(self, posted_hours_ago, metrics, existing=None):
        import datetime as dt
        import tempfile
        from unittest import mock
        from studio import webstats
        posted = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=posted_hours_ago)).isoformat()
        with tempfile.TemporaryDirectory() as d:
            track = Path(d) / "promo-tracking.json"
            track.write_text(json.dumps({"slug": "x", "posts": existing or {}}))
            with mock.patch.object(promo, "TRACK", track), mock.patch.object(promo, "_youtube_posts", return_value={}), \
                    mock.patch.object(promo, "_instagram_posts", return_value={}), \
                    mock.patch.object(promo, "site_visits", return_value={"status": "test"}), \
                    mock.patch.object(webstats, "update", side_effect=webstats.Unavailable("test")), \
                    mock.patch("builtins.print"):
                promo.track(EP, record=("tiktok-en", {"posted_at": posted, **metrics}))
            return json.loads(track.read_text())["posts"]["tiktok-en"]["checkpoints"]

    def test_a_week_late_reading_marks_72h_missed(self):
        cps = self._track(169.6, {"views": 400}, {"tiktok-en": {"checkpoints": {"24h": {"metrics": {"views": 130}}}}})
        self.assertEqual(cps["24h"]["metrics"]["views"], 130)
        self.assertNotIn("metrics", cps["72h"])
        self.assertIn("unavailable", cps["72h"]["missed"])
        self.assertEqual(cps["7d"]["metrics"]["views"], 400)

    def test_a_slightly_late_reading_still_counts(self):
        cps = self._track(26.3, {"views": 130})
        self.assertEqual(cps["24h"]["metrics"]["views"], 130)
        self.assertEqual(cps["24h"]["late_h"], 2.3)
