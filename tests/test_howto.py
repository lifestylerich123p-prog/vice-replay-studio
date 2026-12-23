"""studio.howto commands (owner Dec 23, decision howto-daily-dec23): status / plan / fill / learn.

Offline: every input is a fake (config, queue, gate records, registries, episodes, snapshots, Analytics, the reserve
module); nothing here reads or writes the live queue, gate store, registries or reserves."""
import datetime as dt
import json
import types

import pytest

from studio import howto

ET = howto.ET
NOW = dt.datetime(2026, 12, 24, 9, 0, tzinfo=ET)


def cfg(on=True, en=("12:00 PM",), es=("4:00 PM",), minimum=7):
    return {"auto_publish": {"on": True, "slots": ["8:00 AM", "6:00 PM"], "howto_slots": list(en)},
            "auto_publish_es": {"on": True, "slots": ["12:30 PM", "7:00 PM"], "howto_slots": list(es)},
            "howto": {"on": on, "category": "how-to", "per_day": 1, "reserve_minimum": {"en": minimum, "es": minimum}}}


@pytest.fixture
def eps(tmp_path):
    d = tmp_path / "episodes"
    d.mkdir()

    def add(slug, category="how-to", **kw):
        (d / f"{slug}.json").write_text(json.dumps(dict({"slug": slug, "category": category}, **kw)))
    add("ht-car", family="vehicles")
    add("ht-car2", family="vehicles")
    add("ht-money", family="money")
    add("ht-plain")
    add("map-spot", category="location")
    add("news-thing", category=None)
    return d


# ---- the shared definitions keep their behaviour ------------------------------------------------------------------

def test_shared_definitions_unchanged():
    assert howto.settings({}) == {"on": False, "category": "how-to", "categories": ["how-to"], "per_day": 1, "since": None,
                                  "reserve_minimum": {"en": 7, "es": 7}}
    assert howto.howto_slots("en", cfg(on=False)) == []
    assert howto.howto_slots("en", cfg()) == ["12:00 PM"] and howto.howto_slots("youtube-es", cfg()) == ["4:00 PM"]
    assert howto.is_howto({"category": "How-To "}, cfg()) and not howto.is_howto({"category": "tutorial"}, cfg())  # how-to only
    both = dict(cfg(), howto=dict(cfg()["howto"], categories=["how-to", "tutorial"]))
    assert howto.is_howto({"category": "tutorial"}, both) and not howto.is_howto({"category": "location"}, both)
    # a How-To time that is also a routine time stays routine everywhere (the gate does the same)
    assert howto.howto_slots("es", cfg(es=("12:30 PM", "4:00 PM"))) == ["4:00 PM"]
    assert howto.lang_of("youtube-es") == "es" and howto.lang_of("youtube-en") == "en"


# ---- status ---------------------------------------------------------------------------------------------------------

def _queue():
    return {"items": [
        {"slug": "ht-car", "item": "short", "en": ["2026-12-24", "12:00 PM"]},
        {"slug": "news-thing", "item": "short", "es": ["2026-12-25", "4:00 pm"]},     # a non-How-To, odd spelling
        {"slug": "map-spot", "item": "short", "en": ["2026-12-25", "8:00 AM"]},       # routine slot: not a How-To slot
        {"slug": "long", "item": "main", "en": ["2026-12-26", "12:00 PM"]},          # not a Short
    ]}


def test_status_rows_gaps_gate_and_missing_counts(eps):
    appr = {"ht-car:short:youtube-en": {"state": "AUTO_APPROVED", "publish": ["2026-12-24", "12:00 PM"]}}
    st = howto.status(days=3, now=NOW, config=cfg(), queue=_queue(), approvals=appr,
                      registries={"en": {}, "es": {}}, counts={"en": 7, "es": None}, episodes=eps)
    en, es = st["langs"]["en"], st["langs"]["es"]
    assert en["times"] == ["12:00 PM"] and [r["date"] for r in en["rows"]] == ["2026-12-24", "2026-12-25", "2026-12-26"]
    assert en["rows"][0]["slug"] == "ht-car" and en["rows"][0]["howto"] and en["rows"][0]["gate"] == "AUTO_APPROVED"
    assert en["gaps"] == ["2026-12-25 12:00 PM", "2026-12-26 12:00 PM"]   # a main video is not a Short booking
    assert es["rows"][1]["slug"] == "news-thing" and es["rows"][1]["howto"] is False
    assert es["reserves"] is None
    text = "\n".join(st["problems"])
    assert "EN: empty How-To slot within 3 days" in text and "ES: a non-How-To holds a How-To slot" in text
    assert "ES: How-To reserves not countable" in text and "EN: How-To reserves" not in text
    out = howto.status_text(st)
    assert "How-To reserves: n/a eligible" in out and "0 eligible" not in out and "NOT A HOW-TO" in out


