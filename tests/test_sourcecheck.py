"""Owner Dec 1 (research hosts allowed): evidence counts as read directly only when the quote is on the fetched page."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import sourcecheck, sources


class Quotes(unittest.TestCase):
    def test_normalized_match_handles_case_curly_quotes_dashes_and_spacing(self):
        page = "Rockstar’s gone and posted a  mega big resolution version — of the full map."
        self.assertTrue(sourcecheck.has_quote(page, "rockstar's gone and posted a mega big resolution version - of the full map"))

    def test_ellipsis_fragments_must_appear_in_order(self):
        page = "The fox lives near Howe Dairy. Later, Bret texts you a clue about it."
        self.assertTrue(sourcecheck.has_quote(page, "The fox lives near Howe Dairy ... Bret texts you a clue"))
        self.assertFalse(sourcecheck.has_quote(page, "Bret texts you a clue ... The fox lives near Howe Dairy"))

    def test_invented_or_too_short_quotes_fail(self):
        self.assertFalse(sourcecheck.has_quote("It pays $8,600.", "It pays $15,000 to hunters"))
        self.assertFalse(sourcecheck.has_quote("1 jugador", "1 jugador"))  # too short to prove anything

    def test_bot_check_pages_are_not_readable(self):
        self.assertEqual(sourcecheck.classify(403, "<html>Just a moment... cloudflare</html>"), "bot-protected")
        self.assertEqual(sourcecheck.classify(0, "", 56), "proxy-refused")
        self.assertEqual(sourcecheck.classify(200, "x" * 2000), "readable")


class Enforcement(unittest.TestCase):
    def claim(self, **ev):
        e = {"url": "https://www.powerpyx.com/a", "type": "guide", "checked": "direct", "accessed": "2026-12-01"}
        e.update(ev)
        f = dict(e, url="https://www.pcgamer.com/b")
        return {"claim": "x", "material": True, "kind": "game", "evidence": [e, f]}

    def test_a_typed_direct_without_a_verified_quote_does_not_count(self):
        status, _, probs = sources.verdict(self.claim())
        self.assertEqual(status, "unverified", probs)

    def test_verified_quotes_count_as_direct_reads(self):
        status, _, _ = sources.verdict(self.claim(quote_verified={"at": "2026-12-01", "sha": "abc"}))
        self.assertEqual(status, "confirmed")

    def test_older_direct_records_keep_their_status(self):
        status, _, _ = sources.verdict(self.claim(accessed="2026-11-28"))
        self.assertEqual(status, "confirmed")

    def test_apply_writes_direct_only_when_found(self):
        root = Path(tempfile.mkdtemp())
        (root / "episodes").mkdir()
        ep = {"claims": [{"claim": "c", "evidence": [
            {"url": "https://a.example/1", "checked": "search-summary", "quote": "the fox appears after the clue text"},
            {"url": "https://b.example/2", "checked": "search-summary", "quote": "this sentence is not on the page"}]}]}
        (root / "episodes" / "s.json").write_text(json.dumps(ep))
        page = "Guide: the fox appears after the clue text from Bret."
        with mock.patch.object(sourcecheck, "page_text", return_value=({"status": "readable", "sha": "h"}, page)):
            rows = sourcecheck.verify_episode("s", apply=True, root=root)
        got = json.loads((root / "episodes" / "s.json").read_text())["claims"][0]["evidence"]
        self.assertEqual([r["found"] for r in rows], [True, False])
        self.assertEqual(got[0]["checked"], "direct")
        self.assertTrue(got[0]["quote_verified"])
        self.assertEqual(got[1]["checked"], "search-summary")
        self.assertIs(got[1]["quote_verified"], False)


if __name__ == "__main__":
    unittest.main()


class AuditOverride(unittest.TestCase):
    """Dec 1: an audit's evidence mixes supporting and contradicting quotes; its verdict can only tighten the status."""

    def base(self, verdict, kind="game"):
        ev = [{"url": f"https://{h}/x", "type": "guide", "checked": "direct", "accessed": "2026-11-30", "supports": "s"}
              for h in ("www.powerpyx.com", "www.pcgamer.com", "game8.co")]
        return {"claim": "c", "kind": kind, "evidence": ev, "audit": {"verdict": verdict}}

    def test_contradicted_and_conflicting_hold(self):
        for v in ("contradicted", "conflicting"):
            self.assertEqual(sources.verdict(self.base(v))[0], "conflicting")

    def test_single_source_gameplay_claim_is_held(self):
        self.assertEqual(sources.verdict(self.base("single-source"))[0], "unverified")
        self.assertEqual(sources.verdict(self.base("single-source", kind="reporting"))[0], "reported")

    def test_verified_audit_changes_nothing(self):
        self.assertEqual(sources.verdict(self.base("verified"))[0], "confirmed")


