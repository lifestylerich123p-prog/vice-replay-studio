"""Owner Dec 1: site-ownership verification tags (Impact) stay in the homepage <head> through every build."""
import json
import tempfile
import unittest
from pathlib import Path

from studio import sitecheck

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "site" / "site-verification.json").read_text())


class VerificationTags(unittest.TestCase):
    def test_owner_tag_is_configured_exactly(self):
        tags = [t["tag"] for t in CFG["homepage_meta"]]
        self.assertIn("<meta name='impact-site-verification' value='ffda7e60-59c9-4388-8f9e-6f8818f8a615'>", tags)
        self.assertIn("<meta name='impact-site-verification' value='804e4303-f71b-40b3-be0e-724b2c608ae2'>", tags)  # kept

    def test_missing_tag_or_tag_outside_head_is_a_problem(self):
        tag = CFG["homepage_meta"][-1]["tag"]
        good = "<html><head><meta charset=\"utf-8\">" + "".join(t["tag"] for t in CFG["homepage_meta"]) + "</head><body></body></html>"
        self.assertEqual(sitecheck.verification_problems(good), [])
        self.assertTrue(sitecheck.verification_problems(good.replace(tag, "")))
        body_only = good.replace(tag, "").replace("<body>", "<body>" + tag)
        self.assertTrue(sitecheck.verification_problems(body_only))


if __name__ == "__main__":
    unittest.main()
