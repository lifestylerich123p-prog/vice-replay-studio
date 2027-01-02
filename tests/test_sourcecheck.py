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


class NewerProofStays(unittest.TestCase):
    """Dec 25: `howto fill` ran --apply against older page copies and moved read dates backwards on booked Shorts."""
    PAGE = "The hidden garage sits behind the old Belville station and opens at night."
    QUOTE = "The hidden garage sits behind the old Belville station"

    def run_with(self, evidence, fetched, page=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "episodes").mkdir()
            f = root / "episodes" / "x.json"
            f.write_text(json.dumps({"claims": [{"claim": "c", "evidence": [evidence]}]}))
            rec = {"status": "readable", "sha": "old", "at": fetched}
            with mock.patch.object(sourcecheck, "page_text", return_value=(rec, page or self.PAGE)):
                sourcecheck.verify_episode("x", apply=True, root=root)
            return json.loads(f.read_text())["claims"][0]["evidence"][0]

    def stamped(self, **over):
        e = {"url": "https://www.powerpyx.com/a", "quote": self.QUOTE, "checked": "direct", "accessed": "2026-12-25",
             "quote_verified": {"at": "2026-12-25", "sha": "new", "q": sourcecheck.quote_id(self.QUOTE),
                                "fetched": "2026-12-25T10:00:00Z"}}
        e.update(over)
        return e

    def test_an_older_page_copy_never_moves_the_read_date_back(self):
        e = self.run_with(self.stamped(), "2026-12-22T10:00:00Z")
        self.assertEqual((e["accessed"], e["quote_verified"]["at"], e["quote_verified"]["sha"]),
                         ("2026-12-25", "2026-12-25", "new"))

    def test_same_day_older_copy_keeps_the_later_fetch(self):
        e = self.run_with(self.stamped(), "2026-12-25T08:00:00Z")
        self.assertEqual(e["quote_verified"]["fetched"], "2026-12-25T10:00:00Z")

    def test_a_newer_copy_is_stamped_as_before(self):
        e = self.run_with(self.stamped(), "2026-12-26T15:00:00Z")
        self.assertEqual((e["accessed"], e["quote_verified"]["sha"]), ("2026-12-26", "old"))

    def test_an_edited_quote_or_a_stamp_without_its_id_is_stamped_from_the_copy_read(self):
        edited = self.stamped(quote="old Belville station and opens at night")
        self.assertEqual(self.run_with(edited, "2026-12-22T15:00:00Z")["accessed"], "2026-12-22")
        legacy = self.stamped()
        del legacy["quote_verified"]["q"]
        self.assertEqual(self.run_with(legacy, "2026-12-22T15:00:00Z")["accessed"], "2026-12-22")

    def test_a_quote_missing_from_the_copy_is_still_downgraded(self):
        e = self.run_with(self.stamped(), "2026-12-22T15:00:00Z", page="Nothing about that place here at all, sorry.")
        self.assertIs(e["quote_verified"], False)


class SteamHelpPages(unittest.TestCase):
    """Dec 25: Steam's articles sit in a data block, so the page read as menus only and no quote could be found."""
    def page(self, store):
        import html
        return ("<html><body><p>Steam Support</p><div data-userinfo=\"[]\" data-faqstore=\""
                + html.escape(store, quote=True) + "\"></div></body></html>")

    def test_the_article_text_is_read_without_its_tags(self):
        store = json.dumps({"faqs": {"1": {"title": "Moving games", "content": "[list] [*]Select the [i]Installed Files[/i]"
                                           " tab [*]Click [url=https://x.y/z]Move Install Folder...[/url][/list]"}}})
        txt = sourcecheck.text_of(self.page(store))
        self.assertTrue(sourcecheck.has_quote(txt, "Select the Installed Files tab Click Move Install Folder..."), txt)
        self.assertNotIn("[", txt)

    def test_a_broken_block_or_another_page_changes_nothing(self):
        self.assertEqual(sourcecheck.text_of(self.page("not json")), "Steam Support")
        self.assertEqual(sourcecheck.steam_faq("<html><body>Hello [there]</body></html>"), "")


