"""Dec 23 (upgrade scan WEB-VLINK-2): four Spanish Shorts booked Dec 29-30 had /v/<slug>-es/ description links that
404ed on the live site (booked after the last site publish). studio.desclinks compares the vicereplay.com links in
the rendered descriptions of everything booked in the next 72 h with the site checkout: a warning in studio.doctor and
studio.cycle (never a block), 'n/a' without a checkout (never a pass), and the deadline is the upload run."""
import datetime as dt
import json
import subprocess

from studio import cycle, desclinks as D, doctor

ET = D.ET
NOW = dt.datetime(2026, 12, 26, 13, 5, tzinfo=ET)   # the 1 PM report, three days before the Dec 29 Spanish Shorts


def _studio(tmp_path, items, descs, eps=None):
    root = tmp_path / "studio"
    (root / "content" / "learn").mkdir(parents=True)
    (root / "episodes").mkdir()
    for slug, ep in (EPS if eps is None else eps).items():
        (root / "episodes" / f"{slug}.json").write_text(json.dumps(ep))
    (root / "content" / "learn" / "approved_queue.json").write_text(json.dumps({"items": items, "paused": []}))
    for rel, text in descs.items():
        f = root / "output" / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"TITLE\nx\n\nDESCRIPTION\n{text}\n")
    return root


def _site(tmp_path, pages, git_pages=None):
    """A site folder with `pages` built; with git_pages, a git repo whose origin/main holds only those."""
    site = tmp_path / "site"
    site.mkdir()
    (site / "index.html").write_text("<html></html>")
    if git_pages is not None:
        for p in git_pages:
            (site / p).mkdir(parents=True, exist_ok=True)
            (site / p / "index.html").write_text("x")
        g = lambda *a: subprocess.run(["git", *a], cwd=site, check=True, capture_output=True)
        g("init", "-q")
        g("add", "-A")
        g("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-qm", "site")
        g("update-ref", "refs/remotes/origin/main", "HEAD")
    for p in pages:
        (site / p).mkdir(parents=True, exist_ok=True)
        (site / p / "index.html").write_text("x")
    return site


ITEMS = [{"slug": "gta6-moses", "item": "short", "en": ["2026-12-25", "6:00 PM"], "es": ["2026-12-29", "12:30 PM"]},
         {"slug": "gta6-later", "item": "short", "es": ["2027-01-05", "12:30 PM"]}]
# Spanish Shorts: the uploaded text is built from the episode (studio.youtube_es.final_description), so the /v/-es/
# link here sits in short_es.description; the rendered -es.txt below is only the TikTok/Instagram caption
EPS = {"gta6-moses": {"slug": "gta6-moses", "short": [{"text": "x"}],
                      "short_es": {"title": "Moisés", "description": "📍 Guía: https://vicereplay.com/v/gta6-moses-es/ y #GTA6"}},
       "gta6-later": {"slug": "gta6-later", "short": [{"text": "x"}],
                      "short_es": {"title": "Luego", "description": "https://vicereplay.com/v/gta6-later-es/"}}}
DESCS = {"gta6-moses/gta6-moses-short.txt": "Map: https://vicereplay.com/v/gta6-moses/",
         "gta6-moses/gta6-moses-short-es.txt": "📍 Guía completa: https://vicereplay.com/v/gta6-moses-es/ y #GTA6",
         "gta6-later/gta6-later-short-es.txt": "https://vicereplay.com/v/gta6-later-es/"}


def test_page_file_paths():
    assert D.page_file("/v/gta6-moses-es/") == "v/gta6-moses-es/index.html"
    assert D.page_file("/") == "index.html" and D.page_file("") == "index.html"
    assert D.page_file("/mapa") == "mapa/index.html"
    assert D.page_file("/es/guias/mapa-gta-6/?layer=shops#x") == "es/guias/mapa-gta-6/index.html"
    assert D.page_file("/og/t/gta-6-pc.webp") == "og/t/gta-6-pc.webp"


