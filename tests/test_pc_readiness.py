"""Owner Dec 23 (decision pc-coverage-dec23): the GTA 6 PC readiness record may never turn a report, an estimate, a
rumour or a legal notice's wording into an official PC fact, and every page and video it tracks must exist (else a PC
change would miss it)."""
import json
import re
import unittest
from pathlib import Path

from studio import patchwatch, site_stale, sources

ROOT = Path(__file__).resolve().parent.parent
REC = json.loads((ROOT / "content" / "learn" / "gta6-pc-readiness.json").read_text())
SITE_GUIDES = (ROOT / "tools" / "site_guides.py").read_text()
STATUSES = {"official", "official-legal-wording", "allegation", "reported", "estimate", "rumor"}
# Secondary outlets the plan read directly on Dec 23 (the citable links for reported and estimated statements)
SECONDARY = re.compile(r"(^|\.)(vice\.com|pcgamer\.com|gamesradar\.com|dexerto\.com)$")


def _registry(name):
    return {v.get("slug") for v in json.loads((ROOT / "content" / "learn" / name).read_text()).values()
            if isinstance(v, dict)}


class PCReadiness(unittest.TestCase):
    def test_no_pc_version_until_rockstar_or_take_two_says_so(self):
        self.assertEqual(REC["pc_version"], "not announced")

    def test_official_statements_are_direct_reads_on_official_hosts(self):
        official = [s for s in REC["statements"] if s["status"] == "official"]
        self.assertTrue(official)
        for s in official:
            self.assertTrue(s["read_directly"], s["key"])
            self.assertTrue(s["quote"], s["key"])
            self.assertRegex(s["read_on"], r"^\d{4}-\d{2}-\d{2}$")
            self.assertTrue(sources.OFFICIAL_HOSTS.search(sources.host(s["url"])), s["url"])

    def test_everything_else_is_labelled_and_says_how_to_word_it(self):
        keys = [s["key"] for s in REC["statements"]]
        self.assertEqual(len(keys), len(set(keys)))
        for s in REC["statements"]:
            self.assertIn(s["status"], STATUSES, s["key"])
            self.assertTrue(s.get("wording") or s["status"] == "official", s["key"])
            if s["status"] != "official":
                self.assertNotIn("read_directly", s, s["key"])  # never dressed up as an official read
        by = {s["key"]: s["status"] for s in REC["statements"]}
        self.assertEqual(by["takedown-notice-wording"], "official-legal-wording")  # never an announcement
        self.assertEqual(by["built-from-leaked-builds"], "allegation")
        self.assertEqual(by["gamesbeat-march-2027"], "reported")
        self.assertEqual(by["estimates-late-2027"], "estimate")
        self.assertEqual(by["steamdb-test-apps"], "rumor")

    def test_links_only_to_official_pages_and_the_outlets_read(self):
        urls = re.findall(r"https?://[^\s\"']+", json.dumps(REC))
        self.assertTrue(urls)
        for u in urls:
            h = sources.host(u)
            self.assertTrue(sources.OFFICIAL_HOSTS.search(h) or SECONDARY.search(h), u)  # never github.com notices

    def test_every_tracked_page_exists(self):
        self.assertTrue(REC["pages"])
        for p in REC["pages"]:
            src = p["source"]
            if "symbol" in p:
                self.assertEqual(src, "tools/site_guides.py")
                self.assertRegex(SITE_GUIDES, rf"(?m)^{re.escape(p['symbol'])} = ", p["symbol"])
            elif src.endswith(".json"):
                g = json.loads((ROOT / src).read_text())
                self.assertEqual(g.get("slug"), p["slug"], src)
                self.assertEqual(src, f"site/guides/{p['slug']}.json")
            else:
                self.assertEqual(src, "tools/site_guides.py", p)
                self.assertRegex(SITE_GUIDES, rf'(?m)^guide\("{re.escape(p["slug"])}",', p["slug"])
            if "symbol" not in p:
                want = f"/guides/{p['slug']}/" if p["lang"] == "en" else f"/es/guias/{p['slug']}/"
                self.assertEqual(p["page"], want)

    def test_every_json_guide_that_states_the_platform_list_next_to_pc_is_tracked(self):
        """Dec 23 review: the deals, ofertas and trucos pages say "only on PS5 and Xbox Series X|S" next to "PC" but were
        not tracked, so a PC change would have skipped them. A new page like that must be added to `pages`."""
        tracked = {p.get("slug") for p in REC["pages"]}
        plat = re.compile(r"(?:PS5|PlayStation 5) (?:and|y|&|or|o) Xbox Series X\|S", re.I)
        missing = []
        for f in sorted((ROOT / "site" / "guides").glob("*.json")):
            g = json.loads(f.read_text())
            text = re.sub(r"<[^>]+>", " ", json.dumps(g, ensure_ascii=False))
            near_pc = any(re.search(r"\bPC\b", text[max(0, m.start() - 250):m.end() + 250]) for m in plat.finditer(text))
            if near_pc and g.get("slug", f.stem) not in tracked:
                missing.append(f.name)
        self.assertEqual(missing, [], "add these pages to content/learn/gta6-pc-readiness.json 'pages'")

    def test_status_page_limits_match_site_stale(self):
        limits = {p["slug"]: p["max_age_days"] for p in REC["pages"] if "max_age_days" in p}
        self.assertEqual(limits, {k: v[1] for k, v in site_stale.STATUS_PAGES.items()})
        for p in REC["pages"]:
            if p.get("slug") in site_stale.STATUS_PAGES:
                self.assertEqual(p["page"], site_stale.STATUS_PAGES[p["slug"]][0])

    def test_every_tracked_episode_exists_and_public_ones_were_uploaded(self):
        en, es = _registry("uploads.json"), _registry("uploads-es.json")
        self.assertTrue(REC["episodes"])
        for e in REC["episodes"]:
            self.assertTrue((ROOT / "episodes" / f"{e['slug']}.json").exists(), e["slug"])
            self.assertIn(e["lang"], {"en", "es", "en+es"})
            if e["public"]:
                if "en" in e["lang"].split("+"):
                    self.assertIn(e["slug"], en, e["slug"])
                if "es" in e["lang"].split("+"):
                    self.assertIn(e["slug"], es, e["slug"])
        tracked = {e["slug"] for e in REC["episodes"]}
        for e in REC.get("planned_episodes") or []:
            self.assertNotIn(e["slug"], tracked)

    def test_monitor_reads_what_patchwatch_reads(self):
        self.assertEqual(REC["monitor"]["reads"], [patchwatch.ROCKSTAR_VI, patchwatch.XBOX_STORE])
        self.assertTrue((ROOT / patchwatch.PC_READINESS).exists())
        self.assertIn('"GTA 6" PC', patchwatch.QUERIES)

    def test_no_site_file_uses_the_internal_record(self):
        for p in (ROOT / "site").rglob("*.json"):
            self.assertNotIn("gta6-pc-readiness", p.read_text(errors="ignore"), p)


if __name__ == "__main__":
    unittest.main()
