"""Dec 28 (owner: "run on leess credits but but work even better than now"): the picture a render is checked by must be
readable and show every card; four frames 152 px wide hid small lettering."""
import json
import shutil
import subprocess

import pytest
from PIL import Image

from studio import ship

CARDS = [{"start": 0.2, "end": 3.0}, {"start": 3.4, "end": 6.0}, {"start": 6.4, "end": 8.0}]


def test_one_moment_per_card_plus_the_opening_frame():
    t = ship.card_times(CARDS, 8.2)
    assert t[0] == 0.0 and len(t) == 4
    assert all(c["start"] < x < c["end"] for c, x in zip(CARDS, t[1:]))


@pytest.mark.parametrize("timings, d", [
    (None, 8.2), ([], 8.2), ("x", 8.2), ([{"start": 0}], 8.2), (CARDS * 3, 8.2),
    (CARDS, 5.0),    # a longer, older render
    (CARDS, 60.0)])  # a much longer newer one
def test_times_of_another_render_are_not_used(timings, d):
    assert ship.card_times(timings, d) is None


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_sheets_are_readable_and_every_video_gets_one(tmp_path):
    for name, size in (("a-short.mp4", "270x480"), ("b.mp4", "480x270")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=red:s={size}:d=8.2:r=5",
                        "-pix_fmt", "yuv420p", str(tmp_path / name)], check=True)
    (tmp_path / "a-short.timings.json").write_text(json.dumps(CARDS))
    (tmp_path / "check-9.jpg").write_text("left by an earlier render")
    (tmp_path / "check-es.jpg").write_text("the Spanish sheet")
    pages = ship.check_sheet([tmp_path / "a-short.mp4", tmp_path / "b.mp4"], tmp_path / "check.jpg")
    assert [p.name for p in pages] == ["check.jpg", "check-2.jpg"]
    assert Image.open(pages[0]).width == 4 * 378 and Image.open(pages[1]).width == 2 * 640
    assert not (tmp_path / "check-9.jpg").exists() and (tmp_path / "check-es.jpg").exists()
    assert not list(tmp_path.glob("_f*"))