class SemanticSupportGate(unittest.TestCase):
    """Owner Dec 1 phase 2: quotation matching is not proof of semantic accuracy."""
    def ev(self, url, support):
        return {"url": url, "type": "guide", "checked": "direct", "accessed": "2026-12-01", "quote": "q" * 20,
                "quote_verified": {"at": "2026-12-01", "sha": "x"}, "support": support}

    def test_partial_quote_is_not_inspected_evidence(self):
        from studio import sources
        self.assertFalse(sources._seen(self.ev("https://www.powerpyx.com/a", "partial")))
        self.assertTrue(sources._seen(self.ev("https://www.powerpyx.com/a", "explicit")))

    def test_contradicting_quote_makes_claim_conflicting(self):
        from studio import sources
        c = {"claim": "X is in Salton", "kind": "game", "evidence": [self.ev("https://www.powerpyx.com/a", "explicit"),
                                                                     self.ev("https://www.powerpyx.com/b", "contradicts")]}
        self.assertEqual(sources.verdict(c)[0], "conflicting")


class AccessWww(unittest.TestCase):
    """Dec 8: a bare domain refused by the proxy is retried as www. before it is recorded as refused."""
    def run_access(self, answers):
        calls = []
        def fake(url, timeout=25):
            calls.append(url)
            return answers[url]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sourcecheck, "ACCESS", Path(d) / "a.json"):
            cur = sourcecheck.access(list({u.split("/")[2] for u in answers if "www." not in u} or answers), fetch=fake)
        return cur, calls

    def test_bare_domain_refused_but_www_readable_is_readable_via_www(self):
        cur, calls = self.run_access({"https://example.com/": (0, "", 56),
                                      "https://www.example.com/": (200, "x" * 2000, 0)})
        self.assertEqual(cur["hosts"]["example.com"]["status"], "readable")
        self.assertEqual(cur["hosts"]["example.com"]["via"], "www.example.com")
        self.assertEqual(calls, ["https://example.com/", "https://www.example.com/"])

    def test_both_refused_stays_refused_without_via(self):
        cur, _ = self.run_access({"https://example.com/": (0, "", 56), "https://www.example.com/": (0, "", 56)})
        self.assertEqual(cur["hosts"]["example.com"]["status"], "proxy-refused")
        self.assertNotIn("via", cur["hosts"]["example.com"])

    def test_readable_bare_domain_is_not_retried(self):
        cur, calls = self.run_access({"https://example.com/": (200, "x" * 2000, 0)})
        self.assertEqual(cur["hosts"]["example.com"]["status"], "readable")
        self.assertEqual(calls, ["https://example.com/"])


class FailedQuoteCheck(unittest.TestCase):
    """Dec 20 (lesson L-missing-quote-counted-dec20): evidence copied from an audit carries no "accessed" date; when
    studio.sourcecheck then fails to find its quote (quote_verified False) it must stop counting as inspected."""
    def ev(self, url, verified, accessed=None):
        e = {"url": url, "type": "guide", "checked": "direct", "quote": "q" * 20, "support": "explicit",
             "supports": "q" * 20, "quote_verified": verified}
        if accessed:
            e["accessed"] = accessed
        return e

    def test_failed_check_never_counts(self):
        self.assertFalse(sources._seen(self.ev("https://www.gtabase.com/a", False)))
        self.assertFalse(sources._seen(self.ev("https://www.gtabase.com/a", False, accessed="2026-11-28")))
        self.assertTrue(sources._seen(self.ev("https://www.gtabase.com/a", {"at": "2026-12-20", "sha": "x"})))

    def test_claim_with_one_found_quote_is_not_confirmed(self):
        c = {"claim": "There are 9 gyms", "kind": "instruction", "wording": "fact",
             "evidence": [self.ev("https://www.powerpyx.com/a", {"at": "2026-12-20", "sha": "x"}, "2026-12-20"),
                          self.ev("https://www.gtabase.com/b", False)]}
        self.assertNotEqual(sources.verdict(c)[0], "confirmed")


