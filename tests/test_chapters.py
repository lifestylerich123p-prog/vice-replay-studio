"""YouTube chapter rules in the main-video renderer (Dec 8: a too-short chapter was dropped silently)."""
from studio.make_video import chapter_ts, youtube_chapters


def test_first_chapter_starts_at_zero_and_short_ones_are_reported():
    kept, dropped = youtube_chapters([(0.4, "Intro"), (12.0, "Three kinds"), (21.0, "Advanced"),
                                      (32.0, "Moses"), (41.5, "Pay 'n' Spray"), (49.0, "Randy")])
    assert kept == [(0.0, "Intro"), (12.0, "Three kinds"), (32.0, "Moses"), (49.0, "Randy")]
    assert dropped == [(21.0, "Advanced"), (41.5, "Pay 'n' Spray")]


def test_exactly_ten_seconds_is_kept():
    kept, dropped = youtube_chapters([(0.0, "A"), (10.0, "B"), (20.0, "C")])
    assert [n for _, n in kept] == ["A", "B", "C"] and dropped == []


def test_chapter_false_is_documented_in_the_renderer():
    # "chapter": false on a segment merges it into the previous chapter (no headline fallback)
    import inspect
    from studio import make_video
    src = inspect.getsource(make_video.build)
    assert 'seg.get("chapter") is not False' in src


def test_chapter_times_never_land_on_the_previous_sections_last_words():
    # Dec 8 review 3: floor() printed 1:21 for a cut at 81.99999 s and 1:36 for 96.85 s (the click heard the
    # previous section). The time is the first whole second at or after (cut - 0.45 s silent pad).
    assert chapter_ts(0.0) == "0:00"
    assert chapter_ts(81.99999) == "1:22"
    assert chapter_ts(96.85) == "1:37"
    assert chapter_ts(52.3) == "0:52"   # 0.3 s before the cut is inside the previous segment's silent pad
    assert chapter_ts(66.6) == "1:07"
    assert chapter_ts(60.45) == "1:00"
