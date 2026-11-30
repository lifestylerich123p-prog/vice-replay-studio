import json
import subprocess

from studio import footage_intake as fi


def _video(path, seconds=2):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc=duration={seconds}:size=320x240:rate=10",
                    "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", str(seconds), "-shortest",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True)


def test_test_id_from_name_or_folder(tmp_path):
    assert fi.test_id("T3-garage-capacity.mp4") == "T3"
    assert fi.test_id(tmp_path / "B1 mask" / "clip.mp4") == "B1"
    assert fi.test_id("vacation-2025.mp4") is None
    assert fi.test_id("T9-unknown.mp4") is None   # not a planned test


def test_intake_records_draft_and_skips_duplicates(tmp_path):
    rec_dir = tmp_path / "rec"
    rec_dir.mkdir()
    v = rec_dir / "T3-garage-capacity.mp4"
    _video(v)
    (rec_dir / "notes.txt").write_text("T3: second car asked to replace the first (0:01)\nrandom line\n")
    clips, log, out = tmp_path / "clips.json", tmp_path / "log.json", tmp_path / "intake"
    r = fi.intake(v, clips_path=clips, log_path=log, intake_dir=out, do_transcribe=False)
    assert r["test"] == "T3" and r["question"].startswith("How many vehicles")
    assert r["draft_test_record"]["result"] is None          # a draft is never a test result
    assert r["owner_notes"] == ["T3: second car asked to replace the first (0:01)"]
    assert r["outputs"]["es_short"].startswith("¿Cuántos carros")
    assert (out / r["sha256"][:12] / "contact-sheet.jpg").exists()
    c = json.loads(clips.read_text())["clips"]
    assert c[0]["source"] == "owner-capture" and "game_version" in c[0]["missing"]
    before = v.read_bytes()
    again = fi.intake(v, clips_path=clips, log_path=log, intake_dir=out, do_transcribe=False)
    assert again["skipped"] and v.read_bytes() == before      # original untouched, duplicate recognised
    assert len(json.loads(clips.read_text())["clips"]) == 1
