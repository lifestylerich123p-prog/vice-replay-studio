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


def test_autocomplete_counts_only_gta6_suggestions():
    rows = [{"slug": "gta6-black-panther-where", "tags": ["evergreen"], "why": {}}]
    fake = {"gta 6 black panther": ["gta 6 black panther location", "gta 5 black panther"],
            "gta 6 pantera negra": ["pantera negra gta 5"]}
    backlog.autocomplete(rows, suggest=lambda q, lang: fake.get(q, []), cache={})
    assert rows[0]["autocomplete"]["en"] == ["gta 6 black panther location"]


def test_proposals_need_every_field_and_one_primary():
    full = {k: "x" for k in backlog.PROPOSAL_FIELDS}
    full.update(key="a", demand={"type": "observed: YouTube autocomplete", "detail": "gta 6 white fox"}, primary="search-demand")
    probs, counts, share = backlog.check_proposals([full, dict(full, key="b", primary="connected-tutorial"),
                                                    {"key": "c", "primary": "both"}])
    assert not any(p.startswith("a:") or p.startswith("b:") for p in probs)
    assert any(p.startswith("c: missing") for p in probs) and any("primary must be one of" in p for p in probs)
    assert counts["search-demand"] == 1 and share["connected-tutorial"] == 50


def test_never_promote_topics_never_make_a_short_search_driven(tmp_path, monkeypatch):
    # Dec 23 (pc-coverage-dec23 review): a recurring scam/piracy topic is a record, never a player question
    import json
    learn = tmp_path / "content" / "learn"
    (tmp_path / "episodes").mkdir(parents=True)
    learn.mkdir(parents=True)
    (learn / "approved_queue.json").write_text(json.dumps({"items": [
        {"slug": "gta6-free-ps5-car", "en": ["2026-12-30", "8:00 AM"]},
        {"slug": "gta6-bowling-alley-where", "en": ["2026-12-31", "8:00 AM"]}]}))
    (learn / "topic-backlog.json").write_text(json.dumps({"topics": {
        "free ps5": {"recurring": True, "never_promote": "scam intent"},
        "bowling alley": {"recurring": True}}}))
    monkeypatch.setattr(backlog, "LEARN", learn)
    monkeypatch.setattr(backlog, "ROOT", tmp_path)
    import datetime as dt
    rows, _ = backlog.run(today=dt.date(2026, 12, 23))
    by = {r["slug"]: r for r in rows}
    assert "search-driven" not in by["gta6-free-ps5-car"]["tags"]
    assert by["gta6-bowling-alley-where"]["why"]["search-driven"] == "recurring question: 'bowling alley'"
