"""Channel home pages from config/channel-home.json (Jan 1, 2027): order, membership, and that it never deletes videos."""
import json
import unittest
from pathlib import Path
from unittest import mock

from studio import channel_home as H
from studio.instagram_upload import CAPTION_MAX, episode_reel

ROOT = Path(__file__).resolve().parent.parent


class Plan(unittest.TestCase):
    def test_rows(self):
        self.assertEqual(H.plan_rows(["a", "b"], ["a", "b"]), ([], [], False))
        self.assertEqual(H.plan_rows(["a", "b"], ["b", "a"]), ([], [], True))
        self.assertEqual(H.plan_rows(["a", "b"], ["a", "x"]), (["b"], ["x"], False))

    def test_members_keep_the_config_order_and_skip_what_is_not_uploaded(self):
        reg = {"v1": {"slug": "b"}, "v2": {"slug": "a"}, "v3": {"slug": "a", "item": "news"}}
        self.assertEqual(H.members({"slugs": ["a", "zzz", "b"]}, reg), ["v2", "v1"])
        reg = {"v1": {"slug": "gta6-ps5-x"}, "v2": {"slug": "gta6-ufo"}, "v3": {"slug": "ps5-y"}, "v4": {"slug": "ps5-no"}}
        self.assertEqual(H.members({"match": "^(gta6-)?ps5-", "not": ["ps5-no"]}, reg), ["v3", "v1"])

    def test_the_map_stays_first_and_every_row_exists(self):
        cfg = H.load()
        self.assertEqual(cfg["en"]["home"][0], "GTA 6 Map: Where to Find It")
        for lang in ("en", "es"):
            self.assertLessEqual(len(cfg[lang]["home"]), 12)
            for title, rule in cfg[lang]["playlists"].items():
                self.assertIn(title, cfg[lang]["home"])
                self.assertTrue(rule["description"])
                for s in rule.get("slugs", []):
                    self.assertTrue((ROOT / "episodes" / f"{s}.json").exists(), s)
            for new in cfg[lang]["renamed"].values():
                self.assertIn(f'"{new}"', (ROOT / "config" / "channel.json").read_text())  # new uploads go to the new name

    def test_dry_run_sends_only_reads_and_apply_never_deletes_a_video_or_playlist(self):
        ids = {k: v["channel_id"] for k, v in H.channels().items() if v.get("channel_id")}
        calls = []

        def req(method, url, tok, body=None, **k):
            calls.append((method, url))
            if "channels?part=id" in url:
                return {"items": [{"id": ids["vice-replay"]}]}, {}
            if "/playlists?" in url and method == "GET":
                return {"items": [{"id": "P1", "snippet": {"title": "GTA 6 Map: Where to Find It"}},
                                  {"id": "P2", "snippet": {"title": "Old news"}}]}, {}
            if "channelSections" in url and method == "GET":
                return {"items": [{"id": "S1", "snippet": {"type": "singleplaylist", "position": 0},
                                   "contentDetails": {"playlists": ["P2"]}}]}, {}
            if "videos?part=status" in url:
                return {"items": [{"id": i, "status": {"privacyStatus": "public"}}
                                  for i in url.split("id=")[1].split(",")[:2]]}, {}
            return {"id": "NEW", "items": []}, {}
        with mock.patch.object(H, "req", req), mock.patch.object(H, "log_branding") as log:
            H.run("en", tok="t")
            self.assertEqual({m for m, _ in calls}, {"GET"})
            log.assert_not_called()
            calls.clear()
            H.run("en", apply=True, tok="t")
            log.assert_called()
        gone = [u for m, u in calls if m == "DELETE"]
        self.assertTrue(gone and all("/channelSections?id=" in u for u in gone), gone)
        rows = [m for m, u in calls if "channelSections" in u and m != "GET"]
        self.assertLess(rows.index("POST"), rows.index("DELETE"))          # new rows first: never an empty page
        old = [c.args[2] for c in log.call_args_list if c.args[1] == "home rows"][0]
        self.assertEqual(old[0]["contentDetails"], {"playlists": ["P2"]})   # enough to put it back by hand

    def test_too_few_writes_left_leaves_the_rows_alone(self):
        ids = {k: v["channel_id"] for k, v in H.channels().items() if v.get("channel_id")}
        calls = []

        def req(method, url, tok, body=None, **k):
            calls.append((method, url))
            if "channels?part=id" in url:
                return {"items": [{"id": ids["vice-replay"]}]}, {}
            if "channelSections" in url and method == "GET":
                return {"items": [{"id": "S1", "snippet": {"type": "popularuploads", "position": 0}},
                                  {"id": "S2", "snippet": {"type": "recentuploads", "position": 1}}]}, {}
            return {"id": "NEW", "items": []}, {}
        with mock.patch.object(H, "req", req), mock.patch.object(H, "log_branding"):
            H.run("en", apply=True, cap=2, tok="t")
        self.assertFalse([c for c in calls if "channelSections" in c[1] and c[0] != "GET"])

    def _live(self, calls, titles, sections=(), fail=()):
        ids, fail = {k: v["channel_id"] for k, v in H.channels().items() if v.get("channel_id")}, list(fail)

        def req(method, url, tok, body=None, **k):
            calls.append((method, url))
            if "channels?part=id" in url:
                return {"items": [{"id": ids["vice-replay"]}]}, {}
            if "/playlists?" in url and method == "GET":
                return {"items": [{"id": f"P{n}", "snippet": {"title": t}} for n, t in enumerate(titles)]}, {}
            if "channelSections" in url and method == "GET":
                return {"items": list(sections)}, {}
            if "videos?part=status" in url:
                return {"items": [{"id": url.split("id=")[1].split(",")[0], "status": {"privacyStatus": "public"}}]}, {}
            if method == "POST" and "playlistItems" in url and fail:
                raise SystemExit(fail.pop())
            return {"id": "NEW", "items": []}, {}
        return req

    def test_sync_never_makes_a_second_playlist_before_the_rename(self):
        calls = []
        with mock.patch.object(H, "req", self._live(calls, ["Console Help"])), self.assertRaises(SystemExit):
            H.run("en", apply=True, rows=False, tok="t")
        self.assertEqual({m for m, _ in calls}, {"GET"})

    def test_a_new_playlist_that_isnt_ready_is_tried_again(self):
        calls = []
        with mock.patch.object(H, "req", self._live(calls, [], fail=["404", "404"])), mock.patch.object(H, "log_branding"), \
                mock.patch.object(H.time, "sleep") as nap:
            H.run("en", apply=True, rows=False, tok="t")
        self.assertEqual(nap.call_count, 2)

    def test_a_double_row_comes_off(self):
        row = lambda i: {"id": f"S{i}", "snippet": {"type": "popularUploads", "position": i}}
        calls = []
        with mock.patch.object(H, "req", self._live(calls, [], [row(0), row(1)])), mock.patch.object(H, "log_branding"):
            H.run("en", apply=True, tok="t")
        self.assertEqual([u.split("id=")[1] for m, u in calls if m == "DELETE"], ["S1"])

    def test_an_unknown_option_writes_nothing(self):
        with mock.patch.object(H, "run") as run:
            for bad in (["apply", "--dry-run"], ["apply", "--lang", "fr"], ["apply", "--max"], ["go"]):
                self.assertEqual(H.main(bad), 2)
            run.assert_not_called()
            H.main(["apply", "--lang", "en", "--max", "5"])
            run.assert_called_once()

    def test_wrong_channel_is_refused(self):
        with mock.patch.object(H, "req", lambda *a, **k: ({"items": [{"id": "someone-else"}]}, {})):
            with self.assertRaises(SystemExit):
                H.run("en", apply=True, tok="t")


class InstagramCaption(unittest.TestCase):
    def test_title_and_answer_first_without_youtube_words(self):
        cap = episode_reel(ROOT / "episodes" / "gta6-alien-base-where.json")[1]
        first = cap.split("\n")[0]
        self.assertNotIn("#", first)
        self.assertNotIn("playlist", cap)
        self.assertNotIn("#Shorts", cap)
        for kept in ("can be different in your game", "Sources:", "not affiliated", "AI narration", "Save this"):
            self.assertIn(kept, cap)
        self.assertLess(cap.index("secret base under"), cap.index("Save this"))

    def test_a_long_description_never_pushes_the_ai_line_out(self):
        cap = episode_reel(ROOT / "episodes" / "gta6-ps5-ssd-to-new-ps5.json")[1]
        self.assertLessEqual(len(cap), CAPTION_MAX)
        for kept in ("AI narration", "Sources:", "Not affiliated"):
            self.assertIn(kept, cap)

    def test_a_number_in_the_title_is_not_a_hashtag(self):
        self.assertIn("#2 streamer", episode_reel(ROOT / "episodes" / "gta6-stream-wars.json")[1].split("\n")[0])


if __name__ == "__main__":
    unittest.main()
