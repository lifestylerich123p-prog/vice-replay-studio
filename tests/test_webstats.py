"""Website visitors (owner Nov 29: Cloudflare key with Account Analytics Read only): parsing, 'unavailable never 0',
and the account ID never stored. Synthetic data only: no real account ID, no network."""
import datetime as dt
import json
import unittest

from studio import webstats

FAKE_ACCT = "f" * 32
NOW = dt.datetime(2026, 11, 29, 20, 0, tzinfo=dt.timezone.utc)


def group(dim, value, count, visits):
    return {"count": count, "sum": {"visits": visits}, "dimensions": {dim: value}}


GOOD = {"data": {"viewer": {"accounts": [{
    "total": [{"count": 30, "sum": {"visits": 20}, "avg": {"sampleInterval": 1}}],
    "days": [group("date", "2026-11-28", 10, 8), group("date", "2026-11-29", 20, 12)],
    "pages": [group("requestPath", "/", 12, 10), group("requestPath", "/v/ig/", 5, 5),
              group("requestPath", "/es/progreso/", 4, 1), group("requestPath", "/guides/x/", 9, 4)],
    "refs": [group("refererHost", "", 9, 9), group("refererHost", "vicereplay.com", 10, 0),
             group("refererHost", "www.google.com", 11, 11)],
    "countries": [group("countryName", "US", 25, 17)],
}]}}}


def fake_call(resp, accounts=({"id": FAKE_ACCT},)):
    calls = []

    def call(method, path, body=None):
        calls.append((method, path, body))
        if path.startswith("accounts"):
            return {"success": True, "result": list(accounts)}
        return resp
    return call, calls


class WebStats(unittest.TestCase):
    def test_parse_totals_spanish_and_video_links(self):
        call, calls = fake_call(GOOD)
        d = webstats.fetch(7, now=NOW, call=call)
        self.assertEqual(d["totals"]["page_views"], 30)
        self.assertEqual(d["totals"]["visits"], 20)
        self.assertTrue(d["totals"]["returning_visitors"].startswith("unavailable"))   # cookieless: never a number
        self.assertEqual(d["video_links"]["page_views"], 5)
        self.assertEqual(d["spanish"], {"page_views": 4, "visits": 1})
        self.assertEqual(d["from_utc"][:10], "2026-11-22")
        q = calls[-1][2]["variables"]
        self.assertEqual((q["a"], q["h"]), (FAKE_ACCT, "vicereplay.com"))           # only our site is counted

    def test_account_id_is_never_stored(self):
        call, _ = fake_call(GOOD)
        self.assertNotIn(FAKE_ACCT, json.dumps(webstats.fetch(7, now=NOW, call=call)))

    def test_errors_are_unavailable_not_zero(self):
        call, _ = fake_call({"errors": [{"message": "not authorized for that account"}], "data": None})
        with self.assertRaises(webstats.Unavailable) as e:
            webstats.fetch(7, now=NOW, call=call)
        self.assertIn("Account Analytics: Read", str(e.exception))
        call, _ = fake_call(GOOD, accounts=())
        with self.assertRaises(webstats.Unavailable):
            webstats.fetch(7, now=NOW, call=call)
        call, _ = fake_call(GOOD, accounts=({"id": "a" * 32}, {"id": "b" * 32}))
        with self.assertRaises(webstats.Unavailable):                                 # never guess between accounts
            webstats.fetch(7, now=NOW, call=call)
        self.assertEqual(webstats.lines({"status": "unavailable (x)"}), ["Website visitors: unavailable (x)"])

    def test_summary_lines_carry_the_caveat(self):
        call, _ = fake_call(GOOD)
        text = "\n".join(webstats.lines({"status": "ok", **webstats.fetch(7, now=NOW, call=call)}))
        self.assertIn("30 page views", text)
        self.assertIn("owner's own visits", text)
        self.assertIn("www.google.com 11", text)

    def test_sampled_numbers_are_labelled_estimates(self):
        sampled = json.loads(json.dumps(GOOD))
        sampled["data"]["viewer"]["accounts"][0]["total"][0]["avg"]["sampleInterval"] = 10
        call, _ = fake_call(sampled)
        d = webstats.fetch(28, now=NOW, call=call)
        self.assertFalse(d["exact"])
        self.assertIn("ESTIMATES", webstats.lines({"status": "ok", **d})[0])
        call, _ = fake_call(GOOD)
        self.assertTrue(webstats.fetch(7, now=NOW, call=call)["exact"])


if __name__ == "__main__":
    unittest.main()
