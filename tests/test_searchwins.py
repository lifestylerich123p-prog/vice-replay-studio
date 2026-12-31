"""studio.searchwins: search and feed views per channel; unreadable videos stay 'unavailable', never 0."""
from studio import searchwins as s

ROWS = [{"id": "a", "title": "Bear", "published": "2026-12-10", "sources": {"YT_SEARCH": 1188, "SHORTS": 944, "EXT_URL": 43}},
        {"id": "b", "title": "News", "published": "2026-12-11", "sources": {"SHORTS": 100}},
        {"id": "c", "title": "Unread", "published": "2026-12-12", "sources": None}]


def test_unavailable_is_counted_apart_and_never_zero():
    r = s.summary(ROWS)
    assert (r["videos"], r["unavailable"]) == (3, 1)
    assert r["feed_median"] == 522 and r["feed_best"] == [944, 100]  # the unread video doesn't pull the median down


def test_shares_and_ranking():
    r = s.summary(ROWS)
    assert (r["search"], r["feed"], r["views"], r["search_pct"]) == (1188, 1044, 2275, 52)
    assert [t["id"] for t in r["top"]] == ["a"]  # a video nobody found by typing isn't listed


def test_a_channel_with_nothing_readable_says_unavailable():
    r = {**s.summary([ROWS[2]]), "terms_14d": []}
    assert r["search_pct"] is None and r["feed_median"] is None
    assert "ES: unavailable" in "\n".join(s.lines({"read": "2026-12-31", "channels": {"es": r}}))
