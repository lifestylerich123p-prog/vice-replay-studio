"""Automated link checks kept apart from viewers (Nov 29 finding, studio/webquality.py). Synthetic rows only."""
import datetime as dt
import unittest

from studio import webquality

Z = lambda s: dt.datetime.fromisoformat(s.replace("Z", "+00:00"))  # noqa: E731


def row(minute, path, ref_host="", ref_path="", browser="Chrome", os_="Windows", device="desktop", country="BR", n=1):
    return [minute, path, ref_host, ref_path, browser, os_, device, country, n]


class WebQuality(unittest.TestCase):
    def test_placement_minute_and_burst_are_flagged(self):
        events = [("/v/channel-map/", Z("2026-11-29T21:13:20Z"), "placement channel-map", None),
                  (None, Z("2026-11-29T19:21:34Z"), "post instagram-en", ("Facebook", "Instagram"))]
        rows = [
            row("2026-11-29T21:13:00Z", "/guides/gta-6-map-leonida-places/", "vicereplay.com", "/v/channel-map/", n=2),  # placement minute
            row("2026-11-29T19:21:00Z", "/progress/", "www.facebook.com", country="SE"),                            # Meta check at post time
            row("2026-11-29T20:01:00Z", "/v/ig/", "l.instagram.com", browser="Unknown", os_="Unknown", device="mobile", country="US"),  # a person
            row("2026-11-29T19:49:00Z", "/v/ig/", "www.facebook.com", device="desktop", country="US"),            # 3-agent burst
            row("2026-11-29T19:49:00Z", "/v/ig/", "m.facebook.com", browser="ChromeMobile", os_="Android", device="mobile", country="SE"),
            row("2026-11-29T19:50:00Z", "/v/ig/", "m.facebook.com", browser="MobileSafari", os_="iOS", device="mobile", country="US"),
        ]
        f = webquality.classify(rows, events)
        self.assertEqual(f.get(0), "placement channel-map")
        self.assertEqual(f.get(1), "post instagram-en")
        self.assertNotIn(2, f)                                     # a lone in-app tap stays human
        self.assertTrue({3, 4, 5} <= set(f))                       # the burst
        raw, auto, _ = webquality.split(rows, events)
        self.assertEqual((raw, auto), (7, 6))

    def test_youtube_post_does_not_explain_facebook_arrivals(self):
        events = [(None, Z("2026-11-29T19:30:02Z"), "post youtube-en", ("YouTube",))]
        rows = [row("2026-11-29T19:33:00Z", "/guides/x/", "m.facebook.com", browser="ChromeMobile", os_="Android", device="mobile", country="US")]
        self.assertEqual(webquality.classify(rows, events), {})

    def test_short_link_at_a_publish_slot(self):
        rows = [row("2026-11-29T13:00:00Z", "/guides/gta-6-map-leonida-places/", "vicereplay.com", "/v/gta6-map-easter-eggs-filter/", n=1)]
        self.assertEqual(webquality.classify(rows, []).get(0), "publish slot (en)")   # 8:00 AM ET slot
        rows = [row("2026-11-29T15:40:00Z", "/guides/x/", "vicereplay.com", "/v/gta6-x/", n=1)]
        self.assertEqual(webquality.classify(rows, []), {})

    def test_link_clicks_count_each_click_once(self):
        store = {"days": {"d": {"minutes": [
            row("2026-11-29T20:01:00Z", "/v/ig/", "l.instagram.com", browser="Unknown", os_="Unknown", device="mobile", country="US"),
            row("2026-11-29T20:01:00Z", "/links/", "vicereplay.com", "/v/ig/", browser="Unknown", os_="Unknown", device="mobile", country="US"),
            row("2026-11-29T21:09:00Z", "/links/", "vicereplay.com", "/v/ig/", browser="Unknown", os_="Unknown", device="mobile", country="US"),
        ]}}}
        r = webquality.link_clicks(store, "/v/ig/", Z("2026-11-29T19:00:00Z"), Z("2026-11-30T00:00:00Z"), events=[])
        self.assertEqual((r["clicks"], r["likely_human"], r["likely_automated"]), (2, 2, 0))   # redirect + arrival = 1 click


if __name__ == "__main__":
    unittest.main()
