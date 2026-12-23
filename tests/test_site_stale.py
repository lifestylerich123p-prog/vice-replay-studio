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


def test_live_updates_need_a_line_every_day(tmp_path):
    """Dec 23 (upgrade scan round 2 DH-7): CLAUDE.md wants a site/live.json line every day; the 3-day deal threshold
    kept a 3-day-old newest line silent. Older than yesterday (ET) warns."""
    import datetime as dt
    import json
    from studio.site_stale import freshness, LIVE_MAX_DAYS
    assert LIVE_MAX_DAYS == 1
    (tmp_path / "site").mkdir()
    live = tmp_path / "site" / "live.json"
    today = dt.date(2026, 12, 23)
    live.write_text(json.dumps([{"time": "Dec 21, 9 AM ET", "html": "x"}]))
    warns = freshness(tmp_path, today=today)
    assert len(warns) == 1 and warns[0].startswith("live updates page: newest line is from Dec 21") and "2 days ago" in warns[0]
    live.write_text(json.dumps([{"time": "Dec 22, 9 AM ET", "html": "x"}]))
    assert freshness(tmp_path, today=today) == []
    live.write_text(json.dumps([{"time": "Dec 23, 9 AM ET", "html": "x"}]))
    assert freshness(tmp_path, today=today) == []


def test_deal_guides_expiring_within_a_week_are_listed_separately(tmp_path):
    """Dec 23 (upgrade scan round 2 DH-7): the deal guides expired Dec 27 / Dec 29, over Christmas, and the first warning
    came only once they were past. expiring_soon() lists them a week ahead; freshness() keeps only the expired one."""
    import datetime as dt
    import json
    from studio.site_stale import expiring_soon, freshness, EXPIRY_SOON_DAYS
    assert EXPIRY_SOON_DAYS == 7
    g = tmp_path / "site" / "guides"
    g.mkdir(parents=True)
    for slug, exp in (("soon", "2026-12-25"), ("edge", "2026-12-30"), ("today", "2026-12-23"), ("later", "2027-01-10"),
                      ("past", "2026-12-20"), ("none", None), ("bad", "2026-13-40")):
        (g / f"{slug}.json").write_text(json.dumps({"slug": slug, **({"expires": exp} if exp else {})}))
    today = dt.date(2026, 12, 23)
    soon = expiring_soon(tmp_path, today=today)
    assert [w.split()[1] for w in soon] == ["edge", "soon", "today"]  # sorted by file name
    assert "expires 2026-12-25 (in 2 days)" in soon[1] and "re-check its deals before then" in soon[1]
    assert "expires 2026-12-30 (in 7 days)" in soon[0] and "(today)" in soon[2]
    fresh = freshness(tmp_path, today=today)
    assert any("guide past expired on 2026-12-20" in w for w in fresh)
    assert any("guide bad has an invalid 'expires' date '2026-13-40'" in w for w in fresh)  # was a ValueError
    assert not any("soon" in w or "edge" in w for w in fresh)  # report-only: never an OLD line


def _dated_page(root, rel, body):
    d = root / rel
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(f"<html><body><main>{body}</main></body></html>")


