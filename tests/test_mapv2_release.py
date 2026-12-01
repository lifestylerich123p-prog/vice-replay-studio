"""Owner Dec 1: the Dec 7 map switch-on runs unattended and only when every mandatory check passes (studio.mapv2_release)."""
import datetime as dt
import json

import pytest

from studio import mapv2_release as R


def scan(*viol, ok=True):
    return {"ok": ok, "violations": [{"id": i, "impact": imp, "nodes": n} for i, imp, n in viol]}


def test_axe_preexisting_issue_does_not_block_but_new_one_does():
    old = {"o/en": scan(("color-contrast", "serious", 3)), "o/es": scan(("color-contrast", "serious", 3))}
    same = {"n/en": scan(("color-contrast", "serious", 3)), "n/cat": scan(("color-contrast", "serious", 2))}
    assert R.axe_regressions(old, same, {"n/en": "o/en", "n/cat": None}) == []
    worse = {"n/en": scan(("color-contrast", "serious", 5))}
    assert "3 -> 5" in R.axe_regressions(old, worse, {"n/en": "o/en"})[0]
    new_rule = {"n/cat": scan(("button-name", "critical", 1), ("region", "moderate", 4))}
    out = R.axe_regressions(old, new_rule, {"n/cat": None})
    assert len(out) == 1 and "button-name" in out[0]       # moderate issues never block


def test_axe_failed_scan_blocks():
    assert R.axe_regressions({"o": scan(ok=False)}, {}, {})
    assert R.axe_regressions({"o": scan()}, {"n": {"ok": False, "error": "timeout"}}, {"n": "o"})


def test_only_baseline_skips_are_allowed():
    out = "SKIPPED [3] x.py:1: baseline abc already contains the map v2 code\nSKIPPED [11] y.py:2: no chromium\n"
    assert R.bad_skips(out) == ["SKIPPED [11] y.py:2: no chromium"]


def test_decide_and_new_problems():
    assert R.decide([{"name": "a", "ok": True}, {"name": "b", "ok": False}]) == (False, ["b"])
    assert R.decide([{"name": "a", "ok": True}]) == (True, [])
    assert R.new_problems(["x", "y"], ["x"]) == ["y"]
    assert R.script_hosts('<script src="https://static.example.com/a.js"></script><script src="/b.js">') == {"static.example.com"}


def test_activate_refuses_before_release_date(monkeypatch, tmp_path):
    monkeypatch.setattr(R, "STATE", tmp_path / "s.json")
    monkeypatch.setattr(R, "now", lambda: dt.datetime(2026, 12, 6, 23, 59, tzinfo=R.ET))
    called = []
    monkeypatch.setattr(R, "run_checks", lambda w: called.append(1) or [])
    assert R.activate() == 2 and not called


def test_blocked_checks_keep_site_and_alert(monkeypatch, tmp_path):
    for k, v in {"STATE": tmp_path / "s.json", "ALERTS": tmp_path / "a.jsonl", "CONFIG": tmp_path / "c.json"}.items():
        monkeypatch.setattr(R, k, v)
    R.CONFIG.write_text('{"enabled": false}')
    monkeypatch.setattr(R, "now", lambda: dt.datetime(2026, 12, 7, 7, 37, tzinfo=R.ET))
    calls = []

    def fake_run(cmd, cwd=None, env=None, timeout=0):
        calls.append(cmd)
        return 0, ""
    monkeypatch.setattr(R, "_run", fake_run)
    import studio.release as rel
    monkeypatch.setattr(rel, "sync", lambda repo: (True, "ok"))
    monkeypatch.setattr(R, "run_checks", lambda w: [{"name": "accessibility", "ok": False, "detail": "new button-name"}])
    published = []
    monkeypatch.setattr(R, "publish", lambda why: published.append(why) or (True, ""))
    assert R.activate() == 1
    assert not published and json.loads(R.CONFIG.read_text())["enabled"] is False
    a = json.loads(R.ALERTS.read_text().splitlines()[-1])
    assert a["needs_owner"] and "BLOCKED" in a["what"] and "accessibility" in a["what"]


def test_failed_live_check_rolls_back(monkeypatch, tmp_path):
    for k, v in {"STATE": tmp_path / "s.json", "ALERTS": tmp_path / "a.jsonl", "CONFIG": tmp_path / "c.json"}.items():
        monkeypatch.setattr(R, k, v)
    R.CONFIG.write_text('{"enabled": false}')
    monkeypatch.setattr(R, "now", lambda: dt.datetime(2026, 12, 7, 7, 37, tzinfo=R.ET))
    monkeypatch.setattr(R, "_run", lambda *a, **k: (0, ""))
    import studio.release as rel
    monkeypatch.setattr(rel, "sync", lambda repo: (True, "ok"))
    monkeypatch.setattr(R, "run_checks", lambda w: [{"name": "build: EN + ES category pages", "ok": True, "detail": "/map/places/, /es/mapa/lugares/"}])
    monkeypatch.setattr(R, "backup", lambda: (True, "ok", {"site_commit": "abc"}))
    switches = []
    monkeypatch.setattr(R, "publish", lambda why: switches.append(json.loads(R.CONFIG.read_text())["enabled"]) or (True, ""))
    monkeypatch.setattr(R, "wait_live", lambda cats, want_on=True, wait=0: (not want_on, {}))
    assert R.activate() == 1
    assert switches == [True, False]                       # published on, then restored off
    st = json.loads(R.STATE.read_text())["activation"]
    assert st["result"] == "ROLLED_BACK"


def test_switch_reader_matches_build(tmp_path, monkeypatch):
    from studio import mapv2
    assert mapv2.enabled({"VR_MAP_V2": "1"}) and not mapv2.enabled({"VR_MAP_V2": "0"})
