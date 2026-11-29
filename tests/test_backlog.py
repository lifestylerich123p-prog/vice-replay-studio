from studio import backlog


def test_kinds_and_freshness_risk():
    ep = {"short_title": "GTA 6 shoe store: where to buy shoes", "claims": [{"evidence": [{"type": "guide", "checked": "search-summary"}]}]}
    tags, why = backlog.classify({"slug": "gta6-shoe-store-where"}, ep, ["gta 6 shoe store"], [], {}, {"gta6-shoe-store-where"})
    assert tags == ["evergreen", "search-driven", "gameplay verification"]
    tags, _ = backlog.classify({"slug": "gta6-game-awards-record"}, {}, [], [], {}, set())
    assert tags[0] == "time-sensitive"
    tags, _ = backlog.classify({"slug": "gta6-skip-time-sleep"}, {"claims": [{"evidence": [{"type": "guide", "checked": "search-summary"}]}]},
                               [], [], {"gta6-skip-time-sleep": {"beginner-tutorials"}}, set())
    assert "connected tutorial" in tags and "gameplay verification" in tags
    tags, _ = backlog.classify({"slug": "gta6-cars-tier-list"}, {}, [], [], {}, set())
    assert "experimental" in tags
