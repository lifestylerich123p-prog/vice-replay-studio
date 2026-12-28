"""Dec 24 (CONTINUITY Dec 23 follow-up): studio.ship rendered an unneeded English Short for a Spanish-only episode
("es_only": true) and failed the run when that English render failed. Now an es_only episode renders only its Spanish
Short, that render is the one that must succeed, and no English check sheet, rendercheck or TikTok push looks for an
English render. Episodes without es_only behave exactly as before. Render calls are mocked: nothing is rendered."""
import json
import sys
import types

import pytest

from studio import ship


def _world(tmp_path, monkeypatch, ep, status="missing", files=(), fail_es=False):
    from studio import preflight, renderdeps
    root = tmp_path / "repo"  # ship's TikTok folder is ROOT.parent / "_tt": keep it inside tmp_path
    epf = root / "episodes" / f"{ep['slug']}.json"
    epf.parent.mkdir(parents=True)
    epf.write_text(json.dumps(ep))
    out = root / "output" / ep["slug"]
    out.mkdir(parents=True)
    for name in files:
        (out / name).write_bytes(b"x")
    monkeypatch.setattr(ship, "ROOT", root)
    monkeypatch.setattr(preflight, "check", lambda ep, langs: ([], []))
    monkeypatch.setattr(preflight, "log", lambda *a, **k: None)
    monkeypatch.setattr(renderdeps, "status", lambda *a, **k: status)
    monkeypatch.setattr(ship, "duration", lambda p: 20.0)
    seen = {"renders": [], "sheets": [], "watched": [], "cmds": []}
    monkeypatch.setattr(ship, "check_sheet", lambda videos, dest: seen["sheets"].append((dest.name, [v.name for v in videos])))
    monkeypatch.setattr(ship, "watch", lambda videos, ep_path=None: seen["watched"].append([v.name for v in videos]))

    def run(args, check=False):
        seen["cmds"].append(args)
        if "studio.make_video" in args and "--short" in args:
            lang = "es" if "--es" in args else "en"
            seen["renders"].append((lang, check))
            if lang == "es" and fail_es and check:
                sys.exit("failed: make_video --short --es")
        return types.SimpleNamespace(returncode=0, stdout="", stderr="")
    monkeypatch.setattr(ship, "run", run)
    monkeypatch.setattr(sys, "argv", ["ship", str(epf)])
    return seen


ES_ONLY = {"slug": "gta6-x-es", "es_only": True, "short": [{"text": "a", "text_es": "a"}]}
BOTH = {"slug": "gta6-y", "short": [{"text": "a", "text_es": "a"}]}


def test_es_only_renders_only_the_spanish_short_and_it_must_succeed(tmp_path, monkeypatch, capsys):
    seen = _world(tmp_path, monkeypatch, ES_ONLY, files=("gta6-x-es-short-es.mp4",))
    ship.main()
    assert seen["renders"] == [("es", True)]          # no English render; the Spanish one is checked
    assert seen["sheets"] == [("check-es.jpg", ["gta6-x-es-short-es.mp4"])]  # no English check.jpg asked for
    assert seen["watched"] == [["gta6-x-es-short-es.mp4"]]
    out = capsys.readouterr().out
    assert "no English render (Spanish-only episode)" in out and "check.jpg  (read it once" not in out


def test_es_only_spanish_render_failure_stops_the_run(tmp_path, monkeypatch):
    _world(tmp_path, monkeypatch, ES_ONLY, fail_es=True)
    with pytest.raises(SystemExit) as e:
        ship.main()
    assert "make_video --short --es" in str(e.value.code)


def test_es_only_leftover_english_render_is_listed_but_never_checked(tmp_path, monkeypatch, capsys):
    seen = _world(tmp_path, monkeypatch, ES_ONLY, status="current",
                  files=("gta6-x-es-short.mp4", "gta6-x-es-short-es.mp4"))
    ship.main()
    assert seen["renders"] == []                      # both current: nothing rendered
    assert seen["sheets"] == [("check-es.jpg", ["gta6-x-es-short-es.mp4"])]
    assert seen["watched"] == [["gta6-x-es-short-es.mp4"]]
    assert "gta6-x-es-short.mp4  20s  (not needed: Spanish-only episode; not checked)" in capsys.readouterr().out


