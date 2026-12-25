"""Dec 24 (owner: "add computer for when it comes in computer, when it goes online, tips and mods"): the nightly read of
Rockstar's Newswire, its mod rules and the console makers' own GTA VI pages (studio/officialwatch.py). No network."""
import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import officialwatch as ow

NOW = dt.datetime(2026, 12, 24, 2, 4, tzinfo=ow.ET)


def card(key, game, date, title):
    return (f'<a title="" class="x" href="/newswire/article/{key}/slug-of-{key}" data-discover="true"><div><i></i>{game}'
            f'</div><time datetime="x">{date}</time><h5 class="y">{title}</h5></a>')


BASE = [card("1a", "Grand Theft Auto VI", "December 11, 2026", "Grand Theft Auto VI: Original Score Out Now"),
        card("2b", "GTA Online", "December 10, 2026", "GTA+ Members Can Claim a Supercar and More in GTA Online")]


def pages(cards=BASE, mods="September 10, 2026", terms="February 28, 2025"):
    def rendered(url):
        if url == ow.NEWSWIRE:
            return "<html>" + "".join(cards) + "</html>"
        return f"<p>Mod Guidelines</p><p>{mods if 'mod-guidelines' in url else 'Last Updated: ' + terms}</p>"
    return rendered


def says(single=True):
    line = "Grand Theft Auto VI is a single-player experience." if single else "Grand Theft Auto VI. Play with friends."
    return lambda url: line


