"""Owner Nov 30: the Dec 19 tracker promo was blocked because our own website screen recordings were read as stock
footage. First-party screen recordings (our recorders + a rights entry) count as original footage; every other kind
(licensed stock, official assets, third-party gameplay, unknown renderers) keeps the existing checks."""
import json
import unittest
from unittest import mock

from studio.vice import viewcheck as V

SEGS = [{"text": "Stop losing track of your GTA 6 discoveries."}, {"text": "Mark every location you've found."}]


def blockers(ep):
    b, _ = V.check_short(ep, "short", "Track your GTA 6 discoveries", SEGS)
    return b


class FirstPartyRecordings(unittest.TestCase):
    def test_site_recording_renderer_is_original_footage(self):
        ok, rid = V.first_party_footage({"renderer": "promo"})
        self.assertTrue(ok)
        self.assertEqual(rid, "vicereplay-site-recordings")
        b = blockers({"renderer": "promo", "format": "tutorial"})
        self.assertFalse([x for x in b if x.startswith(("footage:", "originality:"))], b)
        self.assertFalse([x for x in b if "still picture" in x], b)

    def test_without_the_renderer_the_old_checks_still_block(self):
        b = blockers({"format": "tutorial"})
        self.assertTrue(any(x.startswith("footage:") for x in b))
        self.assertTrue(any(x.startswith("originality:") for x in b))

    def test_unknown_renderer_is_not_trusted(self):
        self.assertFalse(V.first_party_footage({"renderer": "stock-montage"})[0])
        self.assertTrue(any(x.startswith("footage:") for x in blockers({"renderer": "stock-montage"})))

    def test_missing_or_blocked_rights_entry_turns_it_off(self):
        for reg in ({"entries": []}, {"entries": [{"id": "vicereplay-site-recordings", "status": "blocked"}]}):
            with mock.patch.object(V.Path, "read_text", return_value=json.dumps(reg)):
                self.assertFalse(V.first_party_footage({"renderer": "promo"})[0])


if __name__ == "__main__":
    unittest.main()
