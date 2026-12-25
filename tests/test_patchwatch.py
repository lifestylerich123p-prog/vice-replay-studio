import unittest
from pathlib import Path

from studio import patchwatch

OFFICIAL = {"checked": "2026-12-24T02:04-05:00", "alerts": [], "new": [], "problems": [], "seen": ["a"],
            "single_player": {}, "rules": {}, "last_news": "2026-12-11"}


class PatchWatch(unittest.TestCase):
    def test_patch_headlines_and_versions(self):
        self.assertTrue(patchwatch.PATCHY.search("GTA 6 title update 1.003.000 fixes fishing payouts"))
        self.assertFalse(patchwatch.PATCHY.search("GTA 6 sold 40 million copies"))
        self.assertFalse(patchwatch.GAME.search("Apex Legends Dec 5 update nerfs Peacekeeper"))
        self.assertTrue(patchwatch.GAME.search("GTA VI hotfix is live"))
        self.assertEqual(patchwatch.VERSION.findall("GTA 6 patch 1.003.000 is live"), ["1.003.000"])
        self.assertEqual(patchwatch.VERSION.findall("GTA 6 Update 01.002.002 Out Now"), ["01.002.002"])

    def test_affected_matches_topic_words(self):
        hits = patchwatch.affected("GTA 6 hotfix changes fishing rewards", [], [Path("gta-6-fishing-guide.json"),
                                                                              Path("gta-6-ps5-pro-worth-it.json")])
        self.assertEqual(hits, ["guide gta-6-fishing-guide"])




# Dec 23 (decision pc-coverage-dec23): the PC watch. Fixtures follow the shape of the official pages read on Dec 23
# (no network: sourcecheck.page_text / fetch_raw and the feed are replaced).
import contextlib  # noqa: E402
import datetime as dt  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
from unittest import mock  # noqa: E402

from studio import sourcecheck  # noqa: E402

ROCKSTAR_TEXT = ("Grand Theft Auto VI - Rockstar Games Skip to Main Content Homepage Buy Now Expand Navigation Menu "
                 "Grand Theft Auto VI Out Now Now Available Welcome to Leonida Buy Now Buy Now PlayStation 5 Xbox Series "
                 "X|S Plays Best On PlayStation 5 PlayStation 5 Xbox Series X|S Buy Now Plays Best On PlayStation 5 "
                 "Scroll for more content. Watch Launch Trailer Vice City, USA. An epic story across Leonida. Shop")
# The store's menus say "PC" and "Windows" on every game, and the FAQ-style filler says "Windows 10/11": never signals
XBOX_TEXT = ("Skip to main content Shop all PC games Cloud playable games XBOX on PC XBOX on handhelds Windows Surface "
             "Windows 10/11 Grand Theft Auto VI Rockstar Games Published by Rockstar Games Developed by Rockstar Games "
             "Play with Cloud Gaming on Supported Smart TV Cloud Gaming on XBOX Consoles XBOX Series X|S Capabilities "
             "HDR10 Single player")


def _html(gta_flags, other=("XboxSeriesX", "PC", "XCloud", "Handheld")):
    state = {"core2": {"products": {"productSummaries": {
        "9NBR63PT4FZC": {"availableOn": list(other)},             # another game's card on the same page
        "9P3H4968GRSM": {"availableOn": list(gta_flags), "title": "Grand Theft Auto VI"}}}}}
    return (f"<html><script>\n window.__PRELOADED_STATE__ = {json.dumps(state)};\n window.x = 1</script>"
            + "<p>page body</p>" * 40 + "</html>")  # a real page is far longer than sourcecheck's 500-character floor


TV_CONSOLE = ["CloudStreamableOnSamsungTV", "CloudStreamableOnConsole", "XboxSeriesX"]
NOW = dt.datetime(2026, 12, 23, 2, 4, tzinfo=patchwatch.ET)