class HonestReadDates(unittest.TestCase):
    """Dec 22 (audit F3): a re-check against the local copy of a page was stamped "read today"; `episode --refresh`
    never reached verify_episode; a typed factcheck stamp could stand in for re-reading the pages."""
    URL = "https://www.powerpyx.com/a"
    QUOTE = "the fox appears after the clue text"

    def episode(self, **ev):
        root = Path(tempfile.mkdtemp())
        (root / "episodes").mkdir()
        e = {"url": self.URL, "type": "guide", "checked": "search-summary", "quote": self.QUOTE, **ev}
        (root / "episodes" / "s.json").write_text(json.dumps({"slug": "s", "claims": [{"claim": "c", "evidence": [e]}]}))
        return root

    def test_a_cached_page_is_recorded_with_the_day_it_was_fetched(self):
        root = self.episode()
        rec = {"status": "readable", "sha": "h", "at": "2026-12-20T15:00:00Z"}
        with mock.patch.object(sourcecheck, "page_text", return_value=(rec, "Guide: " + self.QUOTE + ".")):
            rows = sourcecheck.verify_episode("s", apply=True, root=root)
        e = json.loads((root / "episodes" / "s.json").read_text())["claims"][0]["evidence"][0]
        self.assertEqual(rows[0]["read"], "2026-12-20")
        self.assertEqual(e["accessed"], "2026-12-20")
        self.assertEqual(e["quote_verified"], {"at": "2026-12-20", "sha": "h", "fetched": "2026-12-20T15:00:00Z"})

    def test_episode_refresh_reaches_the_pages(self):
        for argv, refresh in ((["episode", "s", "--refresh", "--apply"], True), (["episode", "s", "--apply"], False)):
            with mock.patch.object(sourcecheck, "verify_episode", return_value=[]) as v:
                sourcecheck.main(argv)
            v.assert_called_once_with("s", apply=True, refresh=refresh)

    def cache(self, at):
        d = Path(tempfile.mkdtemp())
        patch = mock.patch.object(sourcecheck, "CACHE", d)
        patch.start()
        self.addCleanup(patch.stop)
        sourcecheck._cache_path(self.URL).with_suffix(".json").write_text(json.dumps({"url": self.URL, "at": at}))

    def ep(self, qv):
        return {"slug": "s", "claims": [{"claim": "c", "evidence": [{"url": self.URL, "quote": self.QUOTE,
                                                                       "quote_verified": qv}]}]}

    def test_stale_reads_for_the_two_day_rule(self):
        self.cache("2026-12-20T15:00:00Z")
        # an old-style stamp "today" from the local copy: the copy's fetch day counts
        self.assertTrue(sourcecheck.stale_reads(self.ep({"at": "2026-12-22", "sha": "h"}), "2026-12-23"))
        self.assertEqual(sourcecheck.stale_reads(self.ep({"at": "2026-12-22", "sha": "h"}), "2026-12-22"), [])
        # a stamp with its fetch time is trusted on any machine (e.g. the GitHub fallback read the page)
        fresh = {"at": "2026-12-22", "sha": "h", "fetched": "2026-12-22T14:00:00Z"}
        self.assertEqual(sourcecheck.stale_reads(self.ep(fresh), "2026-12-24"), [])
        self.assertTrue(sourcecheck.stale_reads(self.ep(fresh), "2026-12-25"))
        # never machine-checked = not re-read; not found = already not counted as a source
        self.assertIn("never machine-checked", sourcecheck.stale_reads(self.ep(None), "2026-12-23")[0])
        self.assertIn("--refresh --apply", sourcecheck.stale_reads(self.ep(None), "2026-12-23")[0])
        self.assertEqual(sourcecheck.stale_reads(self.ep(False), "2026-12-23"), [])

    def test_stale_claims_needs_two_fresh_quotes_per_claim_not_every_page(self):
        def ev(url, fetched):
            qv = {"at": fetched[:10], "sha": "h", "fetched": fetched} if fetched else None
            return {"url": url, "quote": self.QUOTE, "quote_verified": qv}
        fresh, old = "2026-12-28T09:00:00Z", "2026-12-20T09:00:00Z"
        three = {"claims": [{"claim": "c", "evidence": [ev("https://a.com/1", fresh), ev("https://b.com/1", fresh),
                                                        ev("https://c.com/1", old)]}]}
        self.assertEqual(sourcecheck.stale_claims(three, "2026-12-29"), [])  # one site down at night is fine
        one_fresh = {"claims": [{"claim": "c", "evidence": [ev("https://a.com/1", fresh), ev("https://b.com/1", old)]}]}
        msg = sourcecheck.stale_claims(one_fresh, "2026-12-29")
        self.assertEqual(len(msg), 1)
        self.assertIn("1 of 2 quoted pages", msg[0])
        single = {"claims": [{"claim": "c", "evidence": [ev("https://a.com/1", old)]}]}
        self.assertTrue(sourcecheck.stale_claims(single, "2026-12-29"))
        never = {"claims": [{"claim": "c", "evidence": [ev("https://a.com/1", None), ev("https://b.com/1", None)]}]}
        self.assertTrue(sourcecheck.stale_claims(never, "2026-12-29"))
        # a claim with no usable quote is studio.sources' to refuse, not this check's
        refused = {"claims": [{"claim": "c", "evidence": [{"url": "https://a.com/1", "quote": "q",
                                                           "quote_verified": False}]}]}
        self.assertEqual(sourcecheck.stale_claims(refused, "2026-12-29"), [])

    def test_reread_records_found_quotes_and_never_downgrades_the_rest(self):
        root = Path(tempfile.mkdtemp())
        (root / "episodes").mkdir()
        old = {"at": "2026-12-20", "sha": "h0", "fetched": "2026-12-20T09:00:00Z"}
        ep = {"slug": "s", "claims": [{"claim": "c", "evidence": [
            {"url": "https://a.com/1", "quote": self.QUOTE, "checked": "direct", "accessed": "2026-12-20",
             "quote_verified": dict(old)},
            {"url": "https://b.com/1", "quote": self.QUOTE, "checked": "direct", "accessed": "2026-12-20",
             "quote_verified": dict(old)}]}]}
        (root / "episodes" / "s.json").write_text(json.dumps(ep))

        def page(url, refresh=False):
            self.assertTrue(refresh)
            if "a.com" in url:
                return {"status": "readable", "sha": "h1", "at": "2026-12-27T08:45:00Z"}, "x " + self.QUOTE + " y"
            return {"status": "error"}, ""  # b.com is down tonight
        with mock.patch.object(sourcecheck, "page_text", side_effect=page):
            self.assertEqual(sourcecheck.reread("s", root=root), (1, 2))
        a, b = json.loads((root / "episodes" / "s.json").read_text())["claims"][0]["evidence"]
        self.assertEqual(a["quote_verified"]["fetched"], "2026-12-27T08:45:00Z")
        self.assertEqual(b["quote_verified"], old)  # untouched, not False
        self.assertEqual(b["checked"], "direct")


class EasternTime(unittest.TestCase):
    """Dec 22 (audit OPS-8): a fixed UTC-5 offset gives the previous day between 00:00 and 01:00 EDT from Mar 8, 2027."""

    def test_today_and_read_day_follow_daylight_saving(self):
        import datetime as dt
        utc = dt.timezone.utc
        self.assertEqual(sourcecheck.today(dt.datetime(2027, 3, 15, 4, 30, tzinfo=utc)), "2027-03-15")  # 00:30 EDT
        self.assertEqual(sourcecheck.today(dt.datetime(2026, 12, 22, 4, 30, tzinfo=utc)), "2026-12-21")  # 23:30 EST
        self.assertEqual(sourcecheck.read_day({"at": "2027-03-15T04:30:00Z"}), "2027-03-15")