def test_status_slot_times_come_from_config(eps):
    st = howto.status(days=1, now=NOW, config=cfg(en=("1:15 PM",)), queue={"items": []}, approvals={},
                      registries={"en": {}, "es": {}}, counts={"en": 9, "es": 9}, episodes=eps)
    assert [r["time"] for r in st["langs"]["en"]["rows"]] == ["1:15 PM"]


def test_status_gate_record_for_another_slot_is_named():
    assert "not this slot" in howto._gate_state({"state": "AUTO_APPROVED", "publish": ["2027-02-06", "12:30 PM"]},
                                                 "2026-12-24", "12:00 PM")
    assert howto._gate_state(None, "2026-12-24", "12:00 PM") == "not evaluated"


def test_status_past_slots_and_reserve_shortfall(eps):
    late = dt.datetime(2026, 12, 24, 13, 0, tzinfo=ET)   # after the EN slot, before the ES one
    st = howto.status(days=2, now=late, config=cfg(), queue={"items": []}, approvals={},
                      registries={"en": {}, "es": {}}, counts={"en": 3, "es": 7}, episodes=eps)
    assert st["langs"]["en"]["rows"][0]["past"] and not st["langs"]["es"]["rows"][0]["past"]
    assert st["langs"]["en"]["gaps"] == ["2026-12-25 12:00 PM"]
    assert "EN: How-To reserves 3 < minimum 7" in st["problems"]


def test_status_off_has_no_problems(eps):
    st = howto.status(days=3, now=NOW, config=cfg(on=False), queue={"items": []}, approvals={},
                      registries={"en": {}, "es": {}}, episodes=eps)
    assert st["problems"] == [] and "OFF" in howto.status_text(st)


def test_status_check_exit_code(monkeypatch, capsys):
    base = {"on": True, "days": 7, "reserves_from": "x", "problems": [],
            "langs": {lang: {"times": [], "rows": [], "reserves": 7, "reserve_minimum": 7} for lang in ("en", "es")}}
    monkeypatch.setattr(howto, "status", lambda days=7: dict(base))
    howto.main(["status", "--check"])   # no problem: returns
    monkeypatch.setattr(howto, "status", lambda days=7: dict(base, problems=["EN: empty How-To slot"]))
    with pytest.raises(SystemExit) as e:
        howto.main(["status", "--check"])
    assert e.value.code == 1
    howto.main(["status"])   # without --check a problem only prints
    assert "EN: empty How-To slot" in capsys.readouterr().out


def test_reserve_counts_prefers_reserve_module_then_fresh_check(tmp_path, eps):
    mod = types.SimpleNamespace(howto_counts=lambda: {"en": {"a", "b"}, "es": 3})
    assert howto.reserve_counts(NOW, cfg(), eps, mod)[0] == {"en": 2, "es": 3}
    check = tmp_path / "reserve-check.json"
    check.write_text(json.dumps({"at": (NOW - dt.timedelta(hours=2)).isoformat(),
                                 "eligible": {"en": ["ht-car", "map-spot", "ht-money"], "es": []}}))
    have, src = howto.reserve_counts(NOW, cfg(), eps, types.SimpleNamespace(), check)
    assert have == {"en": 2, "es": 0} and "last full reserve check" in src
    check.write_text(json.dumps({"at": (NOW - dt.timedelta(hours=30)).isoformat(), "eligible": {"en": ["ht-car"]}}))
    have, src = howto.reserve_counts(NOW, cfg(), eps, types.SimpleNamespace(), check)
    assert have == {"en": None, "es": None} and src.startswith("unavailable")   # unknown, never 0

    def boom():
        raise SystemExit("store unreadable")
    have, src = howto.reserve_counts(NOW, cfg(), eps, types.SimpleNamespace(howto_counts=boom), check)
    assert have["en"] is None and "howto_counts failed" in src


