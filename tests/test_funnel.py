"""Funnel + learning-metric website lines (Dec 23, upgrade scan round 2 DH-3): with no stored Cloudflare day in the
window they printed "0 visits", "0 taps" and "0 (0%)" milestones (lesson L-unavailable-shown-as-zero), and a window
holding a day read before it ended was labelled "last 7 complete days". Synthetic store, empty site, no revenue files."""
import contextlib
import datetime as dt
import re
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import funnel, lessons, revenue

DEC23 = dt.datetime(2026, 12, 23, 14, 40, tzinfo=dt.timezone.utc)   # window Dec 16..Dec 22 ET


def day(d, complete=True, events=True):
    return {"window_et": [f"{d}T00:00-05:00", f"{d}T13:13-05:00" if not complete else f"{d}T23:59-05:00"],
            "complete": complete, "read_at_et": f"{d}T13:13-05:00" if not complete else f"{d}T23:59-05:00",
            "exact": True, "page_views": 40, "visits": 30, "bot_page_views": 0,
            "pages": {"/gear/": [5, 4], "/es/guias/mapa-gta-6/": [3, 3]}, "refs": {"": [30, 30]}, "clicks": [], "funnel": [],
            "events": [[f"{d}T14:00:00Z", "/e/mark/", "/progress/", 2]] if events else []}


def store(last=dt.date(2026, 12, 22), n=7, partial_last=False, events=True):
    days = {}
    for i in range(n):
        d = (last - dt.timedelta(days=i)).isoformat()
        days[d] = day(d, complete=not (partial_last and i == 0), events=events)
    return {"days": days}


@contextlib.contextmanager
def no_revenue():
    with mock.patch.object(revenue, "summary", lambda *a, **k: None), \
            mock.patch.object(revenue, "latest_snapshot", lambda *a, **k: None):
        yield


def run(st, now=DEC23):
    with tempfile.TemporaryDirectory() as d:   # Dec 23 (round 2 review): the fake site is removed afterwards
        site = Path(d)
        (site / "gear").mkdir()
        (site / "gear" / "index.html").write_text("tag=vicereplay-20")
        with no_revenue():
            return funnel.funnel(st, now=now, site=site)


ZEROS = re.compile(r"\b0 visits|\b0 taps|\(0%\)|\b0 Spanish page views")


class ClickCountIsAMinimum(unittest.TestCase):
    def test_zero_counted_never_reads_as_zero_clicks(self):
        """Dec 28 (L-aff-count-misses-dec28): the stores showed clicks on days our own count had none."""
        from studio.sitelinks import AFF_COUNT_NOTE
        line = next(x for x in funnel.lines(run(store())) if x.startswith("Funnel, on-site affiliate clicks"))
        self.assertIn("Amazon 0, Razer 0", line)
        self.assertIn(AFF_COUNT_NOTE, line)


class WithoutAutomatedLoads(unittest.TestCase):
    def test_recorded_loads_leave_the_buying_guide_figure_raw_stays(self):
        """Dec 28: an automated loader (Dec 19-21) made the store pages look busy."""
        bg = {"/gear/": 20, "/guides/gta-6-deals/": 12}
        sweeps = {"2026-12-20": {"page_views": 9, "paths": {"/gear/": 18, "/guides/": 5}}, "2026-12-01": {"page_views": 85}}
        self.assertEqual(funnel.without_sweeps(bg, "2026-12-15", "2026-12-21", sweeps), {"/gear/": 2, "/guides/gta-6-deals/": 12})
        self.assertEqual(funnel.without_sweeps({"/gear/": 3}, "2026-12-15", "2026-12-21", sweeps), {"/gear/": 0})   # never below 0
        self.assertIsNone(funnel.without_sweeps(bg, "2026-12-22", "2026-12-28", sweeps))
        self.assertIsNone(funnel.without_sweeps(bg, "2026-11-30", "2026-12-02", sweeps))   # no page split recorded: say nothing

    def test_recorded_page_splits_add_up(self):
        from studio import webstats
        for day, sw in webstats.load_sweeps().items():
            if "paths" in sw:
                self.assertEqual(sum(sw["paths"].values()), sw["page_views"], day)


class NoStoredDays(unittest.TestCase):
    def test_funnel_lines_say_unavailable_never_zero(self):
        f = run({"days": {}})
        text = "\n".join(funnel.lines(f))
        self.assertIsNone(ZEROS.search(text), text)
        self.assertIn("Funnel, website side: unavailable (no stored days in 2026-12-16..2026-12-22 ET; refreshed by "
                      "python -m studio.webstats in the 1:05 PM report)", text)
        self.assertIn("500 weekly page views: unavailable (no stored days", text)
        self.assertIn("Useful tracker interactions: unavailable (no stored days", text)
        self.assertIn("ordered items are not earnings", text)          # the Amazon side has its own source
        self.assertIn("First verified affiliate commission: not yet", text)

    def test_on_site_clicks_name_the_empty_window_not_a_false_reason(self):
        """Dec 23 (round 2 review, DH-3-b): with complete days stored Dec 9-12 but none in the Jan 4 window, it said
        "no complete day since 2026-12-09", which is false; it now names the window that has no stored day."""
        old = store(last=dt.date(2026, 12, 12), n=4)
        jan4 = dt.datetime(2027, 1, 4, 14, 0, tzinfo=dt.timezone.utc)                # window Dec 28..Jan 3
        sa = run(old, now=jan4)["site_affiliate_clicks"]
        self.assertEqual(sa, "not measured yet (no complete stored day with the click count in 2026-12-28..2027-01-03)")
        self.assertNotIn("since 2026-12-09", sa)
        # a window that starts before the count went live names the count's first day as its start
        self.assertIn("count in 2026-12-09..2026-12-11", funnel.site_affiliate_clicks({}, "2026-12-05", "2026-12-11"))

    def test_learning_metric_is_unavailable(self):
        v = lessons.website_conversion(run({"days": {}}))
        self.assertTrue(v.startswith("unavailable (no stored days in 2026-12-16..2026-12-22 ET"), v)
        self.assertNotIn("0 visits", v)


