"""YouTube chapter rules in the main-video renderer (Dec 8: a too-short chapter was dropped silently)."""
from studio.make_video import youtube_chapters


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
