"""Location intelligence registry (owner Dec 1, Map Intelligence 2.0): statuses are re-computed from evidence, never
copied from a helper; coordinates and mechanics are judged apart; lineage removes independence; leads never count as
reliable; pins keep their stable ids."""
import json
import unittest
from pathlib import Path
from unittest import mock

from studio import locintel, sources

PAIRS = {"gamemapa.com": "gtabase.com"}


def fact(text, *urls, verdict="verified", axis=None):
    f = {"fact": text, "verdict": verdict,
         "evidence": [{"url": u, "quote": "a quote that is long enough", "support": "explicit"} for u in urls]}
    if axis:
        f["axis"] = axis
    return f


class Verify(unittest.TestCase):
    def test_only_a_page_we_read_can_remove_a_stamp(self):
        import tempfile
        from studio import sourcecheck
        stamp = {"at": "2026-12-01", "sha": "abc"}
        pages = {"https://a.com/x": ({"status": "bot-protected"}, ""), "https://b.com/x": ({"status": "readable", "sha": "n"}, "other words on the page"),
                 "https://c.com/x": ({"status": "readable", "sha": "n"}, "here is a quote that is long enough, yes")}
        f = fact("x", *pages)
        for e in f["evidence"]:
            e["quote_verified"] = dict(stamp)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(sourcecheck, "page_text", side_effect=lambda u, **k: pages[u]):
            p = Path(d) / "loc.json"
            p.write_text(json.dumps({"facts": [f]}))
            rows = locintel.verify([p], apply=True)
            a, b, c = json.loads(p.read_text())["facts"][0]["evidence"]
        self.assertEqual([r[2] for r in rows], [False, False, True])
        self.assertEqual(a["quote_verified"], stamp)       # unreadable: kept, old date
        self.assertNotIn("quote_verified", b)              # read, quote gone: removed
        self.assertEqual(c["quote_verified"]["sha"], "n")  # found: re-stamped


class Judge(unittest.TestCase):
    def judge(self, f, found=True):
        with mock.patch.object(locintel, "quote_ok", return_value=found):
            return locintel.judge_fact(f, {}, PAIRS)

    def test_two_independent_found_quotes_verify(self):
        j = self.judge(fact("Electric Fang Tattoo is in Vice City", "https://www.gtabase.com/a", "https://www.powerpyx.com/b"))
        self.assertEqual(j["verdict"], "verified")

    def test_helper_claim_is_not_trusted_without_found_quotes(self):
        j = self.judge(fact("X is in Vice City", "https://www.gtabase.com/a", "https://www.powerpyx.com/b"), found=False)
        self.assertEqual(j["verdict"], "not-found")

    def test_lineage_collapses_derived_site(self):
        j = self.judge(fact("X is in Hamlet", "https://www.gtabase.com/a", "https://gamemapa.com/b"))
        self.assertEqual(j["verdict"], "single-source")

    def test_official_page_alone_is_enough(self):
        j = self.judge(fact("X is in Vice City", "https://www.rockstargames.com/VI"))
        self.assertTrue(j["official"])
        self.assertEqual(j["verdict"], "verified")

    def test_relayed_evidence_does_not_count(self):
        f = fact("X is in Ambrosia", "https://www.gtabase.com/a", "https://egamers.io/b")
        f["evidence"][1]["relays"] = "GTABase"
        self.assertEqual(self.judge(f)["verdict"], "single-source")


class SemanticSupport(unittest.TestCase):
    """Owner Dec 1 phase 2: a quote found on the page is not proof that it states the claim."""
    def judge(self, f):
        with mock.patch.object(locintel, "quote_ok", return_value=True):
            return locintel.judge_fact(f, {}, PAIRS)

    def test_partial_support_does_not_verify(self):
        f = fact("X is in Salton", "https://www.gtabase.com/a", "https://www.powerpyx.com/b")
        f["evidence"][1]["support"] = "partial"
        self.assertEqual(self.judge(f)["verdict"], "partial")

    def test_unrated_support_does_not_verify(self):
        f = fact("X is in Salton", "https://www.gtabase.com/a", "https://www.powerpyx.com/b")
        for e in f["evidence"]:
            e.pop("support")
        self.assertEqual(self.judge(f)["verdict"], "partial")

    def test_contradicting_quote_marks_conflict(self):
        f = fact("X is in Salton", "https://www.gtabase.com/a", "https://www.powerpyx.com/b")
        f["evidence"][0]["support"] = "contradicts"
        self.assertEqual(self.judge(f)["verdict"], "conflicting")

    def test_owner_axes_map(self):
        self.assertEqual(locintel.axis_of({"fact": "x", "axis": "area"}), "location")
        self.assertEqual(locintel.axis_of({"fact": "x", "axis": "functionality"}), "mechanic")


