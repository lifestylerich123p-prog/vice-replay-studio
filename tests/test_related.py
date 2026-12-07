import unittest

from studio.related import clusters_by_slug, pin_videos, plan

CL = {"shops": {"published_en": ["shoe", "mask", "video-store"], "published_es": ["shoe"]},
      "custom": {"published_en": ["mask", "barber"]},
      "solo": {"published_en": ["darts"]},
      "_note": "text entries are ignored"}
UP = {"S1": {"slug": "shoe", "item": "short", "title": "Shoe", "uploaded": "x"},
      "M1": {"slug": "mask", "item": "short", "title": "Mask", "uploaded": "x"},
      "V1": {"slug": "video-store", "item": "short", "title": "Video", "uploaded": "x"},
      "B1": {"slug": "barber", "item": "short", "title": "Barber", "uploaded": "x"},
      "D1": {"slug": "darts", "item": "short", "title": "Darts", "uploaded": "x"}}
VIEWS = {"S1": 1200, "M1": 380, "V1": 40, "B1": 120}


class Related(unittest.TestCase):
    def test_most_shared_clusters_then_views(self):
        rows = {r[0]: r[2] for r in plan("en", CL, UP, VIEWS)}
        self.assertEqual(rows["V1"], "S1")   # same cluster, most views
        self.assertEqual(rows["S1"], "M1")   # never itself
        self.assertEqual(rows["B1"], "M1")   # shares 'custom'
        self.assertEqual(rows["M1"], "S1")   # one shared cluster each: the proven (more-viewed) one wins
        self.assertEqual(rows["D1"], "nbxIU7S67c4")  # alone in its cluster -> long guide

    def test_spanish_inherits_english_clusters_by_slug(self):
        es_up = {"E1": {"slug": "mask", "item": "short", "title": "Máscara", "uploaded": "x"},
                 "E2": {"slug": "video-store-es", "item": "short", "title": "Tienda", "uploaded": "x"}}
        by = clusters_by_slug(CL, "es", es_up)
        self.assertIn("mask", by)
        self.assertEqual(by["video-store-es"], {"shops"})
        self.assertNotIn("shoe", by)  # no Spanish upload for it
        rows = {r[0]: r[2] for r in plan("es", CL, es_up, {})}
        self.assertEqual(rows["E2"], "E1")
        self.assertTrue(all("n/a" in r[4] for r in plan("es", CL, es_up, {})))


class RelatedPublicOnly(unittest.TestCase):
    def test_scheduled_videos_are_never_listed_or_suggested(self):
        rows = plan("en", CL, UP, VIEWS, public={"M1", "V1", "B1", "D1"})  # S1 (most viewed) still scheduled
        follow = {r[0]: r[2] for r in rows}
        self.assertNotIn("S1", follow)
        self.assertNotIn("S1", follow.values())
        self.assertEqual(follow["V1"], "M1")


class RelatedPrefersLongTutorial(unittest.TestCase):
    def test_public_long_tutorial_in_the_cluster_comes_first(self):
        up = dict(UP, L1={"slug": "shop-guide", "item": "main", "title": "Every shop, explained", "uploaded": "x"})
        cl = dict(CL, shops=dict(CL["shops"], published_en=CL["shops"]["published_en"] + ["shop-guide"]))
        rows = {r[0]: (r[2], r[4]) for r in plan("en", cl, up, VIEWS)}
        self.assertEqual(rows["S1"][0], "L1")       # even though M1 has views: the tutorial's links are clickable
        self.assertIn("long tutorial", rows["S1"][1])
        self.assertEqual(rows["B1"][0], "M1")       # 'custom' has no tutorial -> best Short as before
        self.assertNotIn("L1", rows)                # a long video is never given a Related video row

    def test_scheduled_long_tutorial_is_not_suggested(self):
        up = dict(UP, L1={"slug": "shop-guide", "item": "main", "title": "Every shop, explained", "uploaded": "x"})
        cl = dict(CL, shops=dict(CL["shops"], published_en=CL["shops"]["published_en"] + ["shop-guide"]))
        rows = {r[0]: r[2] for r in plan("en", cl, up, VIEWS, public={"S1", "M1", "V1", "B1", "D1"})}
        self.assertEqual(rows["S1"], "M1")