# ---- plan -------------------------------------------------------------------------------------------------------------

def test_is_howto_candidate():
    assert howto.is_howto_candidate({"key": "drift-how", "title_en": "Drift"})
    assert howto.is_howto_candidate({"key": "x", "title_en": "How to keep a stolen car in GTA 6"})
    assert howto.is_howto_candidate({"key": "y", "title_es": "Cómo subir la fuerza en GTA 6"})
    assert howto.is_howto_candidate({"key": "z", "family": "platform"})
    assert howto.is_howto_candidate({"key": "w", "category": "tutorial"})
    assert not howto.is_howto_candidate({"key": "sharks", "title_en": "GTA 6 shark location"})
    assert not howto.is_howto_candidate({"key": "map-scale", "title_en": "How big is GTA 6's map?"})


DOC = {"families": {"vehicles": {"keywords": ["car", "cars"]}, "money": {"keywords": ["money", "sell"]},
                    "map": {"keywords": ["map", "where"]}},
       "candidates": [
           {"key": "keep-car-how", "title_en": "How to keep a car in GTA 6", "family": "vehicles"},
           {"key": "sell-loot-how", "title_en": "How to sell loot in GTA 6", "title_es": "Cómo vender botín en GTA 6"},
           {"key": "drift-how", "title_en": "How to drift in GTA 6", "family": "howto"},
           {"key": "bank-vault-how", "title_en": "How to open a bank vault", "family": "howto"},
           {"key": "trunk-outfits", "title_en": "How to change outfits from your car", "family": "shopping"},
           {"key": "sharks", "title_en": "GTA 6 shark location", "family": "creatures"}],
       "es_backlog": [{"key": "es-only-how", "title_es": "Cómo pescar en GTA 6", "category": "tutorial"}]}


def _rows():
    def r(key, lang, gate, rv=50, score=60, cov=65):
        return {"key": key, "lang": lang, "gate": gate, "rank_value": rv, "score": score, "coverage_pct": cov}
    return [r("keep-car-how", "en", "READY", 30), r("sell-loot-how", "en", "READY", 40),
            r("drift-how", "en", "RESEARCH_REQUIRED (status idea)", 90), r("bank-vault-how", "en", "COVERED by gta6-bank-vault-how"),
            r("trunk-outfits", "en", "POSSIBLE DUPLICATE: check gta6-lucia-outfits"), r("sharks", "en", "READY", 99),
            r("sell-loot-how", "es", "NEEDS claim_status", 20), r("es-only-how", "es", "READY", 10)]


def test_plan_orders_ready_first_and_never_plans_duplicates():
    p = howto.plan(n=7, rows=_rows(), candidates_doc=DOC, learning={}, backlog={}, slugs={}, leads=0)
    en = p["en"]
    assert [t["key"] for t in en["topics"]] == ["sell-loot-how", "keep-car-how", "drift-how"]   # sharks isn't a How-To
    assert [t["tier"] for t in en["topics"]] == ["READY", "READY", "RESEARCH_REQUIRED"]
    assert en["excluded"] == {"COVERED": 1, "POSSIBLE DUPLICATE": 1}
    assert [t["key"] for t in p["es"]["topics"]] == ["es-only-how", "sell-loot-how"]
    assert p["es"]["topics"][1]["title"] == "Cómo vender botín en GTA 6"
    assert all("no How-To learning data" in t["learning"] for t in en["topics"])
    assert "only 3 scored How-To topic(s)" in howto.plan_text({"en": en}, 7)


def _learning(family, n, r72, r7d):
    return {"langs": {"en": {"families": {family: {"n_matched": n, "views_ratio": {"72h": r72, "7d": r7d}}}}}}


