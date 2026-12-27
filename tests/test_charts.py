import json
import subprocess

from studio import charts
from studio.vice import rights, viewcheck

BARS = {"type": "bars", "items": [["IShowSpeed", 68.7], ["CarryMinati", 18.1]], "unit": "M", "note": "test"}
VS = {"type": "counter", "value": 3.79, "prefix": "$", "unit": "B", "label": "GTA 6",
      "vs": {"value": 800, "prefix": "$", "unit": "M", "label": "GTA 5"}}


def test_frames_are_full_size_and_count_up():
    base = charts._backdrop(108, 192, 1)
    early, done = charts.bars_frame(base, BARS, 0.1, 108, 192), charts.bars_frame(base, BARS, 3.0, 108, 192)
    assert early.size == done.size == (108, 192)
    assert early.tobytes() != done.tobytes()  # the bars grow
    assert charts.counter_frame(base, VS, 2.0, 108, 192).size == (108, 192)


def test_number_format():
    assert charts._fmt(68.7, 1, "", "M") == "68.7M"
    assert charts._fmt(800, 0, "$", "M") == "$800M"
    assert charts._fmt(68716978, 0) == "68,716,978"


def test_render_writes_a_video(tmp_path):
    out = charts.render(BARS, 0.4, 108, 192, tmp_path / "c.mp4")
    frames = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                             "stream=nb_read_frames", "-of", "csv=p=0", str(out)], capture_output=True, text=True)
    assert int(frames.stdout.strip()) == 12  # 0.4 s at 30 fps


def test_chart_opening_counts_as_motion():
    ep = {"short": [{"headline": "68M", "text": "One stream, sixty eight million views.", "chart": BARS}]}
    assert viewcheck.check(ep)[0] == []


def test_rights_gate_sees_shots_and_multi_short_episodes():
    ep = {"shorts": [{"id": "news", "segments": [{"text": "x", "shots": [{"media": "../media/not-registered.mp4"}]}]}]}
    checked = json.dumps(rights.check_episode(ep))
    assert "not-registered" in checked


def test_own_chart_frames_never_count_as_repost():
    from studio.vice import dedupe
    same = "-".join(["0f0f0f0f0f0f0f0f"] * 10)
    assert dedupe.overlap(same, same) == 1.0  # a real repost still matches fully
    assert dedupe.overlap(same, same, own=set(range(8))) == 0.2  # 8 of 10 frames are our charts
    assert not dedupe.is_repost(same, same, own=set(range(8)))
    assert dedupe.is_repost(same, same)


LINE = {"type": "line", "items": [["GTA 3\n2001", 95], ["GTA 5\n2013", 86], ["GTA 6\n2026", 80]], "prefix": "$",
        "floor": 70, "note": "Launch price in Oct 2026 dollars; axis starts at $70"}


def test_line_chart_draws_itself():
    base = charts._backdrop(108, 192, 2)
    early, done = charts.line_frame(base, LINE, 0.2, 108, 192), charts.line_frame(base, LINE, 3.0, 108, 192)
    assert early.size == done.size == (108, 192)
    assert early.tobytes() != done.tobytes()
    assert charts.DRAW["line"] is charts.line_frame


def test_spanish_chart_text_and_layout_repeat_warnings():
    seg = {"headline": "99", "text": "Only two games scored ninety nine.", "text_es": "Solo dos juegos.",
           "chart": {"type": "counter", "value": 99, "label": "GTA 6 on Metacritic"}}
    ep = {"short": [seg]}
    warns = viewcheck.check(ep, recent=[("other-short", ("counter",))])[1]
    assert any(w.startswith("spanish:") for w in warns)
    assert any(w.startswith("layout:") for w in warns)
    seg["chart_es"] = dict(seg["chart"], label="GTA 6 en Metacritic")
    warns = viewcheck.check(ep, recent=[("other-short", ("bars",))])[1]
    assert not any(w.startswith(("spanish:", "layout:")) for w in warns)


