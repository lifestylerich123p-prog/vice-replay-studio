"""Dec 24: the long videos that run on the game's own clock (studio/nightwalk.py). The promise to viewers is the clock, so
these tests hold it: a line with a game time is spoken exactly then, or the plan stops with an error."""
import copy
import json
import re
import unittest
from pathlib import Path
from unittest import mock

from studio import make_video, nightwalk as N
from studio.vice import viewcheck as V

ROOT = Path(__file__).resolve().parent.parent
EP = {"slug": "x", "title": "GTA 6 test", "renderer": "nightwalk", "format": "guide", "sources": ["A: https://a.example/x"],
      "night": {"n": 1, "start": "12:30 AM", "lead": 0.5, "outro": 3,
                "steps": [{"time": "12:30", "at": "12:30 AM", "name": "One", "do": "go"}, {"time": "12:32", "at": "12:32 AM", "name": "Two", "do": "look"}]},
      "segments": [{"text": "Get ready.", "scene": "title", "chapter": "Start"},
                   {"text": "It's 12:30.", "scene": "lighthouse", "at": "12:30 AM", "chapter": "12:30 AM One"},
                   {"text": "Keep going.", "scene": "lighthouse"},
                   {"text": "It's 12:32.", "scene": "boat", "at": "12:32 AM", "chapter": "12:32 AM Two"}]}


def ep(**kw):
    return dict(copy.deepcopy(EP), **kw)


class Clock(unittest.TestCase):
    def test_reads_and_writes_clock_times(self):
        self.assertEqual([N.minutes(x) for x in ("12:00 AM", "1:30 am", "12:30 PM", "11:59 PM")], [0, 90, 750, 1439])
        self.assertEqual([N.clock_text(m) for m in (0, 90, 750, 1439, 1450)], ["12:00 AM", "1:30 AM", "12:30 PM", "11:59 PM", "12:10 AM"])
        for bad in ("25:00", "1:30", "13:00 PM", "0:10 AM", "1:75 AM"):
            with self.assertRaises(ValueError):
                N.minutes(bad)

    def test_a_night_can_cross_midnight(self):
        self.assertEqual(N.after("12:10 AM", N.minutes("10:00 PM")), 1450)
        self.assertEqual(N.after("11:00 PM", N.minutes("10:00 PM")), 1380)

    def test_clock_lines_start_exactly_on_time(self):
        tl = N.timeline(EP, [2, 2, 2, 2])
        t0 = tl["clock"]["t0"]
        self.assertAlmostEqual(tl["segs"][1]["v0"], t0)
        self.assertAlmostEqual(tl["segs"][3]["v0"], t0 + 12)      # two game minutes = 12 real seconds
        self.assertEqual(N.game_time(tl, tl["segs"][3]["v0"]), "12:32 AM")
        self.assertEqual(N.game_time(tl, 0), "before the clock")

    def test_a_late_script_stops_instead_of_bending_the_clock(self):
        with self.assertRaisesRegex(ValueError, r"line 4 is due at 12:32 AM .* too late"):
            N.timeline(EP, [2, 2, 14, 2])

    def test_the_first_clock_line_is_the_start_time(self):
        e = ep()
        e["segments"][1]["at"] = "12:31 AM"
        with self.assertRaisesRegex(ValueError, "start time"):
            N.timeline(e, [2, 2, 2, 2])

    def test_the_page_loads_every_scene_file(self):
        page = (ROOT / "tools" / "night" / "scene.html").read_text()
        for f in N.SCENES:
            self.assertIn(f'<script src="{f}">', page)

    def test_a_shot_that_goes_on_keeps_its_cues_running(self):
        """Dec 24: every new line restarted the fog, the detector and the ship; a cue counts from the line that set it."""
        e = ep()
        e["segments"][1]["opts"] = {"fogAt": 3}                 # lines 2 and 3 are one shot, line 4 is another
        with mock.patch.object(N, "groups", return_value=[]):
            rows = N.build_plan(e, ROOT, [(None, 2, None)] * 4, ROOT)["segs"]
        self.assertEqual(rows[2]["opts"], {"fogAt": 3})
        self.assertEqual(rows[2]["o0"], rows[1]["t0"])
        self.assertEqual(rows[3]["o0"], rows[3]["t0"])
        self.assertIn("s.o0", (ROOT / "tools" / "night" / "hud.js").read_text())

    def test_shots_cover_the_whole_video_without_holes(self):
        tl = N.timeline(EP, [2, 2, 2, 2])
        rows = tl["segs"]
        self.assertEqual(rows[0]["t0"], 0)
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(a["t1"], b["t0"])
        self.assertAlmostEqual(rows[-1]["t1"], tl["total"], places=2)