class PartialAndMeasuredWindows(unittest.TestCase):
    def test_a_partial_day_is_named_and_the_window_is_not_called_complete(self):
        f = run(store(partial_last=True))
        self.assertFalse(f["complete"])
        text = "\n".join(funnel.lines(f))
        self.assertIn("2026-12-22 still partial (read 1:13 PM ET)", text)
        self.assertNotIn("last 7 complete days", text)
        self.assertIn("Milestones (experimental, 2026-12-16..2026-12-22 ET; 2026-12-22 still partial", text)
        v = lessons.website_conversion(f)
        self.assertIn("2026-12-22 still partial (read 1:13 PM ET)", v)

    def test_missing_days_are_counted_and_complete_window_keeps_its_label(self):
        text = "\n".join(funnel.lines(run(store(n=3))))
        self.assertIn("only 3/7 days stored", text)
        text = "\n".join(funnel.lines(run(store())))
        self.assertIn("Milestones (experimental, last 7 complete days)", text)
        self.assertIn("300 weekly visits: 210 (70%)", text)
        self.assertNotIn("still partial", text)

    def test_no_event_after_counting_began_is_a_measured_zero(self):
        f = run(store(events=False))
        text = "\n".join(funnel.lines(f))
        self.assertIn("Useful tracker interactions: 0 counted; tracker page views 0", text)
        self.assertNotIn("not measured before Nov 29", text)
        self.assertIn("feature counts 0 counted", lessons.website_conversion(f))
        # before counting began it stays "not measured", never 0
        old = run(store(last=dt.date(2026, 11, 27), events=False), now=dt.datetime(2026, 11, 28, 20, tzinfo=dt.timezone.utc))
        self.assertIn("not measured before Nov 29 evening", "\n".join(funnel.lines(old)))
        self.assertIn("not measured in this window", lessons.website_conversion(old))


class SubscriberConversionAge(unittest.TestCase):
    """Dec 23 (DH-4): the growth audit's age is shown, and STALE past 48 h."""

    def test_stale_and_fresh_audit(self):
        now = dt.datetime(2026, 12, 23, 14, 0, tzinfo=dt.timezone.utc)
        g = {"en": {"at": "2026-12-09T18:14+00:00", "medians": {"subs_per_1k": 0.4}},
             "es": {"at": "2026-12-09T18:14+00:00", "medians": {}}}
        v = lessons.subscriber_conversion(g, now)
        self.assertIn("EN 0.4, ES unavailable", v)
        self.assertIn("13.8 d old: STALE, not current", v)
        fresh = {k: dict(x, at="2026-12-23T13:05+00:00") for k, x in g.items()}
        v = lessons.subscriber_conversion(fresh, now)
        self.assertIn("1 h old", v)
        self.assertNotIn("STALE", v)


class MoneyPath(unittest.TestCase):
    """Jan 1 2027: the buying path per language, with its base, and never a 0 from a counter that never counted."""

    def setUp(self):
        self.st = store()
        d = self.st["days"]["2026-12-20"]
        d["pages"].update({"/guides/gta-6-deals/": [9, 5], "/es/guias/ofertas-gta-6/": [2, 2]})
        d["funnel"] = [["2026-12-20T15:00:00Z", "/gear/", "vicereplay.com", "/guides/gta-6-deals/", 2],
                       ["2026-12-20T15:00:00Z", "/gear/", "vicereplay.com", "/", 4]]

    def money(self, sweeps=None, clicks=None):
        return funnel.money(self.st, "2026-12-16", "2026-12-22", clicks or {"by_page": {}}, sweeps or {})

    def test_languages_stay_apart_and_automated_loads_leave(self):
        m = self.money({"2026-12-20": {"paths": {"/guides/gta-6-deals/": 3}}})["languages"]
        self.assertEqual((m["English"]["deals_views"], m["English"]["deals_to_gear"]), (6, 2))
        self.assertEqual((m["Spanish"]["deals_views"], m["Spanish"]["deals_to_gear"]), (2, 0))

    def test_a_counter_that_never_counted_is_unverified_not_zero(self):
        m = self.money()
        self.assertIsNone(m["languages"]["English"]["store_click_views"])
        self.assertIn("unverified", funnel.money_lines(m, "w")[0])
        self.st["days"]["2026-12-20"]["events"].append(["2026-12-20T15:00:00Z", "/e/aff/", "/gear/", 1])
        m = self.money(clicks={"by_page": {"/gear/": {"amazon": 1, "razer": 0}}})
        self.assertEqual((m["languages"]["English"]["store_click_views"], m["languages"]["Spanish"]["store_click_views"]), (1, 0))

    def test_missing_days_are_named_and_no_days_is_unavailable(self):
        del self.st["days"]["2026-12-18"]
        self.assertIn("6 of 7 days stored", funnel.money_lines(self.money(), "w")[0])
        self.st["days"] = {}
        self.assertTrue(all("not available" in x for x in funnel.money_lines(self.money(), "w")))


if __name__ == "__main__":
    unittest.main()