class PinVideos(unittest.TestCase):
    PINS = [{"en": {"t": "Giant crab"}, "videos": ["crab", "guide"]},
            {"en": {"t": "Paul Walker's car"}, "videos": ["yt:P1", "guide"]},
            {"en": {"t": "Egg tower"}, "videos": ["guide"]},
            {"en": {"t": "No video"}}]
    UPS = {"en": {"C1": {"slug": "crab", "item": "short"}, "G1": {"slug": "guide", "item": "main"},
                  "P1": {"slug": "atm", "item": "tips"}, "H1": {"slug": "crab", "item": "short", "hidden": "x"}},
           "es": {"C2": {"slug": "crab", "item": "short"}}}

    def test_first_public_video_per_language(self):
        out = pin_videos(self.PINS, self.UPS, {"en": {"C1", "G1", "P1", "H1"}, "es": {"C2"}})
        self.assertEqual(out["giant-crab"], {"en": {"id": "C1", "long": False}, "es": {"id": "C2", "long": False}})
        self.assertEqual(out["paul-walkers-car"]["en"]["id"], "P1")   # yt: names one upload under another slug
        self.assertEqual(out["egg-tower"]["en"], {"id": "G1", "long": True})
        self.assertNotIn("es", out["egg-tower"])                     # no Spanish long guide
        self.assertNotIn("no-video", out)

    def test_scheduled_or_hidden_videos_are_never_linked(self):
        out = pin_videos(self.PINS, self.UPS, {"en": {"G1", "H1"}, "es": set()})
        self.assertEqual(out["giant-crab"]["en"]["id"], "G1")        # C1 scheduled, H1 hidden -> falls back to the guide
        self.assertNotIn("es", out.get("giant-crab", {}))


class OrderAndDestination(unittest.TestCase):
    def test_highest_views_first_and_no_snapshot_last(self):
        from studio.related import by_views
        rows = [("a", "", "", "", ""), ("b", "", "", "", ""), ("c", "", "", "", "")]
        self.assertEqual([r[0] for r in by_views(rows, {"a": 5, "c": 900})], ["c", "a", "b"])

    def test_leads_to_picks_the_language_guide(self):
        from studio.related import leads_to
        text = "x https://vicereplay.com/es/guias/robar-cajeros-gta-6/ y https://vicereplay.com/guides/gta-6-atm-robbery/ z"
        self.assertEqual(leads_to(text, "en"), "https://vicereplay.com/guides/gta-6-atm-robbery/")
        self.assertEqual(leads_to(text, "es"), "https://vicereplay.com/es/guias/robar-cajeros-gta-6/")
        self.assertEqual(leads_to("no link", "en"), "")

    def test_a_short_follow_up_has_no_clickable_destination(self):
        from studio.related import destination
        self.assertIn("aren't clickable", destination("s1", {"s1": {"item": "short", "slug": "x"}}, "en"))


class MarkDoneExplicitTarget(unittest.TestCase):
    """Dec 7 (OWNER-TODO #22): the stored suggestion was made while the long video was private, so `done <id>` recorded
    the wrong follow-up; `<id>=<follow>` records what the owner actually set, and a plain id still uses the suggestion."""
    def test_explicit_target_wins_and_plain_id_uses_the_suggestion(self):
        import json
        import tempfile
        from pathlib import Path
        from unittest import mock
        import studio.related as rel
        with tempfile.TemporaryDirectory() as tmp:
            st = Path(tmp) / "state.json"
            st.write_text(json.dumps({"done": {}, "todo": [{"lang": "en", "video": "A", "follow": "OLD"},
                                                           {"lang": "en", "video": "B", "follow": "G"}]}))
            with mock.patch.object(rel, "STATE", st), mock.patch.object(rel, "build", return_value=[]):
                rel.mark_done(["A=LONG", "B", "C=LONG"])
            done = json.loads(st.read_text())["done"]
        self.assertEqual(done, {"A": "LONG", "B": "G", "C": "LONG"})