class Script(unittest.TestCase):
    def test_a_good_episode_has_no_problems(self):
        self.assertEqual(N.problems(EP), [])

    def test_problems_are_named(self):
        e = ep(renderer="other", night={})
        e["segments"][0].update(text="", scene="casino", amb="rain", fx=[["boom", 0]], at="25:00")
        text = "\n".join(N.problems(e))
        for part in ("renderer", '"start"', "no text", "unknown scene 'casino'", "unknown amb 'rain'", "unknown fx 'boom'", "not a clock time"):
            self.assertIn(part, text)

    def test_official_pictures_must_go_through_the_rights_gate(self):
        e = ep()
        e["segments"][0]["scene"] = "map"
        e["segments"][2]["scene"] = "photo"
        text = "\n".join(N.problems(e))
        self.assertIn("official map", text)
        self.assertIn("official picture", text)
        e["segments"][0]["media"] = f"../{N.MAP_FILE}"
        e["segments"][2]["media"] = "../media/official/x.jpg"
        self.assertEqual(N.problems(e), [])

    def test_no_render_without_sources_and_claims(self):
        block, _ = N.script_check(ep())
        self.assertTrue(block)
        e = ep(sources=["A: https://a.example/x", "B: https://b.example/x"], claims=[
            {"claim": "The door opens at night", "kind": "instruction", "keywords": ["door"], "wording": "fact",
             "evidence": [{"url": "https://a.example/x", "type": "guide", "checked": "search-summary", "supports": "s"}]}])
        block, _ = N.script_check(e)
        self.assertTrue(any(b.startswith("claims:") for b in block), block)

    def test_spoiler_words_and_a_missing_claim_status_stop_before_the_render(self):
        """Dec 24: 'your engine dies' and a ghost story without claim_status were only caught after a 12-minute render."""
        ev = [{"url": f"https://{h}.example/x", "type": "guide", "publisher": h, "checked": "direct", "supports": "s", "quote": "q", "support": "explicit"} for h in "ab"]
        e = ep(sources=["A: https://a.example/x", "B: https://b.example/x"],
               claims=[{"claim": "c", "kind": "instruction", "keywords": ["ghost"], "wording": "fact", "evidence": ev}])
        e["segments"][2]["text"] = "Two ghosts, and then your engine dies."
        self.assertTrue(any(b.startswith("facts:") for b in N.script_check(e)[0]))

    def test_map_pins_are_placed_from_the_poster_and_never_outside_the_crop(self):
        import tempfile
        n = {"map": {"at": "Grayson", "dx": .12, "dy": .072, "w": .75}}
        with tempfile.TemporaryDirectory() as d:
            _, pin, spot = N.map_crop(n, Path(d))
            self.assertTrue(all(0 < v < 1 for v in pin))
            self.assertLess(spot(.3805, .218)[0], pin[0])        # Grayson lies left of the crop's middle
            with self.assertRaisesRegex(ValueError, "outside"):
                spot(.99, .99)

    def test_render_stops_before_drawing_when_the_script_check_blocks(self):
        with mock.patch.object(N, "script_check", return_value=(["claims: bad"], [])), \
                mock.patch.object(N, "prepare") as prep, mock.patch.object(Path, "read_text", return_value=json.dumps(EP)):
            with self.assertRaises(SystemExit):
                N.render("episodes/x.json")
            prep.assert_not_called()


class Captions(unittest.TestCase):
    def test_every_word_is_kept_in_order(self):
        text = "Climb to the top, and wait. Two ghosts are arguing about something nobody wrote down, not even once."
        g = N.groups(text, None, 10.0, 16.0)
        self.assertEqual(" ".join(w for x in g for w, _ in x["w"]), text)
        self.assertTrue(all(len(x["w"]) <= 8 for x in g))        # 7, or 8 when a lone last word joins its line
        self.assertTrue(all(a["b"] <= b["a"] for a, b in zip(g, g[1:])))
        self.assertAlmostEqual(g[0]["w"][0][1], 10.0)

    def test_no_lone_last_word_and_no_break_inside_a_saint(self):
        """Dec 24 (independent review): "Two guides say you have until | 4." and "The St. | Augustine Light"."""
        g = [[w for w, _ in x["w"]] for x in N.groups("Two guides say the night runs until 4.", None, 0, 4)]
        self.assertEqual(g, [["Two", "guides", "say", "the", "night", "runs", "until", "4."]])
        g = [" ".join(w for w, _ in x["w"]) for x in N.groups("The St. Augustine Light, in Florida.", None, 0, 4)]
        self.assertFalse(any(x.endswith("St.") for x in g), g)
        g = [[w for w, _ in x["w"]] for x in N.groups("Look out to sea. There.", None, 0, 3)]
        self.assertEqual(g[-1], ["There."])                      # a one-word sentence keeps its own caption

    def test_spoken_times_are_used_when_they_match_the_words(self):
        g = N.groups("One two.", [(0.1, 0.3), (0.5, 0.9)], 5.0, 6.0)
        self.assertEqual([t for _, t in g[0]["w"]], [5.1, 5.5])