def test_es_only_with_no_es_renders_nothing(tmp_path, monkeypatch, capsys):
    seen = _world(tmp_path, monkeypatch, ES_ONLY)
    monkeypatch.setattr(sys, "argv", sys.argv + ["--no-es"])
    ship.main()
    assert seen["renders"] == []
    assert "--no-es leaves no Short to render" in capsys.readouterr().out


def test_es_only_tiktok_push_skips_the_english_leftover(tmp_path, monkeypatch):
    seen = _world(tmp_path, monkeypatch, ES_ONLY, status="current",
                  files=("gta6-x-es-short.mp4", "gta6-x-es-short-es.mp4"))
    copied = []
    real = ship.subprocess.run

    def fake(args, *a, **k):
        if args and args[0] == "cp":
            copied.append(args[1].rsplit("/", 1)[-1])
        if args[:2] == ["git", "clone"]:
            (tmp_path / "_tt").mkdir()
        if args and args[0] in ("cp", "git"):
            return types.SimpleNamespace(returncode=0, stdout="", stderr="")
        return real(args, *a, **k)
    monkeypatch.setattr(ship.subprocess, "run", fake)
    monkeypatch.setattr(sys, "argv", sys.argv + ["--tiktok"])
    ship.main()
    assert copied == ["gta6-x-es-short-es.mp4"]
    assert seen["renders"] == []


def test_episode_without_es_only_is_unchanged(tmp_path, monkeypatch, capsys):
    seen = _world(tmp_path, monkeypatch, BOTH, files=("gta6-y-short.mp4", "gta6-y-short-es.mp4"))
    ship.main()
    assert seen["renders"] == [("en", True), ("es", False)]   # English must succeed, Spanish as before
    assert seen["sheets"] == [("check.jpg", ["gta6-y-short.mp4"]), ("check-es.jpg", ["gta6-y-short-es.mp4"])]
    assert seen["watched"] == [["gta6-y-short-es.mp4", "gta6-y-short.mp4"]]
    out = capsys.readouterr().out
    assert "check.jpg  (read it once" in out and "not needed" not in out


def test_english_only_run_still_writes_an_empty_check_request(tmp_path, monkeypatch):
    """--no-es on a normal episode with nothing rendered yet: check_sheet is still called for check.jpg (as before)."""
    seen = _world(tmp_path, monkeypatch, BOTH, status="current")
    monkeypatch.setattr(sys, "argv", sys.argv + ["--no-es"])
    ship.main()
    assert seen["sheets"] == [("check.jpg", [])] and seen["renders"] == []


def test_again_renders_both_languages_although_nothing_changed(tmp_path, monkeypatch):
    """Dec 25: after the caption fix, two Shorts with an unchanged script kept their old file and ship said exit 0."""
    seen = _world(tmp_path, monkeypatch, BOTH, status="current", files=("gta6-y-short.mp4", "gta6-y-short-es.mp4"))
    argv = list(sys.argv)
    ship.main()
    assert seen["renders"] == []                      # as before: an up-to-date render is kept
    monkeypatch.setattr(sys, "argv", argv + ["--again"])
    ship.main()
    assert seen["renders"] == [("en", True), ("es", False)]


@pytest.mark.parametrize("status, word", [("stale-video", "RENDER FAILED (ES)"), ("stale-package", "TITLE/DESCRIPTION REFRESH FAILED (ES)")])
def test_a_failed_spanish_step_is_said_out_loud(tmp_path, monkeypatch, capsys, status, word):
    """Dec 28: both used to fail without a word, next to a sheet or title of the OLDER file."""
    _world(tmp_path, monkeypatch, BOTH, status=status)
    fine = ship.run

    def run(args, check=False):
        r = fine(args, check)
        return types.SimpleNamespace(returncode=1, stdout="", stderr="boom: line 7") if "--es" in args else r
    monkeypatch.setattr(ship, "run", run)
    ship.main()
    out = capsys.readouterr().out
    assert word in out and "boom: line 7" in out