def test_plan_learning_moves_a_family_only_when_sustained():
    up = howto.plan(lang="en", rows=_rows(), candidates_doc=DOC, learning=_learning("vehicles", 9, 1.6, 1.3),
                    backlog={}, slugs={}, leads=0)["en"]["topics"]
    car = next(t for t in up if t["key"] == "keep-car-how")
    assert car["adjusted"] == 33.0 and car["learning"].startswith("sustained")
    prelim = howto.plan(lang="en", rows=_rows(), candidates_doc=DOC, learning=_learning("vehicles", 4, 3.0, 3.0),
                        backlog={}, slugs={}, leads=0)["en"]["topics"]
    car = next(t for t in prelim if t["key"] == "keep-car-how")
    assert car["adjusted"] == 30 and "preliminary (n=4 < 8" in car["learning"]


def test_learning_adjustment_rules():
    assert howto.learning_adjustment(_learning("m", 8, 0.5, 0.6), "en", "m")[0] == -howto.ADJUST
    assert howto.learning_adjustment(_learning("m", 8, 1.5, 0.6), "en", "m")[0] == 0.0       # 72 h and 7 d disagree
    assert howto.learning_adjustment(_learning("m", 12, 1.5, None), "en", "m")[0] == 0.0     # no 7 d comparison
    assert howto.learning_adjustment({}, "es", "m") == (0.0, "no How-To learning data for this family yet")


def test_backlog_leads_skip_covered_unsafe_and_non_howto():
    backlog = {"topics": {
        "drive": {"examples": ["gta 6 how to drive"], "langs": ["en"], "days": ["a", "b", "c"], "hits": {"a": 2},
                  "recurring": True},
        "rafa": {"examples": ["gta 6 where is rafa"], "langs": ["en"], "days": ["a", "b"], "recurring": True},
        "free copy": {"examples": ["gta 6 how to get it free"], "langs": ["en"], "days": ["a", "b"], "recurring": True,
                      "never_promote": True},
        "rob bank": {"examples": ["gta 6 how to rob bank"], "langs": ["en"], "days": ["a", "b"], "recurring": True,
                     "covered": True},
        "keep car": {"examples": ["gta 6 how to keep car"], "langs": ["en"], "days": ["a", "b"], "recurring": True},
        "guardar armas": {"examples": ["gta 6 como guardar armas"], "langs": ["es"], "days": ["a", "b"], "recurring": True},
        "once": {"examples": ["gta 6 how to swim"], "langs": ["en"], "days": ["a"], "recurring": False}}}
    leads = howto.backlog_leads("en", backlog, slugs={}, cands=DOC["candidates"])
    assert [x["topic"] for x in leads] == ["drive"]   # 'keep car' is a candidate already (keep-car-how)
    assert [x["topic"] for x in howto.backlog_leads("es", backlog, slugs={}, cands=[])] == ["guardar armas"]
    covered = howto.backlog_leads("en", backlog, slugs={"gta6-drive-how": {"en"}}, cands=[])
    assert [x["topic"] for x in covered] == ["keep car"]   # an English episode answers 'drive' now


# ---- fill -------------------------------------------------------------------------------------------------------------

class FakePlace:
    def __init__(self, refuse=()):
        self.calls, self.refuse = [], set(refuse)

    def __call__(self, slug, lang, slot=None):
        self.calls.append((slug, lang, slot))
        if slug in self.refuse:
            raise SystemExit(f"{slug}:{lang}: gate says BLOCKED for {slot}")
        return {"slot": slot.split(" ", 1), "state": "AUTO_APPROVED", "note": ""}


def _fill(eps, place, eligible, queue=None, preds=(), **kw):
    """fill run the day BEFORE NOW (Dec 23): its own day is held (no upload run left), Dec 24-26 are fillable."""
    res = howto.fill(days=3, now=NOW - dt.timedelta(days=1), place=place, eligible=eligible, config=cfg(),
                     queue=queue if queue is not None else {"items": []}, approvals={},
                     registries={"en": {}, "es": {}}, episodes=eps, preds=list(preds), learning={},
                     candidates_doc={}, reserves={}, **kw)
    for b in res["langs"].values():
        today = [e for e in b["entries"] if str(e.get("why", "")).startswith("today:")]
        assert len(today) <= 1 and all(e["slot"].startswith("2026-12-23") for e in today)
        b["entries"] = [e for e in b["entries"] if e not in today]
    return res


