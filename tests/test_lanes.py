"""Videos that aren't about GTA 6 (studio/lanes.py; owner Dec 24, decision brand-lanes-dec24)."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import cardphotos, instagram_upload, lanes, youtube_es, youtube_upload

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config" / "channel.json").read_text())


def ep(**kw):
    e = {"slug": "ps5-controller-pc", "title": "PS5 controller on PC", "lane": "computer", "short_title": "Connect a PS5 controller to a PC",
         "short": [{"headline": "X", "text": "x", "chart": {"type": "text", "bg": "photo:media/art/desk-game.jpg"}}],
         "hashtags": ["PCgaming"], "tiktok_hashtags": ["#pcgaming"]}
    e.update(kw)
    return e


class Titles(unittest.TestCase):
    def test_gta_videos_keep_their_rule(self):
        self.assertIsNone(lanes.title_problem({}, "GTA 6 giant crab location"))
        self.assertIn("doesn't mention GTA 6", lanes.title_problem({}, "Giant crab location"))
        self.assertIn("doesn't mention GTA 6", lanes.title_problem({"lane": ""}, "PS5 storage full?"))

    def test_lane_titles_name_their_own_subject(self):
        self.assertIsNone(lanes.title_problem(ep(), "Connect a PS5 controller to a PC", CFG))
        self.assertIsNone(lanes.title_problem(ep(), "Cómo conectar el control de PS5 a la PC", CFG))
        self.assertIn("doesn't name its subject", lanes.title_problem(ep(), "Do this first", CFG))
        self.assertIn("doesn't name its subject", lanes.title_problem(ep(), "The PCH highway", CFG))

    def test_lane_titles_never_borrow_the_game(self):
        for t in ("Is your PC ready for GTA 6?", "PC tips #GTA6", "PC in Vice City", "Rockstar PC launcher", "GTA V PC"):
            self.assertIn("own subject", lanes.title_problem(ep(), t, CFG) or "", t)


class Material(unittest.TestCase):
    def test_clean_video_and_gta_video_pass(self):
        self.assertEqual(lanes.problems(ep(), CFG), [])
        self.assertEqual(lanes.problems({"short": [{"media": "media/official/vice-city-01.jpg"}]}, CFG), [])

    def test_rockstar_material_is_blocked_everywhere(self):
        for seg in ({"media": "../media/official/vice-city-01.jpg"}, {"media": "media/trailer/launch-trailer-1.mp4"},
                    {"media": "media/gameplay/a.mp4"}, {"chart": {"type": "text", "bg": "photo:media/official/vice-city-01.jpg"}},
                    {"chart_es": {"type": "list", "items": [["a", "media/official/x.jpg"]]}},
                    {"chart": {"type": "map", "pin": "G7"}}, {"chart": {"type": "route"}}):
            for e in (ep(short=[seg]), ep(short=[], segments=[seg]), ep(short=[], shorts=[{"id": "b", "segments": [seg]}])):
                self.assertTrue(lanes.problems(e, CFG), seg)
        self.assertTrue(lanes.problems(ep(thumbnail={"image": "media/official/vice-city-01.jpg"}), CFG))
        self.assertTrue(lanes.problems(ep(renderer="nightwalk"), CFG))

    def test_gta_tags_unknown_lane_and_switch(self):
        self.assertTrue(lanes.problems(ep(hashtags=["GTA6"]), CFG))
        self.assertTrue(lanes.problems(ep(tiktok_hashtags=["#gta6"]), CFG))
        self.assertTrue(lanes.problems(ep(tags=["GTA 6 PC"]), CFG))
        self.assertTrue(lanes.problems(ep(lane="cooking"), CFG))
        self.assertTrue(lanes.problems(ep(), {"lanes": {**CFG["lanes"], "on": False}}))
        self.assertTrue(lanes.problems(ep(), {}))


    def test_the_hd_folder_counts_as_rockstar_material(self):
        e = ep(short=[{"headline": "X", "text": "x", "chart": {"type": "text", "bg": "photo:media/official-hd/x.jpg"}}])
        self.assertTrue(any("official-hd" in b for b in lanes.problems(e)))

    def test_comments_cards_and_narration_never_name_the_game(self):
        seg = {"headline": "X", "text": "x", "chart": {"type": "text", "lines": ["A"], "bg": "photo:media/art/desk-game.jpg"}}
        self.assertEqual(lanes.problems(ep(short=[seg])), [])
        for bad in ({"pinned_comment": "More GTA 6 tricks"}, {"short_pinned_comment_es": "Más trucos de GTA 6"},
                    {"short_title_options": ["Works in GTA 6 too"]}, {"short": [{**seg, "text": "like in Vice City"}]},
                    {"short": [{**seg, "chart": {**seg["chart"], "lines": ["WORKS IN GTA 6 TOO"]}}]},
                    {"shorts": [{"id": "b", "description": "GTA VI", "segments": []}]}):
            self.assertTrue(any("not in a video without GTA 6" in b for b in lanes.problems(ep(**bad))), bad)


class ElsewhereInTheSystem(unittest.TestCase):
    """Dec 25 review: the tools that judge or list GTA 6 videos leave these alone."""

    def test_never_a_long_video_and_never_posted_right_away(self):
        from studio import approvals, longform
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "ps5-controller-pc.json"
            p.write_text(json.dumps(ep(segments=[{"headline": "X", "text": "x"}])))
            block = longform.checks(p, ("2027-01-16", "7:00 AM"), run_gate=False, store={})[0]
            self.assertTrue(any("never a long video" in b for b in block), block)
            # Dec 25: a long video at the daily 9:00 PM time crashed this check instead of being refused by it
            review = longform.checks(p, ("2027-01-16", "9:00 PM"), run_gate=False, store={})[1]
            self.assertTrue(any("long videos never take it" in r for r in review), review)
            review = approvals.checks(p, "short", "youtube-en", publish="now", store={}, run_gate=False)[1]
            self.assertTrue(any("never posted right away" in r for r in review), review)

    def test_answers_flops_and_title_swaps_skip_them(self):
        from unittest import mock

        from studio import answers, flops, title_swap
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "episodes").mkdir()
            (root / "episodes" / "ps5-controller-pc.json").write_text(json.dumps(ep(short_title_options=["a", "b"])))
            reg = {"VID": {"slug": "ps5-controller-pc", "item": "short", "title": "t", "uploaded": "2026-12-26"}}
            got, skipped = answers.build(root=root, public={"en": {"VID"}, "es": set()}, registry={"en": reg, "es": {}}, cut=[])
            self.assertEqual(got, [])
            self.assertIn("not about GTA 6", skipped[0][3])
            (root / "content" / "learn").mkdir(parents=True)
            (root / "content" / "learn" / "uploads.json").write_text(json.dumps(reg))
            with mock.patch.object(title_swap, "ROOT", root):
                self.assertEqual(title_swap.candidates(), {})
        v = {"id": "VID", "short": True, "views": 3, "published": "2026-12-20T00:00:00Z", "title": "PS5 tip"}
        with mock.patch.object(flops.scorecard, "tags", return_value={"kind": "short"}), \
                mock.patch.object(flops.lanes, "is_lane_slug", return_value=True):
            bad, skipped = flops.review([v], reg, dt.datetime(2026, 12, 25, tzinfo=dt.timezone.utc))
        self.assertEqual(bad, [])
        self.assertIn("its own test", skipped[0][1])

    def test_a_reserve_is_refused(self):
        from studio import reserve
        with self.assertRaises(SystemExit):
            reserve.register("ps5-no-sound-button", "en")


class Words(unittest.TestCase):
    def test_nothing_public_says_gta(self):
        for name in CFG["lanes"]["names"]:
            e = ep(lane=name)
            for lang in ("en", "es"):
                for text in (*lanes.hashtags(e, lang, CFG), *lanes.base_tags(e, lang, CFG), lanes.playlist(e, lang, CFG),
                             lanes.badge(lang), lanes.subscribe_line(lang), lanes.fan_line(e, lang, CFG)):
                    self.assertIsNone(lanes.GTA.search(text), text)

    def test_the_text_youtube_gets_never_names_the_game(self):
        """Whichever code adds a line (guide link, Spanish-channel line, subscribe line), the sent text is scanned."""
        from studio import longform
        body = f"Steps.\n\n{lanes.fan_line(ep())}\n\n{lanes.subscribe_line()}\n\n#PCgaming"
        sent = youtube_upload.with_subscribe(longform.final_description(ep(), body), "en")
        self.assertEqual(lanes.text_problems(ep(), "PS5 controller on PC", sent), [])
        self.assertIn("not affiliated with", sent)
        es = youtube_upload.with_subscribe(youtube_es.final_description(ep(), {"description": "Pasos."}), "es")
        self.assertEqual(lanes.text_problems(ep(), es), [])
        for bad in ("More GTA 6 guides: x", "not affiliated with Rockstar Games", "a trip to Vice City", "Leonida map"):
            self.assertTrue(lanes.text_problems(ep(), "t", bad), bad)
        self.assertEqual(lanes.text_problems({"slug": "g"}, "GTA 6 map"), [])   # GTA 6 videos: no such rule

    def test_every_lane_episode_is_clean(self):
        """The real files: title, description, comments, words on screen and spoken, both languages."""
        for f in sorted((ROOT / "episodes").glob("*.json")):
            e = json.loads(f.read_text())
            if isinstance(e, dict) and e.get("lane"):
                words = [v for k in ("title", "short_title", "short_title_options", "short_description", "pinned_comment",
                                     "short_pinned_comment_es", "short_es", "short", "segments", "tags", "hashtags",
                                     "tiktok_hashtags") for v in lanes._strings(e.get(k))]
                self.assertEqual([w for w in words if lanes.GTA.search(w)], [], f.name)
                self.assertEqual(lanes.problems(e), [], f.name)
                for t in (e.get("short_title"), (e.get("short_es") or {}).get("title")):
                    self.assertIsNone(lanes.title_problem(e, t) if t else None, f.name)

    def test_one_subscribe_line(self):
        d = "Hook.\n\n" + lanes.subscribe_line("en")
        self.assertEqual(youtube_upload.with_subscribe(d, "en"), d)

    def test_spanish_description(self):
        d = youtube_es.final_description(ep(), {"description": "Pasos."})
        self.assertEqual(d.count("sub_confirmation"), 1)
        for w in ("GTA", "Rockstar", "Take-Two"):
            self.assertNotIn(w, d)
        self.assertIn("GTA 6", youtube_es.final_description({}, {"description": "Pasos."}))

    def test_instagram_caption(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "e.json"
            f.write_text(json.dumps(ep()))
            self.assertIsNone(lanes.GTA.search(instagram_upload.episode_reel(f)[1]))
            f.write_text(json.dumps({"slug": "g", "title": "GTA 6 x"}))
            self.assertIn("#gta6news", instagram_upload.episode_reel(f)[1])


class Weekly(unittest.TestCase):
    def test_limit_counts_any_seven_days(self):
        with tempfile.TemporaryDirectory() as t:
            for s in ("a", "b", "c", "g"):
                (Path(t) / f"{s}.json").write_text(json.dumps({"slug": s, **({} if s == "g" else {"lane": "console"})}))
            q = [{"slug": "a", "item": "short", "en": ["2027-01-04", "12:00 PM"]},
                 {"slug": "b", "item": "short", "en": ["2027-01-08", "12:00 PM"], "es": ["2027-01-08", "4:00 PM"]},
                 {"slug": "g", "item": "short", "en": ["2027-01-06", "8:00 AM"]}]

            def why(slug, lang, day):
                two = {"lanes": {**CFG["lanes"], "max_per_week": 2}}
                return lanes.week_problem(ep(slug=slug), lang, dt.date.fromisoformat(day), two, q, t)
            self.assertIn("max 2 a week", why("c", "en", "2027-01-06"))
            self.assertIn("max 2 a week", why("c", "en", "2027-01-10"))   # Jan 4 - 10 holds both
            self.assertIsNone(why("c", "en", "2027-01-11"))               # Jan 5 - 11 holds one
            self.assertIsNone(why("a", "en", "2027-01-04"))               # its own booking doesn't count
            self.assertIsNone(why("c", "es", "2027-01-06"))
            self.assertIsNone(lanes.week_problem({"slug": "g"}, "en", dt.date(2027, 1, 6), CFG, q, t))

    def test_never_two_on_one_day(self):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / "a.json").write_text(json.dumps({"slug": "a", "lane": "console"}))
            q = [{"slug": "a", "item": "short", "en": ["2027-01-04", "12:00 PM"]}]
            self.assertIn("max 1 a day", lanes.week_problem(ep(slug="c"), "en", dt.date(2027, 1, 4), CFG, q, t))
            self.assertIsNone(lanes.week_problem(ep(slug="c"), "en", dt.date(2027, 1, 5), CFG, q, t))

    def test_the_real_settings_keep_gta_6_the_core(self):
        c = lanes.cfg()
        self.assertLessEqual(c["max_per_week"], 7)
        self.assertEqual(c["max_per_day"], 1)


class NotAReserve(unittest.TestCase):
    """Skeptics' finding, Dec 24: counted as How-To reserves they would hide a shortage of GTA 6 How-Tos, and the slot
    filler could book them on any day."""
    def test_never_counted_or_picked(self):
        from studio import reserve
        with tempfile.TemporaryDirectory() as t, mock.patch.object(reserve, "ROOT", Path(t)):
            (Path(t) / "episodes").mkdir()
            for s, x in (("g", {"category": "how-to"}), ("c", {"category": "how-to", "lane": "console"})):
                (Path(t) / "episodes" / f"{s}.json").write_text(json.dumps({"slug": s, **x}))
            rows = [("g:en", []), ("c:en", []), ("c:es", [])]
            self.assertEqual(reserve.eligible_slugs(rows=rows), {"en": {"g"}, "es": set()})


class OfficialSource(unittest.TestCase):
    def test_the_makers_page_is_official_only_for_its_own_product_video(self):
        from studio.vice import factcheck
        url, words = "https://www.playstation.com/en-us/support/hardware/x/", [("short", "set performance mode once")]
        e = {"claim_status": "confirmed", "sources": [url]}
        self.assertIn("no official source", json.dumps(factcheck.check_claims(e, words)))
        self.assertNotIn("no official source", json.dumps(factcheck.check_claims({**e, "lane": "console"}, words)))
        e["sources"] = ["https://help.steampowered.com/en/faqs/view/x"]    # Steam's own support pages (Dec 25)
        self.assertNotIn("no official source", json.dumps(factcheck.check_claims({**e, "lane": "computer"}, words)))
        self.assertIn("no official source", json.dumps(factcheck.check_claims(e, words)))
        e["sources"] = ["https://www.playstation.com.example.test/en-us/"]
        self.assertIn("no official source", json.dumps(factcheck.check_claims({**e, "lane": "console"}, words)))


class OwnArt(unittest.TestCase):
    def test_only_listed_drawings(self):
        self.assertTrue(cardphotos.own_art("photo:media/art/desk-game.jpg"))
        for bg in ("photo:media/art/unknown.jpg", "photo:media/official/desk-game.jpg", "photo:media/art/../official/x.jpg",
                   "vice", None):
            self.assertFalse(cardphotos.own_art(bg), bg)

    def test_every_listed_drawing_exists(self):
        for x in json.loads((ROOT / "tools" / "art" / "backgrounds.json").read_text()):
            self.assertTrue((ROOT / "media" / "art" / f"{x['name']}.jpg").exists(), x["name"])


if __name__ == "__main__":
    unittest.main()
