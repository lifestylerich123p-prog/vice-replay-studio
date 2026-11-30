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