def test_fill_books_only_free_slots_with_exact_slot_strings(eps):
    place = FakePlace()
    q = {"items": [{"slug": "ht-car", "item": "short", "en": ["2026-12-24", "12:00 PM"]}]}
    res = _fill(eps, place, {"en": ["ht-money", "ht-plain"], "es": []}, queue=q, lang="en")
    assert place.calls == [("ht-money", "en", "2026-12-25 12:00 PM"), ("ht-plain", "en", "2026-12-26 12:00 PM")]
    first = res["langs"]["en"]["entries"][0]
    assert first == {"slot": "2026-12-24 12:00 PM", "result": "already booked", "slug": "ht-car", "why": "never displaced"}
    assert [e["result"] for e in res["langs"]["en"]["entries"]] == ["already booked", "booked", "booked"]


def test_fill_dry_run_never_calls_place(eps):
    place = FakePlace()
    res = _fill(eps, place, {"en": ["ht-money"], "es": ["ht-plain"]}, dry_run=True)
    assert place.calls == []
    en = res["langs"]["en"]["entries"]
    assert en[0]["result"] == "would book" and en[1]["result"] == "held"   # one reserve, three slots ahead
    assert "DRY RUN" in howto.fill_text(res)


def test_fill_refusal_is_held_with_reason_and_next_reserve_tried(eps):
    place = FakePlace(refuse={"ht-money"})
    preds = [{"at": "2026-12-20T10:00", "slug": "ht-money", "lang": "en", "score": 90, "coverage_pct": 100, "key": "k"}]
    res = _fill(eps, place, {"en": ["ht-money", "ht-plain"], "es": []}, preds=preds, lang="en")
    e = res["langs"]["en"]["entries"]
    assert e[0]["slug"] == "ht-plain" and e[0]["refused_first"][0]["slug"] == "ht-money"
    assert "BLOCKED" in e[0]["refused_first"][0]["why"]
    assert e[1]["result"] == "held" and "no eligible How-To reserve left" in e[1]["why"]

    everyone = FakePlace(refuse={"ht-money", "ht-plain"})
    e = _fill(eps, everyone, {"en": ["ht-money", "ht-plain"], "es": []}, lang="en")["langs"]["en"]["entries"]
    assert e[0]["result"] == "held" and len(e[0]["attempts"]) == 2 and "stays empty" in e[0]["why"]


def test_fill_ranks_by_prediction_then_avoids_the_neighbouring_family(eps):
    preds = [{"at": "2026-12-20T10:00", "slug": "ht-car2", "lang": "en", "score": 90, "coverage_pct": 100},
             {"at": "2026-12-20T10:00", "slug": "ht-money", "lang": "en", "score": 50, "coverage_pct": 100}]
    q = {"items": [{"slug": "ht-car", "item": "short", "en": ["2026-12-24", "12:00 PM"]}]}   # vehicles on Dec 24
    place = FakePlace()
    e = _fill(eps, place, {"en": ["ht-car2", "ht-money"], "es": []}, queue=q, preds=preds, lang="en")["langs"]["en"]["entries"]
    assert [x.get("slug") for x in e] == ["ht-car", "ht-money", "ht-car2"]   # Dec 25 not vehicles again; Dec 26 is fine
    only_cars = FakePlace()
    e = _fill(eps, only_cars, {"en": ["ht-car2"], "es": []}, queue=q, preds=preds, lang="en")["langs"]["en"]["entries"]
    assert e[1]["slug"] == "ht-car2" and "no other family available" in e[1]["family_note"]


def test_fill_uses_the_reserve_module_interfaces(eps):
    place = FakePlace()
    mod = types.SimpleNamespace(howto_eligible_slugs=lambda lang: {"ht-money"} if lang == "en" else set(), place=place,
                                STORE=eps / "none.json")
    res = howto.fill(days=1, now=NOW - dt.timedelta(days=1), config=cfg(), queue={"items": []}, approvals={},
                     registries={"en": {}, "es": {}}, episodes=eps, preds=[], learning={}, candidates_doc={}, reserve_mod=mod)
    assert place.calls == [("ht-money", "en", "2026-12-24 12:00 PM")]
    assert res["langs"]["en"]["pool_from"] == "studio.reserve.howto_eligible_slugs"
    assert res["langs"]["es"]["entries"][0]["result"] == "held"