class Status(unittest.TestCase):
    def j(self, axis, verdict, official=False):
        return {"axis": axis, "verdict": verdict, "official": official}

    def test_district_precision_needed_for_corroborated(self):
        facts = [self.j("location", "verified")]
        self.assertEqual(locintel.status_from(facts, "district")[0], "INDEPENDENTLY_CORROBORATED")
        self.assertEqual(locintel.status_from(facts, "region")[0], "APPROXIMATE")

    def test_conflict_beats_corroboration(self):
        facts = [self.j("location", "verified"), self.j("location", "conflicting")]
        self.assertEqual(locintel.status_from(facts, "district")[0], "CONFLICTING")

    def test_mechanic_is_judged_separately(self):
        facts = [self.j("location", "verified"), self.j("mechanic", "single-source")]
        self.assertEqual(locintel.status_from(facts, "district"), ("INDEPENDENTLY_CORROBORATED", "COMMUNITY_REPORTED"))

    def test_lead_only_is_community_reported_or_unverified(self):
        self.assertEqual(locintel.status_from([self.j("location", "single-source")], "district")[0], "COMMUNITY_REPORTED")
        self.assertEqual(locintel.status_from([], "district")[0], "UNVERIFIED")

    def test_outdated_flag_wins(self):
        self.assertEqual(locintel.status_from([self.j("location", "verified")], "district", outdated=True)[0], "OUTDATED")

    def test_axis_heuristic(self):
        self.assertEqual(locintel.axis_of({"fact": "Tattoos cost $250"}), "price")
        self.assertEqual(locintel.axis_of({"fact": "Unlocks after Chapter 2"}), "unlock")
        self.assertEqual(locintel.axis_of({"fact": "You can buy tattoos there"}), "mechanic")
        self.assertEqual(locintel.axis_of({"fact": "Electric Fang Tattoo is located in Vice City"}), "location")
        self.assertEqual(locintel.axis_of({"fact": "anything", "axis": "mechanic"}), "mechanic")


class Registry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = locintel.build(save=False)

    def test_every_pin_is_in_the_registry_with_its_stable_id(self):
        pins = json.load(open(locintel.ROOT / "site" / "map-pins.json"))["pins"]
        ids = {x["id"] for x in self.reg["locations"] if x["kind"] == "pin"}
        self.assertEqual(ids, {p["id"] for p in pins})

    def test_statuses_are_known_and_reliable_count_matches(self):
        for x in self.reg["locations"]:
            self.assertIn(x["status"], locintel.STATUSES, x["id"])
        s = self.reg["summary"]
        self.assertEqual(s["reliable"], sum(s["by_status"][k] for k in locintel.RELIABLE))

    def test_no_invented_coordinates(self):
        for x in self.reg["locations"]:
            if x["kind"] == "candidate":
                self.assertNotIn("x", x["coord"], x["id"])  # candidates have no position until we place them

    def test_official_places_are_official(self):
        for x in self.reg["locations"]:
            if x["kind"] == "pin" and x["category"] == "places":
                self.assertEqual(x["status"], "OFFICIAL_CONFIRMED", x["id"])


class TheDayIsMiamis(unittest.TestCase):
    def test_an_evening_build_never_prints_tomorrow(self):
        import datetime as dt
        from studio import locintel
        evening = dt.datetime(2026, 12, 28, 0, 30, tzinfo=dt.timezone.utc)   # 7:30 PM ET on Dec 27
        self.assertEqual(locintel.today_et(evening).isoformat(), "2026-12-27")
        self.assertNotIn("date.today()", (Path(locintel.__file__)).read_text())


if __name__ == "__main__":
    unittest.main()


class Offline(unittest.TestCase):
    def test_quote_ok_never_fetches(self):
        from studio import sourcecheck
        with mock.patch.object(sourcecheck, "fetch_raw", side_effect=AssertionError("network")):
            self.assertFalse(locintel.quote_ok({"url": "https://example.invalid/none", "quote": "nothing cached here at all"}, {}))

    def test_machine_stamp_counts(self):
        self.assertTrue(locintel.quote_ok({"url": "https://x.invalid/", "quote": "q" * 20,
                                           "quote_verified": {"at": "2026-12-01", "sha": "abc"}}, {}))