class Package(unittest.TestCase):
    def test_description_says_what_is_drawn_and_who_owns_the_map(self):
        e = ep()
        plan = N.timeline(e, [12, 2, 2, 12])
        with mock.patch.object(N, "chapters", return_value=[]):
            d = N.description(e, plan)
        self.assertIn("not affiliated with Rockstar Games", d)
        self.assertIn("our own drawings, not game footage", d)
        self.assertIn("https://a.example/x", d)
        self.assertNotIn("screenshots", d)

    def test_the_description_says_where_the_game_clock_starts(self):
        e = ep(description="The game clock in the video starts at {start}.")
        with mock.patch.object(N, "chapters", return_value=[]):
            d = N.description(e, N.timeline(e, [70, 2, 2, 2]))
        self.assertRegex(d, r"starts at 1:1\d\.")
        self.assertNotIn("{start}", d)

    def test_our_drawings_all_have_their_rights_entry(self):
        reg = json.loads((ROOT / "rights" / "registry.json").read_text())
        x = next(e for e in (reg if isinstance(reg, list) else reg["entries"]) if e["id"] == "vice-replay-night-scenes")
        for f in N.SCENES:
            self.assertIn(f"tools/night/{f}", x["asset_class"])

    def test_every_sound_is_generated_and_stays_below_clipping(self):
        import numpy as np
        for name, make in N.FX.items():
            y = make()
            self.assertGreater(len(y), 1000, name)
            self.assertTrue(np.all(np.isfinite(y)), name)
            self.assertLess(float(np.max(np.abs(y))), 1.0, name)

    def test_captions_keep_names_and_hour_ranges_together(self):
        for text, keep in (("One says he comes at you with a machete. It calls him the Florida Man version.", "Florida Man"),
                           ("You really have to come here at night between 10 and 2. Trust the sign.", "10 and 2.")):
            shown = [" ".join(w for w, _ in g["w"]) for g in N.groups(text, None, 0, 6)]
            self.assertTrue(any(keep in g for g in shown), shown)

    def test_every_spoken_line_ends_at_the_same_loudness(self):
        np = N._np()
        t = np.arange(N.SR) / N.SR
        even = np.sin(2 * np.pi * 220 * t)                                       # a steady line
        spiky = even * .3
        spiky[N.SR // 2:N.SR // 2 + 200] = 1.0                                   # one hard consonant above a soft line
        def db(x):
            return 20 * np.log10(np.sqrt(np.mean(x[:N.SR // 4] ** 2)))
        a, b = N.level(even, N.SR), N.level(spiky, N.SR)
        self.assertLess(abs(db(a) - db(b)), 1.5)                                 # by peak alone they'd be 10 dB apart
        for x in (a, b, N.level(np.zeros(N.SR), N.SR), N.level(even[:100], N.SR)):
            self.assertTrue(np.isfinite(x).all())
            self.assertLessEqual(float(np.max(np.abs(x))), .95)

    def test_every_scene_name_used_by_an_episode_exists_in_the_drawings(self):
        for f in (ROOT / "episodes").glob("*.json"):
            e = json.loads(f.read_text())
            if e.get("renderer") == "nightwalk":
                self.assertEqual(N.problems(e), [], f.name)

    def test_drawings_never_load_anything_from_the_internet(self):
        for f in (ROOT / "tools" / "night").iterdir():
            self.assertFalse(re.search(r"https?://(?!www\.w3\.org)", f.read_text()), f.name)


class Labels(unittest.TestCase):
    def plan(self, e):
        with mock.patch.object(N, "map_crop", return_value=(ROOT / "x.jpg", [.5, .5], lambda x, y: [x, y])):
            return N.build_plan(e, ROOT, [(None, 2, None)] * 4, ROOT)["segs"]

    def test_the_clock_label_stays_until_a_line_changes_it(self):
        e = ep()
        e["segments"][2]["clock"] = "THIS VIDEO'S CLOCK"
        self.assertEqual([x["clock"] for x in self.plan(e)], [None, None, "THIS VIDEO'S CLOCK", "THIS VIDEO'S CLOCK"])

    def test_an_empty_pin_list_draws_no_pin(self):
        # Dec 24: [] fell back to the default pin and marked a place no source gives
        e = ep()
        e["night"]["map"] = {"at": "Grayson"}
        for i, pins in ((2, []), (3, None)):
            e["segments"][i].update(scene="map", cut=True, opts={} if pins is None else {"pins": pins})
        rows = self.plan(e)
        self.assertEqual((rows[2]["opts"]["pins"], rows[3]["opts"]["pins"]), ([], None))

    def test_summary_items_light_up_when_they_are_said(self):
        self.assertEqual(N.spoken_at("The ghosts. The ship.", [(0, .2), (.3, .8), (1.1, 1.2), (1.4, 2)], ["ghosts", "ship"], 2), [.3, 1.4])
        self.assertEqual(N.spoken_at("The ghosts. The ship.", None, ["ship"], 2), [1.5])
        with self.assertRaisesRegex(ValueError, "isn't said"):
            N.spoken_at("The ship. The ghosts.", None, ["ghosts", "ship"], 2)


    def test_cues_can_follow_a_spoken_word(self):
        e, said = ep(), [(0, .2), (.3, .6), (1.0, 1.4), (1.5, 1.9)]
        e["segments"][2].update(text="Fog. Then, the engine.", scene="boat", opts={"fogAt": "@fog-1", "deadAt": "@engine"}, amb="fog",
                                ambAt="@engine", fx=[["stall", "@engine"], ["bell"]], note={"lines": ["A", "B"], "ats": ["fog", "engine"]})
        x = N.build_plan(e, ROOT, [(None, 2, None)] * 2 + [(None, 2, said)] + [(None, 2, None)], ROOT)["segs"][2]
        lead = x["v0"] - x["t0"]                              # opts and the note count from the picture, sounds from the voice
        self.assertEqual((x["opts"]["fogAt"], x["opts"]["deadAt"]), (round(lead - 1, 2), round(lead + 1.5, 2)))
        self.assertEqual((x["fx"], x["note"]["ats"]), ([["stall", 1.5], ["bell", 0]], [round(lead, 2), round(lead + 1.5, 2)]))
        self.assertAlmostEqual(x["ambT"], x["v0"] + 1.5, 2)

    def test_a_cue_can_wait_for_a_later_line(self):
        e = ep()
        e["segments"][1]["opts"] = {"darkAt": "@+1:going+0.5"}
        rows = N.build_plan(e, ROOT, [(None, 2, None)] * 2 + [(None, 2, [(0, .5), (.8, 1.4)])] + [(None, 2, None)], ROOT)["segs"]
        self.assertAlmostEqual(rows[1]["t0"] + rows[1]["opts"]["darkAt"], rows[2]["v0"] + 1.3, 2)

    def test_names_and_clock_times_stay_on_one_caption(self):
        g = [" ".join(w for w, _ in c["w"]) for c in N.groups("GTA five had a ghost on Mount Gordo and any time between ten or 10 PM works well.", None, 0, 6)]
        self.assertTrue(any("Mount Gordo" in x for x in g) and any("10 PM" in x for x in g), g)


class Gates(unittest.TestCase):
    def test_drawn_scenes_count_as_our_own_material_only_with_their_rights_entry(self):
        self.assertEqual(V.first_party_footage({"renderer": "nightwalk"}), (True, "vice-replay-night-scenes"))
        with mock.patch.object(V.Path, "read_text", return_value=json.dumps({"entries": []})):
            self.assertFalse(V.first_party_footage({"renderer": "nightwalk"})[0])

    def test_make_video_refuses_a_night_episode(self):
        f = ROOT / "output" / "test-nightwalk.json"
        f.parent.mkdir(exist_ok=True)
        f.write_text(json.dumps(EP))
        try:
            with mock.patch("sys.argv", ["make_video", str(f)]), self.assertRaisesRegex(SystemExit, "studio.nightwalk render"):
                make_video.main()
        finally:
            f.unlink()


class SpokenLetters(unittest.TestCase):
    """Dec 24: "G T A has done this before" was spoken "gee tee uh": the voice reads a lone capital A as the article.
    Joined ("GTA", "4 AM") it is spelled out correctly, so a spaced spelling stops the plan before anything is drawn."""
    def test_spaced_letters_with_an_a_are_found(self):
        for bad in ("G T A has done this before.", "before four A M.", "ten P M to two A M", "the A I did it"):
            self.assertTrue(N.misread(bad), bad)
        for good in ("GTA has done this before.", "before four AM.", "A boat is there.", "Stay up. A ghost. A knife.",
                     "on S R seventy three", "ten PM", "Is that A? No. I am here."):
            self.assertEqual(N.misread(good), [], good)

    def test_the_voice_step_refuses_such_a_line(self):
        e = ep()
        e["segments"][2]["say"] = "Keep going until four A M."
        with self.assertRaisesRegex(ValueError, "line 3.*A M"):
            N.voice(e, Path("/nonexistent"))

    def test_no_night_has_one(self):
        for f in sorted((ROOT / "episodes").glob("*-night.json")):
            e = json.loads(f.read_text())
            if e.get("renderer") == "nightwalk":
                self.assertEqual([x for s in e["segments"] for x in N.misread(s.get("say") or s["text"])], [], f.name)


if __name__ == "__main__":
    unittest.main()
