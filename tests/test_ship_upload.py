"""Dec 22 (audit PC-4): studio.ship exits with the uploader's failure, so studio.spend stops on it; a failed upload
queues no Instagram Reel."""
import json
import sys
import types

import pytest

from studio import ship


def _world(tmp_path, monkeypatch, en_rc=0, es_rc=0):
    from studio import preflight, renderdeps
    epf = tmp_path / "episodes" / "gta6-x.json"
    epf.parent.mkdir(parents=True)
    epf.write_text(json.dumps({"slug": "gta6-x", "short": [{"text": "a"}]}))
    (tmp_path / "output" / "gta6-x").mkdir(parents=True)
    monkeypatch.setattr(ship, "ROOT", tmp_path)
    monkeypatch.setattr(preflight, "check", lambda ep, langs: ([], []))
    monkeypatch.setattr(preflight, "log", lambda *a, **k: None)
    monkeypatch.setattr(renderdeps, "status", lambda *a, **k: "current")
    monkeypatch.setattr(ship, "check_sheet", lambda *a: None)
    monkeypatch.setattr(ship, "spanish_ready", lambda: True)
    reels = []
    monkeypatch.setattr(ship, "queue_reels", lambda ep, txt, date=None, uploaded=None: reels.append(uploaded))
    cmds = []

    def run(args, check=False):
        cmds.append(args)
        rc = en_rc if "studio.youtube_upload" in args else es_rc if "studio.youtube_es" in args else 0
        out = "uploading short: GTA 6 x  ->  8:00 AM ET\n" if "studio.youtube_upload" in args else ""
        return types.SimpleNamespace(returncode=rc, stdout=out, stderr="upload error" if rc else "")
    monkeypatch.setattr(ship, "run", run)
    return epf, reels, cmds


def _argv(monkeypatch, epf, *extra):
    monkeypatch.setattr(sys, "argv", ["ship", str(epf), "--upload", "short", "--date", "2026-12-23", "--at", "8:00 AM",
                                      *extra])


def test_a_failed_english_upload_fails_the_command(tmp_path, monkeypatch):
    epf, reels, cmds = _world(tmp_path, monkeypatch, en_rc=1)
    _argv(monkeypatch, epf, "--no-es", "--no-es-upload")
    with pytest.raises(SystemExit) as e:
        ship.main()
    assert e.value.code == 1
    assert reels == [set()]                         # the "uploading" line of a failed upload queues no Reel
    assert any("studio.tidy" in c for c in cmds)    # the run still tidies up first


def test_a_failed_spanish_upload_fails_the_command(tmp_path, monkeypatch):
    epf, _, _ = _world(tmp_path, monkeypatch, es_rc=1)
    _argv(monkeypatch, epf)
    with pytest.raises(SystemExit) as e:
        ship.main()
    assert e.value.code == 1


def test_a_clean_upload_exits_normally_and_queues_what_went_up(tmp_path, monkeypatch):
    epf, reels, _ = _world(tmp_path, monkeypatch)
    (tmp_path / "output" / "gta6-x" / "uploaded.json").write_text(json.dumps({"short": {"id": "Zz0_testid1"}}))
    _argv(monkeypatch, epf, "--no-es-upload")
    assert ship.main() is None and reels == [{"short"}]


def test_queue_reels_skips_items_youtube_did_not_take(tmp_path, monkeypatch):
    monkeypatch.setattr(ship, "ROOT", tmp_path)
    (tmp_path / "content" / "learn").mkdir(parents=True)
    ep = tmp_path / "episodes" / "gta6-x.json"
    txt = "uploading short: GTA 6 x  ->  8:00 AM ET\n"
    ship.queue_reels(ep, txt, "2026-12-23", uploaded=set())
    assert not (tmp_path / "content" / "learn" / "reels_queue.json").exists()
    ship.queue_reels(ep, txt, "2026-12-23", uploaded={"short"})
    q = json.loads((tmp_path / "content" / "learn" / "reels_queue.json").read_text())
    assert [(i["item"], i["at"]) for i in q] == [("short", "2026-12-23 08:05")]
