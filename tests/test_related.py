import unittest

from studio.related import clusters_by_slug, plan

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