def test_upload_time_is_the_first_345_run_whose_horizon_reaches_the_slot():
    slot = dt.datetime(2026, 12, 29, 12, 30, tzinfo=ET)
    assert D.upload_at(slot, 48) == dt.datetime(2026, 12, 28, 3, 45, tzinfo=ET)
    assert D.upload_at(slot, 72) == dt.datetime(2026, 12, 27, 3, 45, tzinfo=ET)
    early = dt.datetime(2026, 12, 29, 3, 45, tzinfo=ET)          # exactly on the run: that run takes it
    assert D.upload_at(early, 48) == dt.datetime(2026, 12, 27, 3, 45, tzinfo=ET)


def test_missing_spanish_v_link_warns_with_the_upload_deadline(tmp_path):
    root = _studio(tmp_path, ITEMS, DESCS)
    site = _site(tmp_path, ["v/gta6-moses", "es"])           # the English page exists, the Spanish one doesn't
    res = D.check(now=NOW, root=root, site=site, horizon_h=48)
    assert res["status"] == "warn" and res["descriptions"] == 1 and res["urls"] == 2   # Dec 25 EN slot already past
    (p,) = res["problems"]
    assert p["url"] == "https://vicereplay.com/v/gta6-moses-es/" and p["lang"] == "es" and p["state"] == "missing"
    level, line = D.summary(res, NOW)
    assert level == "warn"
    assert "publish the site before Mon Dec 28 3:45 AM ET" in line and "gta6-moses ES 2026-12-29 12:30 PM" in line
    assert "gta6-later" not in line                             # Jan 5 is outside the 72 h window


def test_all_pages_present_is_ok_and_never_counts_out_of_window_items(tmp_path):
    root = _studio(tmp_path, ITEMS, DESCS)
    site = _site(tmp_path, ["v/gta6-moses", "v/gta6-moses-es", "es"])
    res = D.check(now=NOW, root=root, site=site, horizon_h=48)
    assert res["status"] == "ok" and not res["problems"]
    assert D.summary(res, NOW) == ("ok", "Description links: all 2 vicereplay.com link(s) in the 1 description(s) "
                                         "booked in the next 72 h are pages on the site")


def test_no_site_checkout_is_na_never_ok_or_zero(tmp_path):
    root = _studio(tmp_path, ITEMS, DESCS)
    res = D.check(now=NOW, root=root, site=tmp_path / "nowhere", horizon_h=48)
    assert res["status"] == "n/a" and res["problems"] == []
    level, line = D.summary(res, NOW)
    assert level == "n/a" and line.startswith("Description links: n/a") and "NOT verified" in line
    assert cycle.desc_links_row(NOW, check=lambda: res)[1] == "n/a"


def test_built_but_not_pushed_page_still_warns(tmp_path):
    """A local build that was never pushed is still a 404 on GitHub Pages: origin/main decides."""
    root = _studio(tmp_path, ITEMS, DESCS)
    site = _site(tmp_path, ["v/gta6-moses-es"], git_pages=["v/gta6-moses", "es"])
    res = D.check(now=NOW, root=root, site=site, horizon_h=48)
    assert [p["state"] for p in res["problems"]] == ["built, not pushed"]
    site2 = tmp_path / "s2"
    site2.mkdir()
    pushed = _site(site2, [], git_pages=["v/gta6-moses", "v/gta6-moses-es", "es"])
    assert D.check(now=NOW, root=root, site=pushed, horizon_h=48)["status"] == "ok"


def test_spanish_without_a_title_is_listed_not_counted_and_never_a_silent_pass(tmp_path):
    root = _studio(tmp_path, ITEMS, {}, eps={"gta6-moses": {"slug": "gta6-moses", "short": [{"text": "x"}]}})
    res = D.check(now=NOW, root=root, site=_site(tmp_path, []), horizon_h=48)
    assert res["status"] == "ok" and res["urls"] == 0 and res["unrendered"] == ["gta6-moses ES short (no Spanish title)"]
    assert "1 booked item(s) NOT checked: gta6-moses ES short" in D.summary(res, NOW)[1]