def test_dated_window_claims_warn_30_days_ahead_and_once_passed(tmp_path):
    """Dec 23 (upgrade scan round 2 TB-2): 'early 2027' (PC) and 'sometime in 2027' (GTA Online) had no check for when
    the window passes. SOON within 30 days of the window's last day, OLD after it; cited article titles never count."""
    import datetime as dt
    from studio.site_stale import dated_claims, DATED_SOON_DAYS
    assert DATED_SOON_DAYS == 30
    sources = ('<div class="sources"><h2 id="sources">Sources</h2><ul class="list"><li><a href="https://x.test/">'
               'PC reportedly targets Q1 2027</a></li><li><a href="https://y.test/">multiplayer expected in 2027</a>'
               '</li></ul></div>')
    _dated_page(tmp_path, "guides/pc", "<p>A report says early 2027; another says Early 2027 too.</p>" + sources)
    _dated_page(tmp_path, "es/guias/pc", '<div class="note update">Nota</div><p>Un reporte habla de principios de '
                "2027 (enero-marzo de 2027).</p>")
    _dated_page(tmp_path, "guides/online", "<p>GTA Online is expected sometime in 2027.</p>")
    _dated_page(tmp_path, "guides/clean", "<p>Sale en 2027 algo; the 2027 talk.</p>" + sources)
    assert dated_claims(tmp_path, dt.date(2026, 12, 23)) == []
    assert dated_claims(tmp_path, dt.date(2027, 2, 28)) == []  # 31 days before the end of March
    soon = dated_claims(tmp_path, dt.date(2027, 3, 1))
    assert {lvl for lvl, _ in soon} == {"SOON"}
    got = sorted(w for _, w in soon)
    assert len(got) == 3, got  # one line per phrase per page ("early 2027" twice on one page = once)
    assert "on guides/pc/: 'early 2027' (ends 2027-03-31, in 30 days)" in " | ".join(got)
    assert "'principios de 2027'" in " | ".join(got) and "'enero-marzo de 2027'" in " | ".join(got)  # note pages too
    assert dated_claims(tmp_path, dt.date(2027, 3, 31))[0][0] == "SOON"  # the window's last day
    old = dated_claims(tmp_path, dt.date(2027, 4, 1))
    assert {lvl for lvl, _ in old} == {"OLD"} and len(old) == 3
    assert "the window ended 2027-03-31" in old[0][1]
    assert not any("Q1 2027" in w or "guides/clean/" in w for _, w in dated_claims(tmp_path, dt.date(2028, 1, 1)))
    online = [w for _, w in dated_claims(tmp_path, dt.date(2027, 12, 15)) if "guides/online/" in w]
    assert online == ["dated claim near its window's end on guides/online/: 'expected sometime in 2027' "
                      "(ends 2027-12-31, in 16 days): re-check it before then"]
    assert any("guides/online/" in w for lvl, w in dated_claims(tmp_path, dt.date(2028, 1, 1)) if lvl == "OLD")


def test_dated_rules_catch_the_sites_wordings():
    """The phrases the site uses today (tools/site_guides.py, site/guides/*.json), EN + ES."""
    from studio.site_stale import DATED
    def end(s):
        return next((e for rx, e in DATED if rx.search(s)), None)
    for s in ("Early 2027 Only Reported", "between January and March 2027", "enero-marzo de 2027",
              "un reporte habla de principios de 2027", "PC reportedly targets Q1 2027"):
        assert end(s) == "2027-03-31", s
    assert end("doesn't expect the PC version before November 2027") == "2027-11-30"
    assert end("no espera la versión de PC antes de noviembre de 2027") == "2027-11-30"
    for s in ("it's expected sometime in 2027", "GTA Online isn't expected until 2027", "expected in 2027",
              "PC Gamer expects late 2027 or later", "se espera para 2027"):
        assert end(s) == "2027-12-31", s
    for s in ("en 2027", "the '2027' talk", "Twitch's CEO said 2027"):
        assert end(s) is None, s


def test_missing_site_checkout_raises_never_zero(tmp_path):
    """Dec 23 (round 2 review): a missing site folder read as '0 stale / 0 dated claims' (rglob of nothing)."""
    import datetime as dt
    import pytest
    from studio.site_stale import dated_claims
    gone = tmp_path / "no-site"
    with pytest.raises(FileNotFoundError, match="site checkout not found"):
        dated_claims(gone, dt.date(2027, 4, 1))
    with pytest.raises(FileNotFoundError, match="site checkout not found"):
        scan(gone)


def test_cli_missing_checkout_says_not_run_and_exits_1(tmp_path, capsys):
    """Dec 23 (round 2 review): `python -m studio.site_stale <missing dir>` printed '0 stale phrase(s)' with exit 0.
    Studio-side lines (expiring guides) still print; the stale/dated part says it was NOT run."""
    import datetime as dt
    import json
    from studio.site_stale import main
    root = tmp_path / "studio"
    (root / "site" / "guides").mkdir(parents=True)
    (root / "site" / "guides" / "d.json").write_text(json.dumps({"slug": "d", "expires": "2026-12-27"}))
    gone = tmp_path / "no-site"
    assert main([str(gone)], root=root, today=dt.date(2026, 12, 23)) == 1
    out = capsys.readouterr().out
    assert f"site checkout not found: {gone}: stale/dated checks NOT run" in out
    assert "SOON guide d expires 2026-12-27 (in 4 days)" in out
    assert "0 stale phrase(s)" not in out
    assert "stale phrases + dated claims: unavailable (site checkout not found)" in out
    site = tmp_path / "site"
    _page(site, "guides/pc", "<p>The PC version is reported for early 2027.</p>")
    assert main([str(site)], root=root, today=dt.date(2027, 4, 1)) == 0
    out = capsys.readouterr().out
    assert "0 stale phrase(s), 2 freshness warning(s), 0 due soon" in out  # expired guide + dated claim past its window
    assert "OLD dated claim past its window on guides/pc/: 'early 2027'" in out
