import datetime as dt
import json
from pathlib import Path

from studio import openread as o

ROOT = Path(__file__).resolve().parent.parent
D = lambda s: dt.datetime.strptime(s, "%Y-%m-%d %I:%M %p").replace(tzinfo=dt.timezone.utc)


def ep(*charts, **k):
    return {"short": [{"chart": c} for c in charts], **k}


def test_lettering_over_the_next_cards_map_is_a_map():
    """L-first-frame-mislabelled: the label follows what the renderer draws, not the first card's own type."""
    hook = {"type": "kinetic", "bg": "photo:media/official/vice-city-01.jpg"}
    assert o.first_frame(ep(hook, {"type": "map"})) == "map"
    assert o.first_frame(ep(hook, {"type": "list"})) == "board"
    assert o.first_frame(ep(hook, {"type": "countdown"})) == "photo"
    assert o.first_frame(ep(hook, {"type": "map"}, payoff_hook=False)) == "photo"
    e = ep(hook, {"type": "map"})
    e["short"][0]["payoff"] = False
    assert o.first_frame(e) == "photo"
    assert o.first_frame(ep({"type": "kinetic", "bg": "photo:media/art/how-rum.jpg"}, {"type": "kinetic"})) == "drawing"
    assert o.first_frame({"short": [{"media": "x.mp4"}]}) == "footage"


def test_the_registered_pairs_are_what_they_say():
    exp = o.experiment()
    assert len(exp["pairs"]) == len({s for p in exp["pairs"] for s in (p["variant"], p["control"])}) / 2
    for p in exp["pairs"]:
        read = lambda s: json.loads((ROOT / "episodes" / f"{s}.json").read_text())
        assert o.first_frame(read(p["variant"])) == "drawing", p["variant"]
        assert o.first_frame(read(p["control"])) == "photo", p["control"]
        assert p["variant_slot"].split(" ", 1)[1] == p["control_slot"].split(" ", 1)[1]
        if (read(p["variant"]).get("short") or read(p["variant"])["segments"])[0].get("chart_es"):
            assert o.first_frame(read(p["variant"]), "es") != "drawing"  # the Spanish channel is not in this test


def test_rows_never_turn_a_missing_number_into_zero():
    exp = {"pairs": [{"variant": "a", "variant_slot": "2027-01-13 12:00 PM", "control": "b", "control_slot": "2027-01-12 12:00 PM"}]}
    reg = {"A": {"slug": "a"}, "B": {"slug": "b"}}
    pub = {"A": D("2027-01-13 12:00 PM"), "B": D("2027-01-12 12:00 PM")}
    got = o.rows(exp, reg, pub, lambda v, s, e: (200, 90) if v == "A" else (100, 40), dt.date(2027, 2, 2))
    assert got[0]["diff"] == 5.0 and got[0]["ratio"] == 2.0
    none = o.rows(exp, reg, pub, lambda v, s, e: None if v == "A" else (100, 40), dt.date(2027, 2, 2))[0]
    assert none["diff"] is None and none["variant_read"]["why"] == "unavailable"
    assert "read after" in o.rows(exp, reg, pub, lambda *a: (1, 1), dt.date(2027, 1, 14))[0]["variant_read"]["why"]
    moved = o.rows(exp, reg, {**pub, "A": D("2027-01-14 12:00 PM")}, lambda *a: (100, 40), dt.date(2027, 2, 2))[0]
    assert moved["diff"] is None and "pair dropped" in moved["variant_read"]["why"]


def test_verdict_follows_the_written_rule():
    side = {"why": None}
    r = lambda d: {"diff": d, "variant_read": side, "control_read": side}
    assert abs(o.t_p(2.228, 10) - .05) < .001
    assert o.verdict([r(x) for x in (9, 11, 10, 12, 8, 10, 11, 9, 10, 10, 10)], 11)["verdict"] == "WIN"
    assert o.verdict([r(x) for x in (-3, 2, -4, 1)], 11)["verdict"] == "STOP"
    assert o.verdict([r(x) for x in (12, -8, 9, 1)], 11)["verdict"].startswith("NOT PROVEN")
    wait = {"diff": None, "variant_read": {"why": "not public yet"}, "control_read": side}
    assert o.verdict([r(20), r(21), wait], 11)["verdict"] == "too early"
