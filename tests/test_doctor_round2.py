"""Dec 23 upgrade scan round 2: GH-5 (readiness rows get the right advice: a long video that isn't the reviewed file is
a warning, never "re-render"; a missing Spanish render starts with the pronunciation check) and GH-1 (the health check
reports gate records on a near slot their Short doesn't hold)."""
import datetime as dt
import inspect

from studio import doctor

W = dt.datetime(2026, 12, 25, 12, 30)


def test_readiness_rows_get_the_right_advice():
    late = [(W, "gta6-skip-time-sleep", "short", "es", "not rendered"),
            (W, "gta6-rare-car-locations-guide", "main", "en", "local render is not the reviewed file (review f8d53679aaaa)"),
            (W, "gta6-guide-b", "main", "en", "no independent long-form review recorded"),
            (W, "gta6-x", "short", "en", "frame rate 25/1"),
            (W, "gta6-y", "news", "es", "not rendered"),
            (W, "gta6-guide-c", "main", "en", "not rendered")]
    bad, warn = doctor.readiness_lines(late)
    assert len(bad) == 4 and len(warn) == 2
    assert "gta6-guide-c" in bad[3] and "new independent check" in bad[3]   # a missing long video stays red
    assert "pronounce_check episodes/gta6-skip-time-sleep.json --whisper" in bad[0]
    assert "--short --es" in bad[0] and "check frames" in bad[0]
    assert all("Don't re-render" in w and "studio.longform review" in w for w in warn)
    assert "gta6-rare-car-locations-guide" in warn[0] and "gta6-guide-b" in warn[1]
    assert bad[1].endswith("frame rate 25/1. Re-render it now")
    assert bad[2].endswith("not rendered. Re-render it now")      # an extra Short: the generic advice
    assert doctor.readiness_lines([]) == ([], [])


def test_the_health_check_reports_unbooked_gate_records():
    src = inspect.getsource(doctor.main)
    assert "reserve.strays_now()" in src and "readiness_lines(late)" in src


# ---------- Dec 23 (round 2 review) ----------

def test_only_the_two_readiness_messages_turn_a_long_video_yellow():
    # GH-5-review-substring: a failing QC check whose name contains "review" stays red
    late = [(W, "gta6-guide-d", "main", "en", "quality check failed: human review"),
            (W, "gta6-guide-e", "main", "en", "local render is not the reviewed file (review abc)"),
            (W, "gta6-guide-f", "main", "en", "no independent long-form review recorded")]
    bad, warn = doctor.readiness_lines(late)
    assert len(bad) == 1 and "gta6-guide-d" in bad[0] and bad[0].endswith("Re-render it now")
    assert len(warn) == 2


def _site(tmp_path, expires, page_text):
    import json
    root = tmp_path / "studio"
    (root / "site" / "guides").mkdir(parents=True)
    (root / "site" / "guides" / "gta-6-deals.json").write_text(json.dumps({"slug": "gta-6-deals", "expires": expires}))
    site = tmp_path / "vicereplay-site"
    (site / "guides" / "pc").mkdir(parents=True)
    (site / "guides" / "pc" / "index.html").write_text(f"<html><body><p>{page_text}</p></body></html>")
    return root, site


def test_site_soon_lines_reach_the_health_check(tmp_path):
    # DH-7/TB-2 doctor wiring: a deal guide expiring in 2 days and a dated window near its end are warnings
    root, site = _site(tmp_path, "2027-03-12", "The PC version is expected early 2027.")
    lines = doctor.site_soon_lines(root, site, today=dt.date(2027, 3, 10))
    assert any(x.startswith("Website (soon): guide gta-6-deals expires 2027-03-12 (in 2 days)") for x in lines), lines
    assert any(x.startswith("Website (soon): dated claim near its window's end on guides/pc/") for x in lines), lines
    old = doctor.site_soon_lines(root, site, today=dt.date(2027, 4, 2))
    assert any(x.startswith("Website: dated claim past its window") for x in old), old
    src = inspect.getsource(doctor.main)
    assert "warn += site_soon_lines(ROOT)" in src


def test_site_soon_lines_never_raise_and_never_hide_a_missing_check(tmp_path, monkeypatch):
    root, site = _site(tmp_path, "2027-03-12", "nothing dated")
    lines = doctor.site_soon_lines(root, tmp_path / "no-site", today=dt.date(2027, 3, 10))
    assert any("dated-claim check not run (site checkout not found" in x for x in lines), lines
    from studio import site_stale
    monkeypatch.setattr(site_stale, "expiring_soon", lambda *a, **k: 1 / 0)
    monkeypatch.setattr(site_stale, "dated_claims", lambda *a, **k: [][1])
    lines = doctor.site_soon_lines(root, site, today=dt.date(2027, 3, 10))
    assert lines == ["Website (soon): deal-expiry check unavailable (ZeroDivisionError)",
                     "Website: dated-claim check unavailable (IndexError)"]


def test_growth_audit_line(tmp_path):
    # DH-4: the growth audit's age reaches studio.doctor (report only); unreadable is a warning, never green
    import json
    now = dt.datetime(2026, 12, 23, 15, 0, tzinfo=dt.timezone.utc)
    p = tmp_path / "growth-audit.json"
    p.write_text(json.dumps({"en": {"at": "2026-12-23T10:00:00Z"}, "es": {"at": "2026-12-23T10:00:00Z"}}))
    level, line = doctor.growth_audit_line(now, p)
    assert level == "ok" and line.startswith("Growth audit fresh: EN growth audit 2026-12-23 10:00 UTC")
    p.write_text(json.dumps({"en": {"at": "2026-12-09T18:00:00Z"}, "es": {"at": "2026-12-23T10:00:00Z"}}))
    level, line = doctor.growth_audit_line(now, p)
    assert level == "warn" and line.startswith("Growth audit STALE:") and "python -m studio.growth" in line
    p.write_text("{broken")
    level, line = doctor.growth_audit_line(now, p)
    assert level == "warn" and "unavailable" in line
    level, line = doctor.growth_audit_line(now, tmp_path / "missing.json")
    assert level == "warn" and "unavailable" in line
    assert "growth_audit_line()" in inspect.getsource(doctor.main)


# ---------- Dec 24: red GitHub test runs are reported ----------

def _run(conclusion, sha="abcdef1234", status="completed", at="2026-12-23T20:31:00Z"):
    return {"conclusion": conclusion, "status": status, "headSha": sha, "createdAt": at}


def test_a_failed_newest_github_test_run_is_a_warning():
    level, msg = doctor.ci_line([_run("", status="in_progress"), _run("cancelled"), _run("failure"),
                                 _run("failure", "1111111111", at="2026-12-23T10:00:00Z"), _run("success")])
    assert level == "warn" and "newest 2 finished runs" in msg
    assert "2026-12-23 10:00 UTC" in msg and "11111111" in msg
    assert doctor.ci_line([_run("timed_out")])[0] == "warn"


def test_green_or_unreadable_github_runs_never_warn(monkeypatch):
    assert doctor.ci_line([_run("cancelled"), _run("success"), _run("failure")])[0] == "ok"
    for unreadable in ([], [_run("cancelled")], {"message": "Not Found"}, [{}], ["x"]):
        assert doctor.ci_line(unreadable)[0] == "n/a"

    def no_gh(*a, **k):
        raise FileNotFoundError("gh")
    monkeypatch.setattr(doctor.subprocess, "run", no_gh)
    assert doctor.ci_line()[0] == "n/a"


def test_the_health_check_reads_the_github_runs():
    assert "ci_line()" in inspect.getsource(doctor.main)