class OfficialWatch(unittest.TestCase):
    def test_cards_are_read_with_date_label_title_and_link(self):
        rows = ow.articles("".join(BASE))
        self.assertEqual([(r["id"], r["date"], r["game"]) for r in rows],
                         [("1a", "2026-12-11", "Grand Theft Auto VI"), ("2b", "2026-12-10", "GTA Online")])
        self.assertEqual(rows[0]["url"], "https://www.rockstargames.com/newswire/article/1a/slug-of-1a")

    def test_only_gta_vi_posts_about_pc_online_or_mods_matter(self):
        a = lambda g, t: {"game": g, "title": t}
        for g, t in (("Grand Theft Auto VI", "Grand Theft Auto VI Coming to PC"),
                     ("Grand Theft Auto VI", "Introducing Grand Theft Auto VI Online"),
                     ("Rockstar Games", "Grand Theft Auto VI for Windows: System Requirements"),
                     ("Grand Theft Auto VI", "Making Mods for Grand Theft Auto VI")):
            self.assertTrue(ow.matters(a(g, t)), t)
        for g, t in (("GTA Online", "Enjoy the Holidays in GTA Online"), ("Red Dead Online", "A Merry Call to Arms"),
                     ("Grand Theft Auto VI", "Grand Theft Auto VI: The Album Now Available"),
                     ("Grand Theft Auto V", "GTAV on PC: New Update")):
            self.assertFalse(ow.matters(a(g, t)), t)

    def test_first_read_is_a_quiet_baseline_then_new_posts_print(self):
        one = ow.status({}, NOW, pages(), says())
        self.assertEqual((one["alerts"], one["new"], one["problems"]), ([], [], []))
        self.assertIn("QUIET", ow.lines(one)[0])
        self.assertIn("2026-12-11", ow.lines(one)[0])
        more = [card("3c", "Grand Theft Auto VI", "January 9, 2027", "Grand Theft Auto VI Coming to PC"),
                card("4d", "GTA Online", "January 8, 2027", "Double Rewards in GTA Online")] + BASE
        two = ow.status(one, NOW, pages(more), says())
        text = "\n".join(ow.lines(two))
        self.assertIn("OFFICIAL NEWS (Rockstar Newswire 2027-01-09): Grand Theft Auto VI Coming to PC", text)
        self.assertIn("NEWSWIRE new: 2027-01-08 Double Rewards in GTA Online", text)
        three = ow.status(two, NOW, pages(more), says())  # the alert repeats, the ordinary post doesn't
        text = "\n".join(ow.lines(three))
        self.assertIn("OFFICIAL NEWS", text)
        self.assertNotIn("NEWSWIRE new", text)
        self.assertIn("QUIET", ow.lines(three, {"3c": {"note": "done"}})[0])

    def test_an_announcement_already_out_on_the_first_read_is_not_lost(self):
        rec = ow.status({}, NOW, pages([card("3c", "Grand Theft Auto VI", "January 9, 2027",
                                             "Introducing Grand Theft Auto VI Online")] + BASE), says())
        self.assertIn("Introducing Grand Theft Auto VI Online", ow.lines(rec)[0])

    def test_the_single_player_line_disappearing_is_a_sign(self):
        one = ow.status({}, NOW, pages(), says())
        two = ow.status(one, NOW, pages(), says(False))
        text = "\n".join(ow.lines(two))
        self.assertIn("ONLINE OFFICIAL SIGN: PlayStation", text)
        self.assertIn("ONLINE OFFICIAL SIGN: Xbox", text)
        self.assertIn("not proof", text)
        self.assertEqual(len(ow.status(two, NOW, pages(), says(False))["alerts"]), 2)  # kept, not doubled

    def test_the_sentence_missing_on_the_first_read_is_said_and_never_called_unchanged(self):
        one = ow.status({}, NOW, pages(), says(False))
        self.assertEqual(sum("does not say it is a single-player" in a["text"] for a in one["alerts"]), 2)
        done = {a["key"]: {"note": "read"} for a in one["alerts"]}
        quiet = ow.lines(ow.status(one, NOW, pages(), says(False)), done)[0]
        self.assertNotIn("still say single-player", quiet)
        self.assertIn("no single-player sentence", quiet)

    def test_a_post_in_a_new_shape_is_reported_until_it_can_be_read(self):
        one = ow.status({}, NOW, pages(), says())
        odd = '<a href="/newswire/article/9z/x"><p>Grand Theft Auto VI Coming to PC</p><b>1 hour ago</b></a>'
        two = ow.status(one, NOW, pages([odd] + BASE), says())
        self.assertIn("1 Newswire post(s) could not be read (9z)", "\n".join(ow.lines(two)))
        self.assertNotIn("9z", two["seen"])

    def test_old_alerts_are_never_dropped_before_someone_handles_them(self):
        prev = {"alerts": [{"key": f"k{i}", "since": "2026-12-01", "text": "t"} for i in range(60)], "seen": ["1a"]}
        self.assertEqual(len(ow.status(prev, NOW, pages(), says())["alerts"]), 60)

    def test_a_new_date_on_the_rules_is_an_alert(self):
        one = ow.status({}, NOW, pages(), says())
        two = ow.status(one, NOW, pages(mods="March 1, 2027"), says())
        self.assertIn("RULES CHANGED: Rockstar's mod guidelines are now dated 2027-03-01 (were 2026-09-10)", ow.lines(two)[0])

    def test_failed_reads_are_unavailable_never_quiet_and_keep_the_past(self):
        one = ow.status({}, NOW, pages(), says())

        def broken(url):
            raise RuntimeError("no Chromium here")
        two = ow.status(one, NOW, broken, broken)
        text = "\n".join(ow.lines(two))
        self.assertNotIn("QUIET", text)
        self.assertEqual(text.count("OFFICIAL WATCH unavailable"), 5)
        for k in ("seen", "single_player", "rules", "last_news"):
            self.assertEqual(two[k], one[k])
        empty = ow.status(one, NOW, lambda u: "<html><p>nothing here</p></html>", says())
        self.assertIn("layout changed", "\n".join(ow.lines(empty)))

    def test_handled_pc_remembers_exactly_that_change(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "patches.json"
            p.write_text(json.dumps({"pc": {"changes": ["PC named"]}}))
            ow.mark_handled("pc", "guides updated", p)
            ow.mark_handled("3c", "read", p)
            got = json.loads(p.read_text())["handled"]
        self.assertEqual(got["pc"]["changes"], ["PC named"])
        self.assertEqual(got["3c"]["note"], "read")

    def test_unknown_words_print_the_usage_and_change_nothing(self):
        with mock.patch.object(ow, "status", side_effect=AssertionError("must not read")), mock.patch("builtins.print"):
            self.assertEqual(ow.main(["--help"]), 0)
            self.assertEqual(ow.main(["handled", "pc"]), 2)


if __name__ == "__main__":
    unittest.main()