def test_flop_review_skips_campaign_clips_and_young_shorts():
    import datetime as dt
    from studio import flops
    now = dt.datetime(2026, 11, 24, 12, tzinfo=dt.timezone.utc)
    vids = [{"id": "a", "title": "GTA 6 tip #GTA6 #Shorts", "published": "2026-11-21T12:00:00Z", "views": 12,
             "seconds": 20, "short": True, "status": {}},
            {"id": "b", "title": "LACY vs a shark #LACY #GTA6", "published": "2026-11-21T12:00:00Z", "views": 3,
             "seconds": 15, "short": True, "status": {}},
            {"id": "c", "title": "GTA 6 new #GTA6 #Shorts", "published": "2026-11-23T12:00:00Z", "views": 4,
             "seconds": 15, "short": True, "status": {}},
            {"id": "d", "title": "GTA 6 hit #GTA6 #Shorts", "published": "2026-11-21T12:00:00Z", "views": 900,
             "seconds": 15, "short": True, "status": {}}]
    found, kept = flops.review(vids, {}, now=now)
    assert [f["id"] for f in found] == ["a"]
    assert [v["id"] for v, _ in kept] == ["b"]


def test_stale_chart_note_dates():
    import datetime as dt
    ep = {"short": [{"text": "x", "chart": {"type": "bars", "items": [["a", 1]], "note": "YouTube counts, Nov 22"},
                     "chart_es": {"type": "bars", "items": [["a", 1]], "note": "Vistas, 22 de nov."}}]}
    assert viewcheck.stale_charts(ep, today=dt.date(2026, 11, 23)) == []
    warns = viewcheck.stale_charts(ep, today=dt.date(2026, 11, 25))
    assert len(warns) == 1 and "Nov 22" in warns[0]
    assert viewcheck.note_dates("Metascore, bars start at 90", dt.date(2026, 11, 25)) == []


def test_quote_card_reveals_words_then_speaker():
    q = {"type": "quote", "text": "We did not have unlimited money or time", "pink": ["unlimited"], "who": "Someone"}
    base = charts._backdrop(108, 192, 3)
    early, done = charts.quote_frame(base, q, 0.3, 108, 192), charts.quote_frame(base, q, 3.0, 108, 192)
    assert early.size == done.size == (108, 192) and early.tobytes() != done.tobytes()
    assert charts.DRAW["quote"] is charts.quote_frame
    ep = {"short": [{"text": "x", "text_es": "y", "chart": q}]}
    assert any(w.startswith("spanish:") for w in viewcheck.check(ep, recent=[])[1])


def test_list_and_text_cards_and_no_footage_rule():
    base = charts._backdrop(108, 192, 5)
    lst = {"type": "list", "items": [["Pool", "IN"], ["Darts", "CUT"]]}
    assert charts.list_frame(base, lst, 0.1, 108, 192).tobytes() != charts.list_frame(base, lst, 3, 108, 192).tobytes()
    assert charts.text_frame(base, {"type": "text", "text": "Darts or a better game?"}, 3, 108, 192).size == (108, 192)
    ep = {"short": [{"text": "GTA 6 has no darts.", "chart": lst},
                    {"text": "Tell me.", "shots": [{"media": "../media/trailer/x.mp4"}]}]}
    assert any(b.startswith("footage:") for b in viewcheck.check(ep, recent=[])[0])
    ep["short"][1] = {"text": "Tell me.", "chart": {"type": "text", "text": "Darts or a better game?"}}
    assert not any(b.startswith("footage:") for b in viewcheck.check(ep, recent=[])[0])


def test_quiz_card_counts_down_then_reveals():
    base = charts._backdrop(108, 192, 9)
    q = {"type": "quiz", "tag": "1/3", "q": "Who voiced Tommy Vercetti?", "options": ["A", "B", "C"], "answer": 1}
    asked, later = charts.quiz_frame(base, q, 0.8, 108, 192), charts.quiz_frame(base, q, 2.5, 108, 192)
    shown = charts.quiz_frame(base, dict(q, reveal=True), 0.5, 108, 192)
    assert asked.tobytes() != later.tobytes() != shown.tobytes()
    ep = {"short": [{"text": "x", "text_es": "y", "chart": q}]}
    assert any(w.startswith("spanish:") for w in viewcheck.check(ep, recent=[])[1])


