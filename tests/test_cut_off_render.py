"""Dec 25: two renders of one Short shared a work folder; the join stopped at a missing card, wrote 15 of 26 seconds and
reported success. Three guards: the join stops, the quality check fails a cut-off file, one render per episode at a time."""
import json
import subprocess
import sys
import time

import pytest

from studio import make_video as mv


def _clip(p, seconds=1.0):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=108x192:r=30", "-f", "lavfi",
                    "-i", "sine=f=440:r=48000", "-t", str(seconds), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt",
                    "yuv420p", "-c:a", "aac", str(p)], check=True)
    return p


def test_join_keeps_every_card(tmp_path):
    clips = [_clip(tmp_path / f"c{i}.mp4") for i in range(3)]
    out = mv.join_clips(tmp_path / "l.txt", clips, tmp_path / "o.mp4")
    assert mv.duration(out) >= 2.9


def test_join_stops_when_a_card_is_missing_or_empty(tmp_path):
    clips = [_clip(tmp_path / "c0.mp4"), tmp_path / "gone.mp4", _clip(tmp_path / "c2.mp4")]
    with pytest.raises(SystemExit, match="missing card"):
        mv.join_clips(tmp_path / "l.txt", clips, tmp_path / "o.mp4")
    clips[1].write_bytes(b"")
    with pytest.raises(SystemExit, match="missing card"):
        mv.join_clips(tmp_path / "l.txt", clips, tmp_path / "o.mp4")


@pytest.mark.parametrize("script_end,want", [(1.8, "pass"), (5.0, "fail")])
def test_quality_check_fails_a_video_that_ends_before_its_script(tmp_path, script_end, want):
    from studio.vice import qc
    v = _clip(tmp_path / "x-short.mp4", 2.0)
    (tmp_path / "x-short.timings.json").write_text(json.dumps([{"start": 0.2, "end": 1.0, "text": "a"},
                                                               {"start": 1.2, "end": script_end, "text": "b"}]))
    rep = qc.check(v, use_whisper=False)
    assert [r["status"] for r in rep["checks"] if r["check"] == "complete"] == [want]


def test_second_render_of_the_same_episode_waits(tmp_path):
    from studio import ship
    hold = subprocess.Popen([sys.executable, "-c", "import sys, time; from pathlib import Path; from studio import ship; "
                             "k = ship.one_at_a_time(Path(sys.argv[1])); print('held', flush=True); time.sleep(1.5)",
                             str(tmp_path / "x")], stdout=subprocess.PIPE, text=True, cwd=ship.ROOT)
    assert hold.stdout.readline().strip() == "held"
    t = time.time()
    ship.one_at_a_time(tmp_path / "x").close()
    assert time.time() - t > 0.5
    ship.one_at_a_time(tmp_path / "y").close()  # another episode never waits
    hold.wait()