class Dec1Fixes(unittest.TestCase):
    """Found reviewing the first helper results: 'Pay' in Pay 'n' Spray isn't a price, counts aren't locations,
    'it exists' isn't 'where', and a helper's status is a ceiling."""
    def test_pay_n_spray_is_not_a_price(self):
        self.assertEqual(locintel.axis_of({"fact": "A Pay 'n' Spray is listed at Key Lento, Mariana County"}), "location")

    def test_counts_are_not_locations(self):
        self.assertEqual(locintel.axis_of({"fact": "There are 19 Pay 'n' Spray locations"}), "count")

    def test_edition_lock_is_unlock(self):
        self.assertEqual(locintel.axis_of({"fact": "Only Rideout Customs is Ultimate Edition exclusive"}), "unlock")

    def test_exists_in_a_named_place_is_a_location(self):
        self.assertEqual(locintel.axis_of({"fact": "A pawn shop named 'Hamlet Pawn' exists in Hamlet."}), "location")
        self.assertEqual(locintel.axis_of({"fact": "A tattoo parlour named 'Electric Fang' exists in GTA 6"}), "exists")

    def test_existence_alone_is_approximate(self):
        facts = [{"axis": "exists", "verdict": "verified", "official": True},
                 {"axis": "location", "verdict": "single-source", "official": False}]
        self.assertEqual(locintel.status_from(facts, "district")[0], "APPROXIMATE")  # exists; where is one source
        facts[0]["verdict"] = "single-source"
        self.assertEqual(locintel.status_from(facts, "district")[0], "COMMUNITY_REPORTED")

    def test_helper_claim_is_a_ceiling(self):
        self.assertEqual(locintel.stricter("INDEPENDENTLY_CORROBORATED", "APPROXIMATE"), "APPROXIMATE")
        self.assertEqual(locintel.stricter("APPROXIMATE", "INDEPENDENTLY_CORROBORATED"), "APPROXIMATE")
        self.assertEqual(locintel.stricter("INDEPENDENTLY_CORROBORATED", "CONFLICTING"), "CONFLICTING")
        self.assertEqual(locintel.stricter("UNVERIFIED", None), "UNVERIFIED")


class Incremental(unittest.TestCase):
    def test_video_discovery_is_one_call_and_dedupes(self):
        import tempfile
        from pathlib import Path
        calls = []

        def fake(endpoint, **kw):
            calls.append(kw["q"])
            return {"items": [{"id": {"videoId": "abc"}, "snippet": {"title": "t", "channelTitle": "c",
                                                                     "publishedAt": "2026-12-01T00:00:00Z"}}]}
        with tempfile.TemporaryDirectory() as d, \
                mock.patch.object(locintel, "STATE", Path(d) / "s.json"), \
                mock.patch.object(locintel, "VIDEOS", Path(d) / "v.json"):
            self.assertEqual(locintel.discover_videos(call=fake), ["abc"])
            self.assertEqual(locintel.discover_videos(call=fake), [])  # second run: no duplicate
            self.assertEqual(len(calls), 2)
            self.assertNotEqual(calls[0], calls[1])  # queries rotate
            v = json.loads((Path(d) / "v.json").read_text())["videos"]["abc"]
            self.assertIn("not inspected", v["visual_evidence"])

    def test_recheck_skips_blocked_hosts_and_settled_locations(self):
        reg = {"locations": [{"kind": "candidate", "status": "INDEPENDENTLY_CORROBORATED", "file": "x", "id": "a"}]}
        self.assertEqual(locintel.recheck_sources(reg), [])


class KeepWhenUnreadable(unittest.TestCase):
    """Maintenance Dec 7: 26 statuses flipped between containers because the page cache isn't shared; a status is
    never downgraded only because a source can't be read in this environment."""
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.d = tempfile.TemporaryDirectory()
        self.root = Path(self.d.name)
        (self.root / "r.json").write_text(json.dumps({"facts": [fact("x is in Vice Beach", "https://a.example/x")]}))

    def tearDown(self):
        self.d.cleanup()

    def run_guard(self, new, old, readable):
        locs = [{"id": "x", "file": "r.json", "status": new, "facts": ["new"]}]
        prev = {"x": {"id": "x", "status": old, "facts": ["old"]}}
        kept = locintel.keep_when_unreadable(locs, prev, self.root, readable=lambda e: readable)
        return locs[0], kept

    def test_unreadable_source_keeps_previous_status(self):
        x, kept = self.run_guard("COMMUNITY_REPORTED", "INDEPENDENTLY_CORROBORATED", readable=False)
        self.assertEqual((x["status"], x["facts"]), ("INDEPENDENTLY_CORROBORATED", ["old"]))
        self.assertEqual(len(kept), 1)

    def test_readable_sources_downgrade_on_evidence(self):
        x, kept = self.run_guard("COMMUNITY_REPORTED", "INDEPENDENTLY_CORROBORATED", readable=True)
        self.assertEqual((x["status"], kept), ("COMMUNITY_REPORTED", []))

    def test_conflict_and_upgrades_always_apply(self):
        self.assertEqual(self.run_guard("CONFLICTING", "INDEPENDENTLY_CORROBORATED", False)[0]["status"], "CONFLICTING")
        self.assertEqual(self.run_guard("INDEPENDENTLY_CORROBORATED", "COMMUNITY_REPORTED", False)[0]["status"],
                         "INDEPENDENTLY_CORROBORATED")
