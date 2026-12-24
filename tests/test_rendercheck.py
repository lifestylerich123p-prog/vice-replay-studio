"""Dec 23 fun-to-watch P7: studio.rendercheck measures a finished render (report-only) and studio.ship runs it on every
render (English and Spanish) without ever letting it stop the run."""
import json
import shutil
import subprocess
import sys
import types

import numpy as np
import pytest

from studio import rendercheck as rc
from studio import ship

FFMPEG = shutil.which("ffmpeg") and shutil.which("ffprobe")


# ---- pure parts -------------------------------------------------------------------------------------------------
def test_parse_frames_pairs_scene_and_motion_per_frame():
    text = """[Parsed_metadata_3 @ 0x1] frame:0    pts:0  pts_time:0.0333
[Parsed_metadata_3 @ 0x1] lavfi.scene_score=0.010000
[Parsed_metadata_7 @ 0x2] frame:0    pts:0  pts_time:0.0333
[Parsed_metadata_7 @ 0x2] lavfi.signalstats.YAVG=1.25
[Parsed_metadata_3 @ 0x1] frame:1    pts:1  pts_time:2.0
[Parsed_metadata_3 @ 0x1] lavfi.scene_score=0.400000
[Parsed_metadata_7 @ 0x2] frame:1    pts:1  pts_time:2.0
[Parsed_metadata_7 @ 0x2] lavfi.signalstats.YAVG=40.5"""
    assert rc.parse_frames(text) == [(0.0333, 0.01, 1.25), (2.0, 0.4, 40.5)]


def test_parse_freezes_closes_an_open_stretch_at_the_window():
    text = "lavfi.freezedetect.freeze_start: 0.02\nlavfi.freezedetect.freeze_end: 4.69\n" \
           "lavfi.freezedetect.freeze_start: 6.1\n"
    assert rc.parse_freezes(text) == [(0.02, 4.69), (6.1, 8.0)]


def test_cuts_visible_cuts_motion_and_same_picture():
    timings = [{"start": 0.2, "end": 1.8}, {"start": 2.2, "end": 3.8}, {"start": 4.2, "end": 5.8}]
    cuts = rc.cut_times(timings)
    assert cuts == [2.0, 4.0]
    assert rc.visible_cuts(cuts, [2.03, 5.0]) == [2.0]          # within 0.35 s counts; 4.0 has no change near it
    frames = [(0.1, 0, 0.1), (1.0, 0, 0.3), (2.1, 0.4, 5.0), (3.0, 0, 2.0), (4.5, 0, 1.0)]
    assert rc.segment_motion(frames, timings) == [0.2, 3.5, 1.0]
    assert rc.longest_same_picture([2.0, 4.0], 9.0) == 5.0
    assert rc.cut_times(None) == [] and rc.segment_motion([], None) == []


def test_audio_report_counts_digital_silence_and_the_floor():
    sr = 16000
    t = np.arange(sr * 4) / sr
    x = np.where((t >= 1) & (t < 3), 0.3 * np.sin(2 * np.pi * 440 * t), 0.0).astype(np.float32)
    a = rc.audio_report(x, sr, [{"start": 1.0, "end": 3.0}])
    assert 45 <= a["silent_pct"] <= 55
    assert a["longest_dead_air_s"] == pytest.approx(1.0, abs=0.06)
    assert a["voiced_minus_floor_db"] > 100 and a["floor_dbfs"] < -150   # music off: the floor is digital silence
    bed = (x + 0.01 * np.sin(2 * np.pi * 110 * t)).astype(np.float32)     # a bed under the voice
    b = rc.audio_report(bed, sr)
    assert b["silent_pct"] == 0 and 15 < b["voiced_minus_floor_db"] < 40
    assert rc.audio_report(np.zeros(10, np.float32), sr)["silent_pct"] is None


def _rep(**kw):
    r = {"static_opening": {"first_still": None}, "cuts": {"n": 6, "visible": 6},
         "audio": {"silent_pct": 0.5, "longest_dead_air_s": 0.05, "voiced_minus_floor_db": 16.0, "floor_dbfs": -30.0},
         "longest_same_picture_s": 4.0, "has_audio": True}
    r.update(kw)
    return r