def test_fill_off_does_nothing(eps):
    place = FakePlace()
    res = howto.fill(days=3, now=NOW, place=place, eligible={"en": ["ht-money"]}, config=cfg(on=False))
    assert place.calls == [] and res["on"] is False


# ---- learn ------------------------------------------------------------------------------------------------------------

PUB = dt.datetime(2026, 12, 1, 13, 0, tzinfo=dt.timezone.utc)


def _snaps(views):
    """Snapshots around 24 h / 72 h / 7 d for {vid: (v24, v72, v7d)}."""
    out = []
    for i, h in enumerate((24, 72, 168)):
        for dh in (-1, 1):
            out.append((PUB + dt.timedelta(hours=h + dh), {vid: v[i] for vid, v in views.items()}))
    return sorted(out, key=lambda x: x[0])


def _analytics(per_vid):
    def fn(vid, start, end):
        return dict(per_vid[vid]) if vid in per_vid else {"error": "no row"}
    fn.daily = lambda vid, published, hours: None
    fn.why = lambda vid, published, hours: "unavailable: test"
    return fn


def _learn_inputs():
    reg = {"en": {"V1": {"slug": "ht-car", "item": "short"}, "V2": {"slug": "ht-money", "item": "short"},
                  "V3": {"slug": "map-spot", "item": "short"}, "V4": {"slug": "news-thing", "item": "short"},
                  "V5": {"slug": "ht-plain", "item": "short"}},          # scheduled, not published yet
           "es": {}}
    audit = {"en": {"shorts": [{"id": v, "published": PUB.isoformat(), "visibility": "public"} for v in ("V1", "V2", "V3", "V4")]}}
    snaps = _snaps({"V1": (100, 200, 300), "V2": (50, 100, 150), "V3": (400, 400, 500), "V4": (200, 200, 300)})
    row = {"views": 100, "likes": 4, "comments": 1, "shares": 30, "averageViewPercentage": 80.0, "search_pct": 25.0}
    an = {"V1": row, "V2": dict(row, likes=9, comments=1, averageViewPercentage=60.0), "V3": dict(row, likes=1, comments=0),
          "V4": dict(row, likes=0, comments=0, search_pct=5.0)}
    appr = {"ht-plain:short:youtube-en": {"state": "SCHEDULED", "publish": ["2026-12-30", "12:00 PM"]}}
    return reg, audit, snaps, an, appr


def test_learn_matched_ages_families_and_comparison(eps):
    reg, audit, snaps, an, appr = _learn_inputs()
    now = PUB + dt.timedelta(days=10)
    res = howto.learn(now=now, analytics_for=lambda lang: _analytics(an), snaps=snaps, registries=reg, audit=audit,
                      approvals=appr, queue={"items": []}, episodes=eps, candidates_doc={}, preds=[], config=cfg())
    en = res["langs"]["en"]
    assert en["analytics_read"] and en["howto_published"] == 2
    assert [s["slug"] for s in en["skipped"]] == ["ht-plain"] and "scheduled" in en["skipped"][0]["why"]
    car = next(r for r in en["howtos"] if r["slug"] == "ht-car")
    assert car["ages"]["72h"]["views"] == 200 and car["ages"]["7d"]["views"] == 300
    assert car["ages"]["72h"]["engagement_per_1k"] == 50.0      # (likes 4 + comments 1) / 100 views; shares not in it
    assert car["ages"]["72h"]["pct_viewed"] == 80.0 and car["ages"]["72h"]["search_pct"] == 25.0
    assert set(en["families"]) == {"vehicles", "money"}
    allh, non = en["all_howto"], en["non_howto"]
    assert non["n"] == 2 and allh["n_matched"] == 2
    assert allh["summary"]["72h"]["views"] == {"median": 150.0, "n": 2}
    assert non["summary"]["72h"]["views"] == {"median": 300.0, "n": 2}
    assert allh["vs_non_howto"]["72h"]["views_ratio"] == 0.5
    assert allh["vs_non_howto"]["72h"]["search_pct_diff_pts"] == 10.0     # 25 vs median(25, 5) = 15
    assert en["families"]["vehicles"]["views_ratio"]["7d"] == 0.75
    assert allh["reading"].startswith("preliminary") and "never a cause" in res["rule"]
    assert "| all How-Tos | 2 (2) |" in howto.learn_text(res)


