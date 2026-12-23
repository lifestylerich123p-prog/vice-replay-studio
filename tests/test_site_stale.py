from studio.site_stale import scan


def _page(root, rel, body):
    d = root / rel
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(f"<html><body>{body}</body></html>")


def test_flags_prelaunch_wording(tmp_path):
    _page(tmp_path, "guides/old", "<p>GTA 6 comes out on November 19, 2026.</p>")
    _page(tmp_path, "es/guias/vieja", "<p>GTA 6 sale el 19 de noviembre de 2026.</p>")
    _page(tmp_path, "guides/fresh", "<p>GTA 6 came out on November 19, 2026.</p>")
    pages = {p for p, _ in scan(tmp_path)}
    assert pages == {"guides/old/", "es/guias/vieja/"}


def test_page_with_update_note_is_skipped(tmp_path):
    _page(tmp_path, "guides/kept", '<div class="note update">GTA 6 is out.</div><p>GTA 6 comes out on November 19.</p>')
    assert scan(tmp_path) == []


def test_scripts_and_styles_are_ignored(tmp_path):
    _page(tmp_path, "x", "<script>var s='comes out on';</script><p>fine</p>")
    assert scan(tmp_path) == []


def test_freshness_flags_expired_old_deals_and_quiet_live(tmp_path):
    import datetime as dt
    import json
    from studio.site_stale import freshness
    (tmp_path / "site" / "guides").mkdir(parents=True)
    (tmp_path / "tools").mkdir()
    (tmp_path / "site" / "guides" / "deals.json").write_text(json.dumps({"slug": "deals", "expires": "2026-11-30"}))
    (tmp_path / "tools" / "site_guides.py").write_text('DEALS_CHECKED = "Nov 22"\n')
    (tmp_path / "site" / "live.json").write_text(json.dumps([{"time": "Nov 24, 6 AM ET", "html": "x"}]))
    assert freshness(tmp_path, today=dt.date(2026, 11, 24)) == []
    warns = freshness(tmp_path, today=dt.date(2026, 12, 1))
    assert len(warns) == 3 and "expired" in warns[0] and "Nov 22" in warns[1] and "live updates" in warns[2]


def _deal_page(tmp_path, text, **extra):
    import json
    g = tmp_path / "site" / "guides"
    g.mkdir(parents=True, exist_ok=True)
    (g / "d.json").write_text(json.dumps({"slug": "d", "expires": "2099-01-01", "lede": text, **extra}))
    return tmp_path


def test_offers_ended_needs_verified_end_dates(tmp_path):
    """Nov 30: a deal page said Cyber Monday offers ended on Cyber Monday itself, without checking each end date."""
    import datetime as dt
    from studio.site_stale import freshness
    today = dt.date(2026, 11, 30)
    for text in ("The Black Friday and Cyber Monday offers ended on Nov 30.", "Las ofertas de Cyber Monday terminaron el 30 nov."):
        root = _deal_page(tmp_path, text)
        assert any("without verified end dates" in w for w in freshness(root, today)), text
    ok = _deal_page(tmp_path, "Offers change daily; some may still be live and others may have ended: check the retailer.")
    assert not any("end dates" in w for w in freshness(ok, today))
    verified = _deal_page(tmp_path, "The PS Plus offer ended on Nov 30.", expiry_verified=["PlayStation Blog, read Nov 30"])
    assert not any("end dates" in w for w in freshness(verified, today))


def test_patch_pages_behind_or_inconsistent(tmp_path):
    import json
    from studio.site_stale import patch_version_warnings
    g = tmp_path / "site" / "guides"
    g.mkdir(parents=True)
    (tmp_path / "tools").mkdir()
    (tmp_path / "content" / "learn").mkdir(parents=True)
    (g / "gta-6-patch-notes.json").write_text(json.dumps({"title": "GTA 6 Update 1.003.001 Patch Notes (Dec 8)"}))
    (g / "gta-6-notas-del-parche.json").write_text(json.dumps({"title": "GTA 6 actualización 1.003.001"}))
    (tmp_path / "tools" / "site_guides.py").write_text('x = "The latest is 1.003.001 (Dec 8)."\n')
    store = tmp_path / "content" / "learn" / "patches.json"
    store.write_text(json.dumps({"headlines": ["GTA 6 Update 1.003 Out Now", "Madden NFL 27 Update 1.011 Slides Out"]}))
    assert patch_version_warnings(tmp_path) == []  # older GTA 6 version + another game's newer version: fine
    store.write_text(json.dumps({"headlines": ["GTA 6 Update 1.004 Patch Notes"]}))
    assert any("1.004" in w for w in patch_version_warnings(tmp_path))
    store.write_text(json.dumps({"headlines": []}))
    (tmp_path / "tools" / "site_guides.py").write_text('x = "El último es el 1.003 (30 nov)."\n')
    assert any("still calls 1.003 the latest" in w for w in patch_version_warnings(tmp_path))
    (g / "gta-6-notas-del-parche.json").write_text(json.dumps({"title": "GTA 6 1.003 notas"}))
    assert any("disagree" in w for w in patch_version_warnings(tmp_path))


def test_live_reviewed_date_older_than_14_days_warns_with_what_to_reread(tmp_path):
    """Dec 23 (upgrade scan WEB-LIVE-5): the News hub said 'Last reviewed December 7' above Dec 20 news and nothing
    noticed. The warning names the re-read that must come before the date moves (never a mechanical bump)."""
    import datetime as dt
    from studio.site_stale import freshness, LIVE_REVIEW_DAYS
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "site_guides.py").write_text('LIVE_REVIEWED = "2026-12-07"  # Dec 6 audit\n')
    assert LIVE_REVIEW_DAYS == 14
    assert freshness(tmp_path, today=dt.date(2026, 12, 21)) == []          # 14 days: still fine
    warns = freshness(tmp_path, today=dt.date(2026, 12, 22))               # 15 days: warn
    assert len(warns) == 1
    w = warns[0]
    assert "Last reviewed 2026-12-07" in w and "15 days ago" in w
    assert "re-read the older site/live.json lines" in w and '"still"' in w and '"today"' in w and "prices" in w
    assert "LIVE_REVIEWED" in w and "never a bump without the re-read" in w


def test_live_reviewed_missing_or_unreadable_is_silent(tmp_path):
    import datetime as dt
    from studio.site_stale import freshness
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "site_guides.py").write_text('LIVE_REVIEWED = LIVE_DATE  # not a literal\n')
    assert freshness(tmp_path, today=dt.date(2027, 3, 1)) == []
    assert freshness(tmp_path / "nothing-here", today=dt.date(2027, 3, 1)) == []


def test_live_reviewed_impossible_date_warns_instead_of_raising(tmp_path):
    """Review Dec 23: '2026-12-32' raised inside freshness(), and studio.doctor then dropped every freshness warning."""
    import datetime as dt
    from studio.site_stale import freshness
    (tmp_path / "tools").mkdir()
    (tmp_path / "tools" / "site_guides.py").write_text('LIVE_REVIEWED = "2026-12-32"\n')
    assert freshness(tmp_path, today=dt.date(2026, 12, 23)) == [
        "LIVE_REVIEWED '2026-12-32' in tools/site_guides.py is not a valid date"]


def test_the_real_live_reviewed_constant_is_parsed():
    """The regex must keep matching the line in tools/site_guides.py (else the check silently stops)."""
    import re
    from pathlib import Path
    src = (Path(__file__).resolve().parent.parent / "tools" / "site_guides.py").read_text()
    assert re.search(r'^LIVE_REVIEWED = "(\d{4}-\d{2}-\d{2})"', src, re.M)
