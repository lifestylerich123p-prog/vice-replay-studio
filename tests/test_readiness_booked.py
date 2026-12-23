"""studio.readiness booked(): every language slot is checked (Dec 23, upgrade scan round 2 GH-5)."""
import datetime as dt
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import readiness


def _day(n):
    return (dt.datetime.now(readiness.ET) + dt.timedelta(days=n)).strftime("%Y-%m-%d")


class BookedEveryLanguageTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.learn = self.tmp / "content" / "learn"
        self.learn.mkdir(parents=True)

    def _write(self, items, ups=None, upes=None, reviews=None):
        (self.learn / "approved_queue.json").write_text(json.dumps({"items": items}))
        (self.learn / "uploads.json").write_text(json.dumps(ups or {}))
        (self.learn / "uploads-es.json").write_text(json.dumps(upes or {}))
        if reviews is not None:
            (self.learn / "longform-reviews.json").write_text(json.dumps(reviews))

    def _rows(self):
        with mock.patch.object(readiness, "LEARN", self.learn), mock.patch.object(readiness, "ROOT", self.tmp):
            return readiness.booked()

    def test_spanish_slot_of_an_item_with_an_english_slot_is_listed(self):
        self._write([{"slug": "gta6-x", "item": "short", "en": [_day(1), "8:00 AM"], "es": [_day(2), "12:30 PM"]}])
        rows = self._rows()
        self.assertEqual([(r[1], r[3], r[4].name) for r in rows],
                         [("gta6-x", "en", "gta6-x-short.mp4"), ("gta6-x", "es", "gta6-x-short-es.mp4")])

    def test_english_already_uploaded_still_checks_the_spanish_slot(self):
        self._write([{"slug": "gta6-x", "item": "short", "en": [_day(1), "8:00 AM"], "es": [_day(2), "12:30 PM"]}],
                    ups={"a": {"slug": "gta6-x", "item": "short"}})
        rows = self._rows()
        self.assertEqual([(r[3], r[4].name) for r in rows], [("es", "gta6-x-short-es.mp4")])
        with mock.patch.object(readiness, "LEARN", self.learn), mock.patch.object(readiness, "ROOT", self.tmp):
            self.assertEqual([p[3:] for p in readiness.problems()], [("es", "not rendered")])

    def test_es_only_item_has_no_english_row(self):
        self._write([{"slug": "gta6-y-es", "item": "short", "es_only": True, "es": [_day(1), "7:00 PM"]}])
        self.assertEqual([r[3] for r in self._rows()], ["es"])

    def test_long_video_must_be_the_reviewed_file(self):
        out = self.tmp / "output" / "gta6-guide"
        out.mkdir(parents=True)
        video = out / "gta6-guide.mp4"
        video.write_bytes(b"render-a")
        good = hashlib.sha256(b"render-a").hexdigest()
        with mock.patch.object(readiness, "LEARN", self.learn), mock.patch.object(readiness, "check", return_value=""):
            (self.learn / "longform-reviews.json").write_text(json.dumps({"gta6-guide": {"video_sha256": good}}))
            self.assertEqual(readiness.check_row("gta6-guide", "main", video), "")
            (self.learn / "longform-reviews.json").write_text(json.dumps({"gta6-guide": {"video_sha256": "f" * 64}}))
            self.assertIn("not the reviewed file", readiness.check_row("gta6-guide", "main", video))
            (self.learn / "longform-reviews.json").write_text(json.dumps({}))
            self.assertIn("no independent long-form review", readiness.check_row("gta6-guide", "main", video))
            self.assertEqual(readiness.check_row("gta6-short", "short", video), "")


if __name__ == "__main__":
    unittest.main()