def test_learn_missing_data_is_none_never_zero(eps):
    reg, audit, snaps, an, appr = _learn_inputs()
    now = PUB + dt.timedelta(days=4)            # 7 d not reached; no Analytics at all
    res = howto.learn(now=now, offline=True, snaps=snaps, registries=reg, audit=audit, approvals=appr,
                      queue={"items": []}, episodes=eps, candidates_doc={}, preds=[], config=cfg())
    en = res["langs"]["en"]
    car = next(r for r in en["howtos"] if r["slug"] == "ht-car")
    assert car["ages"]["7d"] == {"status": "not reached"}
    assert car["ages"]["72h"]["pct_viewed"] is None and car["ages"]["72h"]["engagement_per_1k"] is None
    assert en["all_howto"]["summary"]["72h"]["pct_viewed"] == {"median": None, "n": 0}
    assert en["all_howto"]["vs_non_howto"]["7d"]["views_ratio"] is None
    assert not en["analytics_read"] and en["analytics"].startswith("unavailable")
    assert "n/a" in howto.learn_text(res)


def test_learn_no_published_howto_says_so(eps):
    res = howto.learn(now=NOW, offline=True, snaps=[], registries={"en": {}, "es": {}}, audit={}, approvals={},
                      queue={"items": []}, episodes=eps, candidates_doc={}, preds=[], config=cfg())
    assert res["langs"]["en"]["howto_published"] == 0 and "nothing to learn from (n=0)" in howto.learn_text(res)


def test_save_keeps_a_readout_with_analytics_over_one_without(tmp_path, eps):
    reg, audit, snaps, an, appr = _learn_inputs()
    path = tmp_path / "howto-learning.json"
    kw = dict(snaps=snaps, registries=reg, audit=audit, approvals=appr, queue={"items": []}, episodes=eps,
              candidates_doc={}, preds=[], config=cfg())
    good = howto.learn(now=PUB + dt.timedelta(days=10), analytics_for=lambda lang: _analytics(an), **kw)
    howto.save_learning(good, path)
    assert json.loads(path.read_text())["langs"]["en"]["analytics_read"] is True
    offline = howto.learn(now=PUB + dt.timedelta(days=11), offline=True, **kw)
    saved = howto.save_learning(offline, path)
    en = json.loads(path.read_text())["langs"]["en"]
    assert en["analytics_read"] is True and "kept the readout" in en["kept"] and saved["langs"]["en"]["kept"]
    assert not (tmp_path / "howto-learning.json.tmp").exists()


def test_episode_family_sources(eps):
    doc = {"families": {"vehicles": {"keywords": ["car"]}},
           "candidates": [{"key": "plates", "family": "vehicles", "covered_by": {"en": "ht-plain"}},
                          {"key": "dec1-lead-9", "family": "dec1-verified", "title_en": "GTA 6 money glitch"}]}
    assert howto.episode_family("ht-car", {"family": "vehicles"}, doc, []) == "vehicles"           # its own field
    assert howto.episode_family("ht-plain", {}, doc, []) == "vehicles"                               # covered_by
    assert howto.episode_family("gta6-car-wash", {}, doc, []) == "vehicles"                          # keywords
    assert howto.episode_family("gta6-whistle-how", {}, doc, []) == "unassigned"


def test_fill_never_books_today_after_the_upload_run(eps):
    """Review Dec 23: fill runs at 10:23 AM / 2:37 PM, after the day's only upload run (3:45 AM)."""
    place = FakePlace()
    res = howto.fill(days=1, now=NOW, place=place, eligible={"en": ["ht-money", "ht-plain"], "es": []}, config=cfg(),
                     queue={"items": []}, approvals={}, registries={"en": {}, "es": {}}, episodes=eps, preds=[],
                     learning={}, candidates_doc={}, reserves={}, lang="en")
    e = res["langs"]["en"]["entries"]
    assert e[0]["slot"] == "2026-12-24 12:00 PM" and e[0]["result"] == "held" and e[0]["why"].startswith("today:")
    assert place.calls == [("ht-money", "en", "2026-12-25 12:00 PM")]


