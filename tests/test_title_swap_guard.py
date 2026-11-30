"""Owner Nov 30: no automatic title change on one view or a very small sample."""
from studio.title_swap import should_swap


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
