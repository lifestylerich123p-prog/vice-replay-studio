"""Owner Nov 30: no automatic title change on one view or a very small sample."""
from pathlib import Path

from studio.title_swap import should_swap, video_kind


def test_one_view_never_triggers_a_swap():
    ok, why = should_swap(views=1, hours=48, vph=1 / 48, med=0.05, n=6)   # Nov 30 case: median pace ~0/h
    assert not ok and "sample too small" in why


def test_too_few_comparable_uploads():
    ok, why = should_swap(views=2, hours=48, vph=2 / 48, med=10, n=3)
    assert not ok and "comparable uploads" in why


def test_real_shortfall_swaps():
    ok, _ = should_swap(views=20, hours=48, vph=20 / 48, med=5, n=8)      # ~240 expected, got 20
    assert ok


def test_window_and_ceiling():
    assert not should_swap(views=5, hours=12, vph=0.4, med=5, n=8)[0]
    assert not should_swap(views=1500, hours=48, vph=31, med=80, n=8)[0]


def test_kind_comes_from_our_record_or_the_length_never_the_title():
    """Dec 29: a Short titled "... #GTA6" (no #Shorts) counted as a long video and set the long videos' median."""
    reg = {"a": {"item": "main"}, "b": {"item": "short"}, "c": {"item": "s2"}}
    assert video_kind("a", "PT45S", reg) == "long"
    assert video_kind("b", "PT45S", reg) == video_kind("c", "PT2M", reg) == "short"
    assert video_kind("x", "PT2M59S", reg) == video_kind("x", "PT3M", reg) == "short"   # uploaded by hand
    assert video_kind("x", "PT9M", reg) == video_kind("x", "PT1H2M", reg) == "long"
    src = (Path(__file__).resolve().parent.parent / "studio" / "title_swap.py").read_text()
    assert 'in x["snippet"]["title"].lower()' not in src