def test_fill_slot_refusal_keeps_the_reserve_for_later_slots(eps):
    class SlotTaken(FakePlace):
        def __call__(self, slug, lang, slot=None):
            if slot.startswith("2026-12-24"):
                self.calls.append((slug, lang, slot))
                raise SystemExit(f"{slug}:{lang}: slot ['2026-12-24', '12:00 PM'] is held by someone-else")
            return super().__call__(slug, lang, slot)
    place = SlotTaken()
    e = _fill(eps, place, {"en": ["ht-money", "ht-plain"], "es": []}, lang="en")["langs"]["en"]["entries"]
    assert e[0]["result"] == "held" and len(e[0]["attempts"]) == 1          # the slot, not the reserve: stop trying it
    assert [x.get("slug") for x in e[1:]] == ["ht-money", "ht-plain"]       # both reserves still used later


def test_learn_routine_readout_and_untagged_howto_names(eps, monkeypatch):
    (eps / "gta6-focus-how-to-raise.json").write_text(json.dumps({"slug": "gta6-focus-how-to-raise"}))
    reg = {"en": {"v1": {"slug": "ht-money", "title": "t"}, "v2": {"slug": "map-spot", "title": "m"},
                  "v3": {"slug": "news-thing", "title": "n"}, "v4": {"slug": "gta6-focus-how-to-raise", "title": "f"}},
           "es": {}}
    pub = {"v1": "2026-12-25T12:00:00-05:00", "v2": "2026-12-20T08:00:00-05:00", "v3": "2026-12-26T08:00:00-05:00",
           "v4": "2026-12-22T08:00:00-05:00"}
    audit = {"en": {"shorts": [{"id": k, "published": v, "visibility": "public"} for k, v in pub.items()]}}
    monkeypatch.setattr(howto, "measure", lambda vid, at, now, snaps=None, analytics=None: {
        lab: {"views": 100 if vid == "v3" else 50, "pct_viewed": None, "search_pct": None, "engagement_per_1k": None}
        for lab in ("24h", "72h", "7d")})
    c = dict(cfg(), howto=dict(cfg()["howto"], since="2026-12-24"))
    res = howto.learn(now=dt.datetime(2027, 1, 5, 9, 0, tzinfo=ET), offline=True, snaps=[], registries=reg, audit=audit,
                      approvals={}, queue={"items": []}, episodes=eps, candidates_doc={}, preds=[], config=c)
    b = res["langs"]["en"]
    assert b["howto_published"] == 1
    assert any(x["slug"] == "gta6-focus-how-to-raise" and "no How-To category" in x["why"] for x in b["skipped"])
    rs = b["routine_since_howto_slot"]
    assert rs["before"]["n"] == 1 and rs["after"]["n"] == 1 and rs["after_vs_before"]["72h"]["views_ratio"] == 2.0
    assert "preliminary" in rs["reading"] and "routine Shorts since the How-To slot began" in howto.learn_text(res)


def test_malformed_and_lowercase_howto_times(tmp_path):
    c = cfg(en=("12:00PM", "1:30 pm", "8:00 am"))           # unreadable, lower case, and a routine time
    assert howto.howto_slots("en", c) == ["1:30 PM"]
    assert howto.is_howto_slot("en", "1:30 pm", c) and not howto.is_howto_slot("en", "8:00 AM", c)


def test_howto_reserve_minimum_is_zero_without_a_howto_slot(tmp_path):
    """Review Dec 23: with How-To off or no block, `reserve list --check` must behave exactly as before."""
    from studio import reserve
    (tmp_path / "config").mkdir()
    for c in ({"auto_publish": {"slots": ["8:00 AM"]}}, cfg(on=False), cfg(en=(), es=())):
        (tmp_path / "config" / "channel.json").write_text(json.dumps(c))
        assert reserve.howto_minimum(tmp_path) == {"en": 0, "es": 0}
    (tmp_path / "config" / "channel.json").write_text(json.dumps(cfg(es=())))
    assert reserve.howto_minimum(tmp_path) == {"en": 7, "es": 0}