class PCWatch(unittest.TestCase):
    def _reads(self, rockstar=ROCKSTAR_TEXT, xbox=XBOX_TEXT, flags=TV_CONSOLE, raw_status=200):
        texts = {patchwatch.ROCKSTAR_VI: rockstar, patchwatch.XBOX_STORE: xbox}

        def page_text(url, refresh=False):
            self.assertTrue(refresh, "the PC watch must read the pages fresh, never the cached copy")
            txt = texts[url]
            if isinstance(txt, Exception):
                raise txt
            return ({"status": "readable" if txt else "proxy-refused", "at": "2026-12-23T07:04:00Z"}, txt or "")

        html = _html(flags) if flags is not None else "<html>no state</html>" + "x" * 600
        return (mock.patch.object(sourcecheck, "page_text", side_effect=page_text),
                mock.patch.object(sourcecheck, "fetch_raw", return_value=(raw_status, html, 0)))

    def _status(self, prev=None, **kw):
        a, b = self._reads(**kw)
        with a, b:
            return patchwatch.pc_status(prev, now=NOW)

    def test_unofficial_port_headlines_are_noise_before_the_patch_branch(self):
        for t in ("Unofficial GTA VI PC layer 0.8 adds PS5 Pro profile and fixes",
                  "Take-Two DMCAs popular GTA 6 PC port and 2,441 GitHub repos in new takedown",
                  "GTA VI on PC has received a patch with video memory optimization for 8 GB GPUs",
                  "Grand Theft Auto VI on PC has received a community patch for the leaked build.",
                  "How to install the GTA 6 PC emulator build (fixes crashes)",
                  # Dec 23 real run: two build headlines slipped through as PC LEADs (project names replaced here)
                  "Grand Theft Auto VI launched on PC using XYZ 0.6.0 build with DLSS 5 2X enabled.",
                  "NEW ABC Build 0.8.1 for GTA 6 PC - Upgrade Guide, New Launcher + FPS Test",
                  "GTA 6 PC mods: the best graphics card settings", "GTA 6 running on PC at 4K",
                  "GTA 6 PC project XYZ-NVIDIA reportedly hits a Take-Two roadblock"):
            self.assertTrue(patchwatch.pc_noise(t), t)
            self.assertFalse(patchwatch.pc_lead(t), t)
        # ordinary patch headlines are unchanged: no PC word, so never noise, still patch headlines
        for t in ("Rockstar patches GTA 6 with 13 important fixes including The Cartel Heist mission problem",
                  "GTA 6 title update 1.003.000 fixes fishing payouts", "GTA 6 Update 01.002.002 Out Now",
                  "PlayStation 5 Pro may soon receive a patch with 40 FPS support for GTA 6"):
            self.assertFalse(patchwatch.pc_noise(t), t)
            self.assertTrue(patchwatch.PATCHY.search(t), t)
        # a console patch that merely mentions PC Remote Play is not about an unofficial build
        self.assertFalse(patchwatch.pc_noise("GTA 6 title update 1.004 fixes PC Remote Play stutter"))
        self.assertFalse(patchwatch.pc_noise("Apex Legends PC port takedown"))  # not GTA 6
        # the official PC route and Rockstar's own words are never noise
        for t in ("How to play GTA 6 on PC with PS Remote Play: best settings for 60 FPS",
                  "GTA 6 Xbox Cloud Gaming on PC: does it work?", "Rockstar launches GTA 6 on PC with DLSS support"):
            self.assertFalse(patchwatch.pc_noise(t), t)
        self.assertTrue(patchwatch.pc_lead("Rockstar launches GTA 6 on PC with DLSS support"))

    def test_announcements_with_hardware_words_are_leads_never_noise(self):
        """Dec 23 review: the headline the monitor exists for (a real PC announcement) carried DLSS / RTX / NVIDIA / FPS
        words and was counted as PC NOISE, so the night could read QUIET for days."""
        for t in ("GTA 6 PC release date announced for November 2027 with DLSS 4 and RTX support",
                  "GTA 6 PC system requirements revealed: RTX 4070 recommended",
                  "GTA 6 is coming to PC in 2027 with 4K and 120 FPS",
                  "GTA 6 PC confirmed: NVIDIA partners for launch",
                  "Rockstar announces GTA 6 PC pre-download dates", "GTA 6 PC download size revealed"):
            self.assertFalse(patchwatch.pc_noise(t), t)
            self.assertTrue(patchwatch.pc_lead(t), t)

    def test_scam_download_and_key_headlines_are_noise(self):
        """Dec 23 review: scam / download / giveaway / key intents (plan section 5) became PC LEADs, were printed, copied
        into ops-alerts and stored in the public repo."""
        for t in ("GTA 6 PC download now available for free", "GTA 6 PC key giveaway available now",
                  "GTA 6 APK for PC released", "How to download GTA 6 on PC", "GTA 6 Steam keys are here",
                  "Free GTA 6 PC installer"):
            self.assertTrue(patchwatch.pc_noise(t), t)
            self.assertFalse(patchwatch.pc_lead(t), t)
        # only reached for GTA 6 + PC titles: in-game "free car" / "key location" patch headlines are untouched
        for t in ("GTA 6 patch 1.004 makes the free car giveaway easier", "GTA 6 update fixes the key location bug"):
            self.assertFalse(patchwatch.pc_noise(t), t)
            self.assertTrue(patchwatch.PATCHY.search(t), t)

    def test_official_console_patches_that_mention_pc_stay_patch_headlines(self):
        """Dec 23 review: '1.0.4' held '0.4' (the 0.x rule), 'memory leak' held 'leak', and FPS + PC looked like an
        unofficial build: three official console patch headlines became noise."""
        for t in ("GTA 6 update 1.0.4 fixes PC Remote Play stutter",
                  "GTA 6 update 1.005 fixes memory leak on Xbox; PC version still unannounced",
                  "GTA 6 PS5 Pro patch 1.006 boosts FPS while PC players wait",
                  "GTA VI update 1.0.3.1 fixes the PC Remote Play audio delay"):
            self.assertFalse(patchwatch.pc_noise(t), t)
            self.assertTrue(patchwatch.PATCHY.search(t), t)
        self.assertFalse(patchwatch.unofficial("GTA 6 update 1.0.3.1 for PC"))
        self.assertTrue(patchwatch.unofficial("GTA 6 PC build v0.3.1"))
        self.assertTrue(patchwatch.unofficial("GTA 6 PC leaked build"))

    def test_dotted_rockstar_versions_exempt_patch_headlines_without_remote_play(self):
        """Dec 23 cross-check: VERSION never matches Rockstar's dotted 1.0.x spelling, so a console patch headline that
        mentions PC without a Remote Play / cloud word was still noise. 0.x builds stay noise (unofficial() first)."""
        for t in ("GTA 6 update 1.0.4 patch notes: PC version still missing",
                  "GTA 6 update 1.0.4 fixes crashes, no word on PC version",
                  "GTA 6 1.0.4 update boosts FPS on PS5 Pro while PC fans wait"):
            self.assertFalse(patchwatch.pc_noise(t), t)
        self.assertTrue(patchwatch.pc_noise("GTA 6 PC build v0.3.1 boosts FPS"))
        self.assertTrue(patchwatch.pc_noise("GTA 6 PC 1.0.4 build leaked with new launcher"))

    def test_unannounced_is_never_a_lead(self):
        t = "GTA 6 update 1.005 fixes memory leak on Xbox; PC version still unannounced"
        self.assertFalse(patchwatch.pc_lead(t))
        self.assertFalse(patchwatch.STRONG.search("GTA 6 PC version still unannounced"))
        self.assertTrue(patchwatch.pc_lead("Rockstar announces GTA 6 PC release date"))  # control

    def test_pc_patch_headlines_count_again_once_rockstar_lists_pc(self):
        t = "GTA VI on PC has received a patch with video memory optimization"
        self.assertTrue(patchwatch.pc_noise(t, pc_official=False))
        self.assertFalse(patchwatch.pc_noise(t, pc_official=True))
        self.assertTrue(patchwatch.pc_noise("Take-Two takes down GTA 6 PC port repos on GitHub", pc_official=True))

    def test_pc_leads_are_headlines_only(self):
        for t in ("insider has revealed Rockstar Games' new plans for GTA VI support and the release of a PC version "
                  "in 2027.", "Rockstar announces GTA 6 PC release date", "Rockstar confirms GTA 6 PC port for 2027",
                  "Report: GTA 6 PC version coming in early 2027", "GTA 6 Steam page goes live"):
            self.assertTrue(patchwatch.pc_lead(t), t)
        for t in ("GTA 6 PC would be amazing", "Red Dead Redemption 2 PC release date", "GTA 6 release date confirmed",
                  "Players return to GTA 5, with GTA 6 Online and PC port release date uncertain"):
            self.assertFalse(patchwatch.pc_lead(t), t)
        self.assertTrue(patchwatch.online_lead("Rockstar announces GTA 6 Online release date"))  # unchanged
        # an Epic Games executive talking about "GTA 6-tier" games is not a PC signal
        self.assertFalse(patchwatch.pc_lead("Epic Games exec says a GTA 6-tier game could be made by early 2027"))
        self.assertTrue(patchwatch.pc_lead("GTA 6 confirmed for the Epic Games Store"))

    def test_status_no_change_reads_the_buy_block_and_gta_vis_own_flags(self):
        rec = self._status()
        self.assertEqual(rec["status"], "no change")
        self.assertEqual(rec["rockstar_platforms"], ["PlayStation 5", "Xbox Series X|S"])
        self.assertEqual(rec["xbox_cloud_flags"], TV_CONSOLE)  # not the other game's PC/XCloud flags
        self.assertEqual(rec["changes"], [])
        self.assertEqual(rec["leads"], [])  # "epic story" outside the buy block and the store menus are not signals
        self.assertEqual(rec["checked"][:10], "2026-12-23")
        self.assertEqual(rec["last_ok"]["date"], "2026-12-23")
        line, = patchwatch.pc_lines(rec)
        self.assertEqual(line, "PC STATUS (official, read 2026-12-23): Rockstar lists PlayStation 5, Xbox Series X|S; "
                               "Xbox cloud flags: CloudStreamableOnSamsungTV, CloudStreamableOnConsole, XboxSeriesX "
                               "-> QUIET")

    def test_pc_in_rockstars_buy_block_is_an_official_change(self):
        for word in ("PC", "Steam", "Epic Games Store", "Windows"):
            rec = self._status(rockstar=ROCKSTAR_TEXT.replace("Xbox Series X|S Plays", f"Xbox Series X|S {word} Plays", 1))
            self.assertEqual(rec["status"], "change", word)
            self.assertIn(word.split()[0], " ".join(rec["changes"]))
            self.assertTrue(patchwatch.pc_lines(rec)[0].startswith("PC OFFICIAL CHANGE: Rockstar's GTA VI buy block"))
            self.assertTrue(patchwatch.pc_listed(rec))
        # whole words only: "PCs" in a story line or "epic" outside the block never counts as a PC listing
        rec = self._status(rockstar=ROCKSTAR_TEXT + " Steam Deck owners")
        self.assertEqual(rec["status"], "no change")
        self.assertIn("outside the buy block", rec["leads"][0])

    def test_pc_cloud_flags_at_xbox_are_an_official_change(self):
        rec = self._status(flags=TV_CONSOLE + ["XCloud", "PC"])
        self.assertEqual(rec["status"], "change")
        self.assertIn("PC, XCloud", rec["changes"][0])
        rec = self._status(xbox=XBOX_TEXT.replace("Cloud Gaming on XBOX Consoles", "Cloud Gaming on PC", 1))
        self.assertEqual(rec["status"], "change")
        self.assertIn("'Play with' list", rec["changes"][0])

    def test_a_new_tv_flag_is_a_lead_not_a_pc_change(self):
        prev = self._status()
        rec = self._status(prev=prev, flags=TV_CONSOLE + ["CloudStreamableOnLGTV"])
        self.assertEqual(rec["status"], "no change")
        self.assertIn("+CloudStreamableOnLGTV", rec["leads"][0])

    def test_a_failed_read_is_unavailable_never_no_change(self):
        prev = self._status()
        for kw in ({"rockstar": ""}, {"xbox": ""}, {"flags": None}, {"raw_status": 403},
                   {"rockstar": RuntimeError("down")}, {"rockstar": "Rockstar Games home, no buy section here" * 20}):
            rec = self._status(prev=prev, **kw)
            self.assertEqual(rec["status"], "unavailable", kw)
            self.assertTrue(rec["problems"], kw)
            self.assertEqual(rec["last_ok"], prev["last_ok"], kw)  # the last complete read keeps its own date
            line = patchwatch.pc_lines(rec)[0]
            self.assertTrue(line.startswith("PC STATUS: unavailable ("), line)
            self.assertIn("last complete read 2026-12-23: no change", line)
            self.assertIn("not 'no change'", line)
        rec = self._status(rockstar="")
        self.assertIsNone(rec["rockstar_platforms"])  # never a remembered value shown as today's
        self.assertFalse(patchwatch.pc_listed({}))

    def test_main_counts_noise_without_printing_or_storing_it(self):
        when = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
        rows = [{"title": t, "source": "Outlet", "link": "https://example.test/x", "when": when} for t in (
            "Unofficial GTA VI PC layer 0.8 adds PS5 Pro profile and fixes",
            "Take-Two DMCAs popular GTA 6 PC port and 2,441 GitHub repos in new takedown",
            "insider has revealed Rockstar Games' new plans for GTA VI support and the release of a PC version in 2027.",
            "GTA 6 patch 1.004.000 fixes fishing payouts")]
        old_noise = "GTA VI on PC has received a patch from SomeUser for the leaked build."
        a, b = self._reads()
        with tempfile.TemporaryDirectory() as td, a, b, \
                mock.patch.object(patchwatch, "STORE", Path(td) / "patches.json"), \
                mock.patch.object(patchwatch, "fetch", return_value=rows), \
                mock.patch.object(patchwatch, "booked", return_value=[]), \
                mock.patch("studio.officialwatch.status", return_value=OFFICIAL), \
                mock.patch("studio.site_stale.patch_version_warnings", return_value=[]):
            patchwatch.STORE.write_text(json.dumps({"versions": [], "headlines": [old_noise, "GTA 6 sold 40 million"]}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(patchwatch.main([]), 0)
            store = json.loads(patchwatch.STORE.read_text())
        text = out.getvalue()
        self.assertIn("NEW PATCH HEADLINE 1.004.000: GTA 6 patch 1.004.000 fixes fishing payouts", text)
        self.assertEqual(text.count("NEW PATCH HEADLINE"), 1)
        self.assertIn("PC STATUS (official, read 2026-12-23)", text)
        self.assertIn("PC LEAD (headline only, not a fact): insider has revealed", text)
        self.assertIn("PC NOISE: 2 unofficial-port/takedown headlines in the last 7 days (never content; never name or "
                      "link)", text)
        for t in ("Unofficial GTA VI PC layer", "DMCAs", "SomeUser"):
            self.assertNotIn(t, text)
            self.assertNotIn(t, json.dumps(store))  # noise titles never stored; an older stored one is dropped
        self.assertIn("GTA 6 sold 40 million", store["headlines"])  # other stored headlines stay
        self.assertEqual(store["pc"]["status"], "no change")
        self.assertLessEqual({"changes", "checked", "last_ok", "leads", "headline_leads"}, set(store["pc"]))
        self.assertEqual(len(store["pc"]["headline_leads"]), 1)

    def _main(self, rows, store):
        """Run main() on a temporary store (no network); returns (printed text, saved store)."""
        a, b = self._reads()
        with tempfile.TemporaryDirectory() as td, a, b, \
                mock.patch.object(patchwatch, "STORE", Path(td) / "patches.json"), \
                mock.patch.object(patchwatch, "fetch", return_value=rows), \
                mock.patch.object(patchwatch, "booked", return_value=[]), \
                mock.patch("studio.officialwatch.status", return_value=OFFICIAL), \
                mock.patch("studio.site_stale.patch_version_warnings", return_value=[]):
            patchwatch.STORE.write_text(json.dumps(store))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(patchwatch.main([]), 0)
            return out.getvalue(), json.loads(patchwatch.STORE.read_text())

    def test_official_console_patches_print_with_their_versions(self):
        when = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
        rows = [{"title": t, "source": "Outlet", "link": None, "when": when} for t in (
            "GTA 6 update 1.0.4 fixes PC Remote Play stutter",
            "GTA 6 update 1.005 fixes memory leak on Xbox; PC version still unannounced",
            "GTA 6 PS5 Pro patch 1.006 boosts FPS while PC players wait")]
        text, store = self._main(rows, {"versions": ["1.004"], "headlines": []})
        self.assertIn("NEW PATCH HEADLINE: GTA 6 update 1.0.4 fixes PC Remote Play stutter", text)  # VERSION never
        # parsed dotted 1.0.x versions (unchanged); the headline itself is no longer noise
        self.assertIn("NEW PATCH HEADLINE 1.005: GTA 6 update 1.005 fixes memory leak on Xbox", text)
        self.assertIn("NEW PATCH HEADLINE 1.006: GTA 6 PS5 Pro patch 1.006 boosts FPS while PC players wait", text)
        self.assertEqual(text.count("NEW PATCH HEADLINE"), 3)
        self.assertNotIn("PC NOISE", text)
        self.assertEqual(store["versions"], ["1.004", "1.005", "1.006"])  # reaches patch_version_warnings

    def test_dotted_version_patch_headlines_print_in_main(self):
        when = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
        rows = [{"title": t, "source": "Outlet", "link": None, "when": when} for t in (
            "GTA 6 update 1.0.4 patch notes: PC version still missing",
            "GTA 6 update 1.0.4 fixes crashes, no word on PC version")]
        text, _ = self._main(rows, {"versions": ["1.004"], "headlines": []})
        for r in rows:
            self.assertIn("NEW PATCH HEADLINE: " + r["title"], text)
        self.assertNotIn("PC NOISE", text)

    def test_dec24_spanish_and_introducing_headlines_are_leads(self):
        for h in ("Introducing Grand Theft Auto VI Online", "GTA 6 Online beta starts February 12",
                  "GTA 6 Online ya tiene fecha oficial", "Rockstar anuncia GTA 6 Online",
                  "Rockstar presenta el multijugador de GTA 6"):
            self.assertTrue(patchwatch.online_lead(h), h)
        for h in ("GTA 6 llega a PC: fecha oficial", "Rockstar confirma GTA 6 para PC", "GTA VI en PC: anuncian fecha"):
            self.assertTrue(patchwatch.pc_lead(h), h)
            self.assertFalse(patchwatch.pc_noise(h), h)
        for h in ("Descarga GTA 6 para PC gratis", "Versión no oficial de GTA 6 para PC", "GTA 6 PC: se filtra la versión filtrada"):
            self.assertTrue(patchwatch.pc_noise(h), h)
            self.assertFalse(patchwatch.pc_lead(h), h)
        self.assertFalse(patchwatch.online_lead("Best GTA 6 cars to buy online"))

    def test_dec24_a_handled_pc_change_stops_repeating_and_a_new_one_speaks(self):
        rec = {"checked": "2027-03-02T02:04-05:00", "status": "change", "changes": ["buy block names PC"], "problems": []}
        self.assertIn("PC OFFICIAL CHANGE", patchwatch.pc_lines(rec)[0])
        done = {"date": "2027-03-01", "note": "guides updated", "changes": ["buy block names PC"]}
        self.assertEqual(patchwatch.pc_lines(rec, done),
                         ["PC STATUS: the official change is handled since 2027-03-01 (guides updated)"])
        rec["changes"].append("buy block names Steam")
        self.assertIn("PC OFFICIAL CHANGE: buy block names Steam", "\n".join(patchwatch.pc_lines(rec, done)))

    def test_a_lead_prints_once_across_two_nights(self):
        """Dec 23 review: the store was cut alphabetically to 300 titles, so a new title sorting before
        'GTA 6 Update...' was dropped as soon as it was saved and the same PC LEAD printed every night."""
        when = dt.datetime(2026, 12, 22, 12, 0, tzinfo=dt.timezone.utc)
        full = [f"GTA 6 Update {i:03d} notes" for i in range(300)]  # a full legacy store (alphabetical, 300 titles)
        rows = [{"title": t, "source": "Outlet", "link": None, "when": when} for t in (
            "GTA 6 PC release date announced for November 2027 with DLSS 4 and RTX support",
            "GTA 6 PC confirmed: NVIDIA partners for launch",
            "Report: GTA 6 PC version coming in early 2027",
            "GTA 6 patch 1.004.000 fixes fishing payouts")]
        text, store = self._main(rows, {"versions": [], "headlines": full})
        self.assertEqual(text.count("PC LEAD (headline only, not a fact)"), 3)
        self.assertEqual(text.count("NEW PATCH HEADLINE"), 1)
        self.assertEqual(store["headlines"][:300], full)  # old titles first, in their order
        self.assertEqual(store["headlines"][300:], [r["title"] for r in rows])  # tonight's, in feed order
        self.assertEqual([h["title"] for h in store["pc"]["headline_leads"]], [r["title"] for r in rows[:3]])
        self.assertEqual(store["pc"]["headline_leads"][0], {"title": rows[0]["title"], "source": "Outlet",
                                                            "date": "2026-12-22"})
        text2, store2 = self._main(rows, store)  # night 2: the same rows are still in the 7-day feed
        self.assertNotIn("PC LEAD (headline only", text2)
        self.assertNotIn("NEW PATCH HEADLINE", text2)  # accepted: an early-sorting patch title prints once too
        self.assertIn("QUIET: no new GTA 6 patch headlines", text2)
        self.assertEqual(store2["headlines"], store["headlines"])
        self.assertEqual(store2["pc"]["headline_leads"], [])
        many = [f"t{i}" for i in range(700)]  # the newest 600 stay
        _, store3 = self._main([], {"versions": [], "headlines": many})
        self.assertEqual(store3["headlines"], many[-600:])

    def test_a_crashing_pc_check_never_stops_the_patch_watch(self):
        rows = [{"title": "GTA 6 patch 1.004.000 fixes fishing payouts", "source": "Outlet", "link": None, "when": None}]
        with tempfile.TemporaryDirectory() as td, \
                mock.patch.object(patchwatch, "STORE", Path(td) / "patches.json"), \
                mock.patch.object(patchwatch, "pc_status", side_effect=RuntimeError("bug")), \
                mock.patch.object(patchwatch, "fetch", return_value=rows), \
                mock.patch.object(patchwatch, "booked", return_value=[]), \
                mock.patch("studio.officialwatch.status", return_value=OFFICIAL), \
                mock.patch("studio.site_stale.patch_version_warnings", return_value=[]):
            patchwatch.STORE.write_text(json.dumps({"versions": [], "headlines": [],
                                                    "pc": {"last_ok": {"date": "2026-12-22", "status": "no change"}}}))
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(patchwatch.main([]), 0)
            store = json.loads(patchwatch.STORE.read_text())
        self.assertIn("NEW PATCH HEADLINE 1.004.000", out.getvalue())
        self.assertIn("PC STATUS: unavailable (PC check failed (RuntimeError)); last complete read 2026-12-22", out.getvalue())
        self.assertEqual(store["pc"]["status"], "unavailable")


if __name__ == "__main__":
    unittest.main()