class AccessListSurvivesTwoWriters(unittest.TestCase):
    """Jan 1 2027: two agents saving at once emptied the host list."""

    def test_saving_keeps_every_other_host(self):
        import threading
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sourcecheck, "ACCESS", Path(d) / "a.json"):
            sourcecheck.save_access({"old.example": {"status": "readable"}}, "note")
            ts = [threading.Thread(target=sourcecheck.save_access, args=({f"h{i}.example": {"status": "readable"}},)) for i in range(20)]
            [t.start() for t in ts], [t.join() for t in ts]
            got = json.loads((Path(d) / "a.json").read_text())
            self.assertEqual((len(got["hosts"]), got["_note"]), (21, "note"))

    def test_an_unreadable_list_is_never_replaced(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sourcecheck, "ACCESS", Path(d) / "a.json"):
            (Path(d) / "a.json").write_text('{"hosts": {"old')
            with self.assertRaises(ValueError):
                sourcecheck.save_access({"new.example": {}})
            self.assertEqual((Path(d) / "a.json").read_text(), '{"hosts": {"old')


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
        self.assertEqual(e["quote_verified"], {"at": "2026-12-20", "sha": "h", "fetched": "2026-12-20T15:00:00Z",
                                               "q": sourcecheck.quote_id(e["quote"])})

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


class ChallengePages(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 F3-classify-202): Game8 answered GitHub's runner with 202 challenge pages. A 202,
    a 204, or a 2xx page whose text is empty or tiny is not 'readable' (it is reported as blocked, not as a page read
    without the quote), and it never replaces a good cached copy."""
    WAF = ("<html><head><title>Human verification</title><script>" + "a" * 900 + "</script></head>"
           "<body><noscript>JavaScript is required</noscript></body></html>")

    def test_classify(self):
        self.assertEqual(sourcecheck.classify(202, "x" * 2000), "bot-protected")
        self.assertEqual(sourcecheck.classify(202, self.WAF), "bot-protected")
        self.assertEqual(sourcecheck.classify(202, "x" * 100), "bot-protected")
        self.assertNotEqual(sourcecheck.classify(204, "x" * 600), "readable")
        self.assertEqual(sourcecheck.classify(203, "x" * 600), "readable")
        self.assertEqual(sourcecheck.classify(200, "x" * 2000), "readable")
        self.assertEqual(sourcecheck.classify(200, "x" * 100), "error-200")

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        for name, value in (("ROOT", self.root), ("CACHE", self.root / "output" / "source-cache"),
                            ("READS", self.root / "reads.jsonl")):
            p = mock.patch.object(sourcecheck, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.url = "https://game8.co/games/GTA-6/archives/1"

    def test_an_empty_2xx_page_never_replaces_the_good_cached_copy(self):
        good = "<html><body><p>" + "The fox appears after the clue text from Bret. " * 20 + "</p></body></html>"
        with mock.patch.object(sourcecheck, "fetch_raw", return_value=(200, good, 0)):
            rec = sourcecheck.fetch(self.url, refresh=True)
        self.assertEqual(rec["status"], "readable")
        cached = sourcecheck._cache_path(self.url)
        before = cached.read_text()
        with mock.patch.object(sourcecheck, "fetch_raw", return_value=(200, self.WAF, 0)):
            rec = sourcecheck.fetch(self.url, refresh=True)
        self.assertEqual(rec["status"], "empty-page")
        self.assertEqual(rec["title"], "Human verification")
        for k in ("chars", "sha", "path"):
            self.assertNotIn(k, rec)
        self.assertEqual(cached.read_text(), before)  # the good copy stays
        with mock.patch.object(sourcecheck, "fetch_raw", side_effect=AssertionError("no network")):
            rec2, txt = sourcecheck.page_text(self.url)   # never served as current text
        self.assertEqual((rec2["status"], txt), ("empty-page", ""))
        log = [json.loads(x) for x in (self.root / "reads.jsonl").read_text().splitlines()]
        self.assertEqual([x["status"] for x in log], ["readable", "empty-page"])

    def test_a_202_is_blocked_and_writes_no_text(self):
        with mock.patch.object(sourcecheck, "fetch_raw", return_value=(202, "x" * 5000, 0)):
            rec = sourcecheck.fetch(self.url, refresh=True)
        self.assertEqual(rec["status"], "bot-protected")
        self.assertFalse(sourcecheck._cache_path(self.url).exists())


class OneReadPerUrl(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 F6-one-read-per-url): a page quoted N times is read once per verify call, with the
    same found flags and the same recorded result as before."""

    def test_one_read_per_url_per_call(self):
        root = Path(tempfile.mkdtemp())
        (root / "episodes").mkdir()
        q1, q2, q3 = "the fox appears after the clue text", "Bret texts you a clue about it", "this is not on the page"
        ev = lambda url, q: {"url": url, "checked": "search-summary", "quote": q}  # noqa: E731
        ep = {"slug": "s", "claims": [{"claim": "a", "evidence": [ev("https://a.example/1", q1), ev("https://b.example/2", q1)]},
                                      {"claim": "b", "evidence": [ev("https://a.example/1", q2), ev("https://a.example/1", q3)]}]}
        (root / "episodes" / "s.json").write_text(json.dumps(ep))
        page = "Guide: the fox appears after the clue text. Later, Bret texts you a clue about it."
        calls = []

        def pt(url, refresh=False):
            calls.append((url, refresh))
            return {"status": "readable", "sha": "h", "at": "2026-12-23T08:00:00Z"}, page
        for refresh in (True, False):
            calls.clear()
            with mock.patch.object(sourcecheck, "page_text", side_effect=pt):
                rows = sourcecheck.verify_episode("s", apply=True, root=root, refresh=refresh)
            self.assertEqual(calls, [("https://a.example/1", refresh), ("https://b.example/2", refresh)])
            self.assertEqual([r["found"] for r in rows], [True, True, True, False])
        got = json.loads((root / "episodes" / "s.json").read_text())["claims"]
        self.assertEqual(got[1]["evidence"][0]["quote_verified"]["fetched"], "2026-12-23T08:00:00Z")
        self.assertIs(got[1]["evidence"][1]["quote_verified"], False)
        # a second call reads the page again (nothing is kept between calls)
        with mock.patch.object(sourcecheck, "page_text", side_effect=pt):
            sourcecheck.verify_episode("s", root=root, refresh=True)
        self.assertEqual(len(calls), 4)