def _contrast(c1, c2):
    def lum(c):
        v = [x / 255 for x in c[:3]]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    a, b = sorted((lum(c1), lum(c2)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def test_list_label_stays_clear_of_its_tag_pill():
    """Dec 22 (audit RV-5): '1. Llama a Paradise Taxi' ran under the 'SÍ' pill (the final 'i' was hidden) on the
    ES fast-travel Short. The label now shrinks to fit left of its pill."""
    import numpy as np
    from studio import brand
    w, h = 1080, 1920
    spec = {"type": "list", "title": "VIAJE RÁPIDO", "locale": "es", "items": [
        ["1. Llama a Paradise Taxi", "SÍ"], ["2. Elige el destino", "SÍ"], ["3. Paga para saltar", "$100"]]}
    a = np.asarray(charts.list_frame(charts._backdrop(w, h, 1), spec, 60.0, w, h))
    x0, y0, x1, y1 = charts._region(w, h)
    title_h = int(brand.font(brand.HEADLINE_FONT, int(w * 0.05)).getbbox("A")[3] * 1.5)
    row = (y1 - y0 - title_h) / 3
    band = a[int(y0 + title_h + row * 0.2):int(y0 + title_h + row * 0.8)]
    cyan = np.nonzero(np.all(band == np.array(brand.CYAN, np.uint8), axis=2))[1]
    white = np.nonzero(np.all(band == np.array(brand.WHITE, np.uint8), axis=2))[1]
    assert cyan.min() - white[white < cyan.min()].max() >= int(w * 0.01)  # a visible gap before the pill
    assert charts.list_cuts(spec) == []
    # a tag so wide that no label size fits is reported (drawn cut with "…") instead of hiding under the pill
    wide = {"type": "list", "title": "TRACKER", "items": [["Standard", "PAY 'N' SPRAY, CH. 3+"],
                                                          ["Advanced", "AFTER RANDY'S MAMBA GT"]]}
    assert charts.list_cuts(wide) == ["Advanced"]
    _, w2 = viewcheck.check({"short_title": "GTA 6 tracker 2 kinds", "originality": "test", "short": [
        {"headline": "2 TRACKERS", "text": "Two trackers.", "chart": wide}]})
    assert any("'Advanced'" in x and "tag" in x for x in w2)


def test_map_source_line_is_readable_and_clear_of_the_series_badge():
    """Dec 22 (audit RV-2): the map card's source line (lavender, no plate) read at ~1.4:1 on the bright map and ran
    across the MAP SPOT / LUGAR badge (gyms 'MAP SPOT #30'). It now sits beside the badge on a dark plate."""
    import numpy as np
    w, h = 1080, 1920
    spec = {"type": "map", "at": "Key Lento", "label": "Jason's house", "n": 2, "spot": 30, "spot_lang": "en",
            "src": "GTABase · Shacknews · GamesRadar+ · Game8", "_dur": 2.0}
    frame = charts._source_line(charts.map_frame(None, spec, 1.9, w, h), spec, w, h)
    a = np.asarray(frame)
    txt = np.all(a == np.array((200, 190, 220), np.uint8), axis=2)
    ys, xs = np.nonzero(txt)
    assert len(xs) > 200
    # the badge as drawn (pink with a white outline from x 4.5% / y 26.2% of a Short)
    bx0, by0 = int(w * 0.045), int(h * 0.262)
    badge = a[by0:by0 + 80, bx0:bx0 + 280]
    assert np.all(badge == np.array((255, 31, 142), np.uint8), axis=2).mean() > 0.4  # badge intact
    assert not txt[by0:by0 + 80, bx0:bx0 + 290].any()  # no source text on the badge
    # contrast of the source text against what is right behind it (the plate)
    box = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].reshape(-1, 3)
    behind = np.median(box[~np.all(box == np.array((200, 190, 220), np.uint8), axis=1)], axis=0)
    assert _contrast((200, 190, 220), behind) >= 4.5
    # the 16:9 / no-badge placement keeps its plate too
    plain = charts._source_line(charts._backdrop(w, h, 2), {"type": "bars", "src": "VGC · Metacritic"}, w, h)
    assert plain.size == (w, h)


def test_a_missing_card_picture_stops_the_render(tmp_path):
    """Dec 27: a git sync during a render took two drawings away for a moment and the cards came out on the plain
    sunset without a word. A card that names a picture is never drawn without it."""
    import pytest
    card = {"type": "kinetic", "lines": ["HI"], "bg": "photo:media/art/no-such-picture.jpg"}
    with pytest.raises(FileNotFoundError, match="no-such-picture"):
        charts.render(card, 0.2, 108, 192, tmp_path / "k.mp4")
    with pytest.raises(FileNotFoundError, match="no-such-picture"):
        charts.still(card, 108, 192, tmp_path / "s.png")