def test_warnings_follow_the_research_thresholds():
    assert rc.warnings(_rep()) == []
    w = rc.warnings(_rep(static_opening={"first_still": [0.02, 4.69]}, cuts={"n": 6, "visible": 3},
                         audio={"silent_pct": 16.3, "longest_dead_air_s": 0.4, "voiced_minus_floor_db": 51.0,
                                "floor_dbfs": -61.0},
                         longest_same_picture_s=11.3))
    joined = " | ".join(w)
    assert "still opening" in joined and "3/6" in joined and "16.3%" in joined and "11.3 s" in joined
    assert "quiet bed" not in joined                       # a silent floor is dead air, not a quiet bed
    assert "quiet bed" in " ".join(rc.warnings(_rep(audio={"silent_pct": 0, "voiced_minus_floor_db": 21.7,
                                                           "floor_dbfs": -31.5})))
    assert "no audio" in " ".join(rc.warnings(_rep(has_audio=False, audio={})))


def test_engine_record_prefers_the_render_manifest(tmp_path, monkeypatch):
    v = tmp_path / "x-short.mp4"
    v.write_bytes(b"")
    (tmp_path / "x-short.inputs.json").write_text(json.dumps({"engine": {"code": "abc123", "sound": 2, "look": 2}}))
    assert rc.engine_record(v, {"sound": None}) == {"code": "abc123", "code_source": "manifest", "sound": 2, "look": 2}
    (tmp_path / "x-short.inputs.json").write_text(json.dumps({"video": "h"}))
    from studio import make_video
    monkeypatch.setattr(make_video, "code_hash", lambda: "current-hash")
    # Dec 24 review: no engine record = unknown (a pre-change render must never read as a new-engine render)
    assert rc.engine_record(v, {"sound": 2}) == {"code": None, "code_source": "unknown", "current_code": "current-hash",
                                                 "sound": 2, "look": None}


def test_rendercheck_is_report_only():
    """No gate, QC rule, uploader or backup publisher reads the watch report."""
    from pathlib import Path
    root = Path(rc.ROOT) / "studio"
    for name in ("approvals.py", "spend.py", "fallback.py", "reserve.py", "youtube_upload.py", "youtube_es.py"):
        src = (root / name).read_text()
        assert "rendercheck" not in src and ".watch.json" not in src, name
    for p in (root / "vice").glob("*.py"):
        assert "rendercheck" not in p.read_text(), p.name