def test_spanish_checks_the_uploaded_text_not_the_caption(tmp_path):
    """Review Dec 23: studio.youtube_es never sends the rendered -es.txt; a /v/-es/ link only in that caption is not
    a YouTube problem, and the links it DOES send (the Spanish map + home) are checked."""
    eps = {"gta6-moses": {"slug": "gta6-moses", "short": [{"text": "x", "chart": {"type": "map"}}],
                          "short_es": {"title": "Moisés", "description": "Sin enlaces."}}}
    root = _studio(tmp_path, ITEMS, DESCS, eps=eps)
    res = D.check(now=NOW, root=root, site=_site(tmp_path, ["es"]), horizon_h=48)
    assert [p["url"] for p in res["problems"]] == ["https://vicereplay.com/es/guias/mapa-gta-6/"]
    assert all("-es/" not in p["url"] or "guias" in p["url"] for p in res["problems"])


def test_english_unrendered_and_scheme_less_links(tmp_path):
    items = [{"slug": "gta6-a", "item": "short", "en": ["2026-12-27", "8:00 AM"]},
             {"slug": "gta6-b", "item": "short", "en": ["2026-12-27", "6:00 PM"]}]
    root = _studio(tmp_path, items, {"gta6-a/gta6-a-short.txt": "Gift ideas: vicereplay.com/regalos. Map: https://vicereplay.com/map."},
                   eps={})
    res = D.check(now=NOW, root=root, site=_site(tmp_path, ["regalos", "map"]), horizon_h=48)
    assert res["urls"] == 2 and res["status"] == "ok", res
    assert res["unrendered"] == ["gta6-b EN short"]


def test_git_checkout_without_origin_main_is_not_verifiable(tmp_path):
    root = _studio(tmp_path, ITEMS, DESCS)
    site = _site(tmp_path, ["v/gta6-moses-es", "es"])
    subprocess.run(["git", "init", "-q"], cwd=site, check=True)
    res = D.check(now=NOW, root=root, site=site, horizon_h=48)
    assert res["status"] == "warn" and {p["state"] for p in res["problems"]} == {"not verifiable (no origin/main)"}


def test_cycle_and_doctor_rows_are_report_only():
    warn = {"status": "warn", "site": "s", "descriptions": 1, "urls": 1, "hours": 72, "now": NOW.isoformat(),
            "unrendered": [], "problems": [{"slug": "a", "item": "short", "lang": "es", "slot": ["2026-12-29", "12:30 PM"],
                                            "url": "https://vicereplay.com/v/a-es/", "file": "v/a-es/index.html",
                                            "upload_at": dt.datetime(2026, 12, 28, 3, 45, tzinfo=ET), "state": "missing"}]}
    row = cycle.desc_links_row(NOW, check=lambda: warn)
    assert row[0] == "site links in descriptions" and row[1] == "WARN" and "Mon Dec 28 3:45 AM" in row[2]
    # WARN / n/a never change the verdict (non-blocking); PASS rows stay OPERATIONAL
    assert cycle.verdict([("a", "PASS", ""), row]).startswith("OPERATIONAL")
    assert cycle.verdict([("a", "PASS", ""), ("x", "n/a", "")]).startswith("OPERATIONAL")
    assert doctor.desc_links(check=lambda: warn)[0] == "warn"

    def boom():
        raise RuntimeError("x")
    assert doctor.desc_links(check=boom)[0] == "warn"                  # the health check never crashes
    assert cycle.desc_links_row(NOW, check=boom)[1] == "WARN"


def test_cycle_check_includes_the_row():
    src = (D.ROOT / "studio" / "cycle.py").read_text()
    body = src[src.index("def check("):src.index("def desc_links_row(")]
    assert "add(*desc_links_row(now))" in body
    dsrc = (D.ROOT / "studio" / "doctor.py").read_text()
    assert "level, msg = desc_links()" in dsrc[dsrc.index("def main("):]