class BackupLine(unittest.TestCase):
    """Dec 23 (upgrade scan round 2 F5-production-backup-signal): an informational line about the quotes the GitHub
    backup could not re-read in its rehearsals. Missing data = "unknown", never "0"; an untested host is never OK."""

    def ep(self, *urls):
        return {"slug": "s", "claims": [{"claim": "c", "evidence": [{"url": u, "quote": "q" * 20} for u in urls]},
                                        {"claim": "d", "evidence": [{"url": "https://nq.example/x"}]}]}

    def access(self, hosts):
        d = Path(tempfile.mkdtemp()) / "backup-access.json"
        d.write_text(json.dumps({"hosts": hosts}))
        return d

    def test_missing_file_is_unknown_never_zero(self):
        line = sourcecheck.backup_line(self.ep("https://game8.co/a"), path=Path(tempfile.mkdtemp()) / "none.json")
        self.assertTrue(line.startswith("backup: unknown whether the GitHub backup could re-read this Short's 1 quote"))
        self.assertNotIn(" 0 ", line)
        bad = self.access({})
        bad.write_text("{not json")
        self.assertIn("unknown", sourcecheck.backup_line(self.ep("https://game8.co/a"), path=bad))
        self.assertIsNone(sourcecheck.backup_line({"claims": [{"claim": "c", "evidence": [{"url": "https://x/1"}]}]}))

    def test_blocked_partial_untested_and_readable_hosts(self):
        path = self.access({
            "game8.co": {"status": "blocked", "pages": "0/5", "statuses": {"error-202": 14}, "tested": "2026-12-23"},
            "www.gtabase.com": {"status": "readable", "pages": "3/3", "statuses": {"readable": 3}, "tested": "2026-12-23"},
            "kotaku.com": {"status": "unreadable", "pages": None, "statuses": {"bot-protected": None},
                           "tested": "2026-12-20"},
            "www.powerpyx.com": {"status": "partial", "pages": "2/3", "statuses": {"readable": 2, "error-28": 1},
                                 "tested": "2026-12-23"}})
        ep = self.ep("https://game8.co/a", "https://game8.co/b", "https://www.gtabase.com/c", "https://kotaku.com/d",
                     "https://www.powerpyx.com/e", "https://www.shacknews.com/f")
        line = sourcecheck.backup_line(ep, path=path)
        self.assertTrue(line.startswith("backup: if the GitHub backup has to re-check this Short's facts on an outage "
                                        "day, it HOLDS it: 2 of 6 quotes are on hosts its runner could not read in the "
                                        "rehearsals: game8.co x2 (error-202, tested 2026-12-23); "), line)
        self.assertIn("; 1 of 6 quotes are on hosts its runner read only partly (it may HOLD it): www.powerpyx.com x1 "
                      "(2/3 pages read, tested 2026-12-23); ", line)
        # Dec 23 (round 2 review, F5-legacy-unreadable-overclaims): an older failures-only line shows one failed page,
        # the rest unknown: "may HOLD it", never the certain "HOLDS it"
        self.assertIn("; 1 of 6 quotes are on hosts where an older failures-only rehearsal line shows a page its runner "
                      "could not read (unknown for other pages: it may HOLD it): kotaku.com x1 (bot-protected, tested "
                      "2026-12-20); ", line)
        self.assertIn("1 of 6 quotes are on hosts no rehearsal recorded as readable (untested, or an older "
                      "failures-only import: unknown whether the backup can read them): www.shacknews.com x1", line)
        self.assertNotIn("gtabase", line)
        for word in ("replace", "drop", "remove", "instead"):
            self.assertNotIn(word, line)  # information only: no instruction to change a verified source
        ok = sourcecheck.backup_line(self.ep("https://www.gtabase.com/c"), path=path)
        self.assertEqual(ok, "backup: all 1 quotes are on hosts the GitHub backup's runner read in the rehearsals "
                             "(each quote must still be found on its page)")
        only_new = sourcecheck.backup_line(self.ep("https://egamers.io/x"), path=path)
        self.assertTrue(only_new.startswith("backup: 1 of 1 quotes are on hosts no rehearsal recorded as readable"),
                        only_new)

    def test_a_host_known_only_from_dead_pages_is_untested_never_blocked(self):
        """Dec 23 (round 2 review, F4F5-dead-pages-count-as-host-block): a 404 or an unfollowed redirect is dead from any
        network: a fact about that page, never a reason to say the backup HOLDS a Short quoting another page there."""
        self.assertTrue(sourcecheck.dead_page({"error-301": None}))
        self.assertTrue(sourcecheck.dead_page(["not-found", "error-308"]))
        for live in ([], {"error-301": 1, "bot-protected": 1}, ["error-202"], ["error-3010"], ["readable"],
                     ["error-28"]):
            self.assertFalse(sourcecheck.dead_page(live), live)
        path = self.access({"www.xbox.com": {"status": "unreadable", "pages": None, "statuses": {"error-301": None},
                                             "tested": "2026-12-23"},
                            "game8.co": {"status": "blocked", "pages": "0/1", "statuses": {"error-202": 2},
                                         "tested": "2026-12-23"}})
        line = sourcecheck.backup_line(self.ep("https://www.xbox.com/en-US/games/gta-vi"), path=path)
        self.assertTrue(line.startswith("backup: 1 of 1 quotes are on hosts no rehearsal recorded as readable"), line)
        self.assertNotIn("HOLD", line)