# ---- a real (tiny) render ---------------------------------------------------------------------------------------
@pytest.fixture(scope="module")
def tiny(tmp_path_factory):
    if not FFMPEG:
        pytest.skip("ffmpeg not installed")
    d = tmp_path_factory.mktemp("render")
    v = d / "gta6-x-short.mp4"
    vf = ("color=c=red:s=270x480:d=2:r=30[a];testsrc2=s=270x480:d=2:r=30[b];color=c=blue:s=270x480:d=2:r=30[c];"
          "[a][b][c]concat=n=3:v=1:a=0[v]")
    af = "aevalsrc='if(between(t\\,1\\,3)\\,0.3*sin(2*PI*440*t)\\,0)':s=44100:d=6[aout]"
    subprocess.run(["nice", "-n", "10", "ffmpeg", "-v", "error", "-y", "-filter_complex", f"{vf};{af}",
                    "-map", "[v]", "-map", "[aout]", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-shortest", str(v)], check=True, timeout=120)
    v.with_suffix(".timings.json").write_text(json.dumps(
        [{"start": 0.2, "end": 1.8}, {"start": 2.2, "end": 3.8}, {"start": 4.2, "end": 5.8}]))
    return v


def test_check_measures_a_render_and_saves_next_to_it(tiny):
    rep = rc.check(tiny, save=True)
    assert rep["timings"] and rep["size"] == "270x480" and rep["has_audio"]
    assert rep["cuts"]["n"] == 2 and rep["cuts"]["visible"] == 2
    first = rep["static_opening"]["first_still"]
    assert first and first[0] < 0.1 and 1.8 <= first[1] <= 2.1       # the red still opener
    assert rep["motion"]["per_card"][1] > rep["motion"]["per_card"][0]
    assert 55 <= rep["audio"]["silent_pct"] <= 72
    assert any("still opening" in w for w in rep["warnings"]) and any("dead air" in w for w in rep["warnings"])
    saved = json.loads(tiny.with_suffix(".watch.json").read_text())
    assert saved["cuts"] == rep["cuts"] and saved["engine"]["code_source"] == "unknown"  # no .inputs.json engine
    assert saved["engine"]["code"] is None and saved["engine"]["current_code"]
    assert "engine unknown (render predates the engine record)" in rc.summary(rep)


def test_out_dir_and_no_save_leave_the_render_folder_alone(tiny, tmp_path):
    tiny.with_suffix(".watch.json").unlink(missing_ok=True)
    rc.check(tiny, out_dir=tmp_path)
    assert (tmp_path / "gta6-x-short.watch.json").exists() and not tiny.with_suffix(".watch.json").exists()
    rep = rc.check(tiny, save=False)
    assert "_saved" not in rep and not tiny.with_suffix(".watch.json").exists()


def test_cli_prints_a_summary_and_json(tiny, capsys):
    assert rc.main([str(tiny), "--no-save"]) == 0
    assert "cuts visible 2/2" in capsys.readouterr().out
    assert rc.main([str(tiny), "--no-save", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["tool"].startswith("studio.rendercheck")
    assert rc.main([str(tiny.parent / "missing.mp4")]) == 2


def test_check_without_timings_still_reports(tiny, tmp_path):
    v = tmp_path / "loose.mp4"
    shutil.copy(tiny, v)
    rep = rc.check(v, save=False)
    assert rep["timings"] is False and rep["cuts"]["n"] == 0 and rep["motion"]["per_card"] == []
    assert rep["audio"]["silent_pct"] is not None


# ---- studio.ship ------------------------------------------------------------------------------------------------
def test_ship_watch_never_raises(tmp_path, capsys):
    v = tmp_path / "a-short.mp4"

    def boom(*a):
        raise RuntimeError("ffmpeg vanished")
    assert ship.watch([v], None, check=boom) == []
    out = capsys.readouterr().out
    assert "rendercheck failed" in out and "ship goes on" in out
    assert ship.watch([v], None, check=lambda *a: {"warnings": ["still opening: x"]}) == [v]
    assert "still opening" in capsys.readouterr().out


def test_needs_watch_follows_renders_and_reports(tmp_path):
    import os
    v = tmp_path / "a-short.mp4"
    v.write_bytes(b"x")
    before = {v: v.stat().st_mtime}
    assert ship.needs_watch(v, before)                       # no report yet
    w = v.with_suffix(".watch.json")
    w.write_text("{}")
    os.utime(w, (v.stat().st_mtime + 5, v.stat().st_mtime + 5))
    assert not ship.needs_watch(v, before)                   # current report, file unchanged
    os.utime(v, (v.stat().st_mtime + 10, v.stat().st_mtime + 10))
    assert ship.needs_watch(v, before)                       # re-rendered in this run
    assert not ship.needs_watch(tmp_path / "gone.mp4", {})


def test_ship_checks_english_and_spanish_renders(tmp_path, monkeypatch):
    from studio import preflight, renderdeps
    epf = tmp_path / "episodes" / "gta6-x.json"
    epf.parent.mkdir(parents=True)
    epf.write_text(json.dumps({"slug": "gta6-x", "short": [{"text": "a"}]}))
    out = tmp_path / "output" / "gta6-x"
    out.mkdir(parents=True)
    for n in ("gta6-x-short.mp4", "gta6-x-short-es.mp4"):
        (out / n).write_bytes(b"x")
    monkeypatch.setattr(ship, "ROOT", tmp_path)
    monkeypatch.setattr(preflight, "check", lambda ep, langs: ([], []))
    monkeypatch.setattr(preflight, "log", lambda *a, **k: None)
    monkeypatch.setattr(renderdeps, "status", lambda *a, **k: "current")
    sheets, watched = [], []
    monkeypatch.setattr(ship, "check_sheet", lambda videos, dest: sheets.append(([v.name for v in videos], dest.name)))
    monkeypatch.setattr(ship, "watch", lambda videos, ep_path=None: watched.extend(v.name for v in videos))
    monkeypatch.setattr(ship, "duration", lambda p: 20.0)
    monkeypatch.setattr(ship, "run", lambda args, check=False: types.SimpleNamespace(returncode=0, stdout="", stderr=""))
    monkeypatch.setattr(sys, "argv", ["ship", str(epf)])
    assert ship.main() is None
    assert sheets == [(["gta6-x-short.mp4"], "check.jpg"), (["gta6-x-short-es.mp4"], "check-es.jpg")]
    assert sorted(watched) == ["gta6-x-short-es.mp4", "gta6-x-short.mp4"]
