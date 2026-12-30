"""Dec 30 (owner: "improve video production"; our own 3D scenes may move): a card with "moving": true plays the loop beside
its own drawing. Nothing else can move this way, a missing loop stops the render, and still cards draw as before."""
import subprocess

import numpy as np
import pytest
from PIL import Image

from studio import cardphotos, charts, renderdeps


def frame(video, at):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", str(video), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(480, 270, 3).astype(int)


@pytest.mark.parametrize("bg", ["photo:media/official/vice-city-01.jpg", "photo:media/gameplay/x.jpg", "vice", "", "photo:media/art/unknown.jpg"])
def test_only_our_own_drawings_can_move(bg):
    with pytest.raises(ValueError):
        charts.moving_file({"bg": bg, "moving": True})


def test_a_still_card_never_looks_for_a_loop():
    assert charts.moving_file({"bg": "photo:media/official/vice-city-01.jpg"}) is None
    assert charts.moving_file(None) is None


def test_a_missing_loop_stops_the_render(monkeypatch):
    monkeypatch.setattr(cardphotos, "own_art", lambda bg: True)
    with pytest.raises(FileNotFoundError):
        charts.moving_file({"bg": "photo:media/art/no-such-loop.jpg", "moving": True})


def test_the_card_plays_the_loop(tmp_path, monkeypatch):
    pics = tmp_path / "p"
    pics.mkdir()
    for i, c in enumerate([(200, 20, 20)] * 5 + [(20, 20, 200)] * 5):
        Image.new("RGB", (180, 320), c).save(pics / f"{i:02d}.png")
    loop = tmp_path / "loop.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "10", "-i", f"{pics}/%02d.png", "-pix_fmt", "yuv420p", str(loop)], check=True)
    monkeypatch.setattr(charts, "moving_file", lambda spec: loop if spec.get("moving") else None)
    monkeypatch.setattr(charts, "_card_photo", lambda *a: Image.new("RGB", (int(270 * charts.ZOOM), int(480 * charts.ZOOM)), (20, 200, 20)))
    spec = {"type": "kinetic", "text": "HI", "band": "top", "bg": "photo:media/art/x.jpg"}
    low = slice(300, 460)                                                     # below the lettering
    out = charts.render(dict(spec, moving=True), 2.0, 270, 480, tmp_path / "m.mp4")
    red, blue, again = (frame(out, t)[low].mean((0, 1)) for t in (.25, .75, 1.25))
    assert red[0] > 150 > red[2] and blue[2] > 150 > blue[0] and again[0] > 150   # plays, then starts over
    still = frame(charts.render(spec, 1.0, 270, 480, tmp_path / "s.mp4"), .5)[low].mean((0, 1))
    assert still[1] > 150 and still[0] < 80                                    # without the word it is the picture


def test_a_changed_loop_means_render_again(tmp_path, monkeypatch):
    art = tmp_path / "media" / "art"
    art.mkdir(parents=True)
    (art / "a.jpg").write_bytes(b"1")
    (art / "a.mp4").write_bytes(b"1")
    monkeypatch.setattr(renderdeps, "ROOT", tmp_path)
    still, card = {"bg": "photo:media/art/a.jpg"}, {"bg": "photo:media/art/a.jpg", "moving": True}
    assert list(renderdeps.art_files(still)) == ["media/art/a.jpg"]
    before = renderdeps.art_files(card)
    (art / "a.mp4").write_bytes(b"2")
    assert len(before) == 2 and renderdeps.art_files(card) != before


@pytest.mark.parametrize("word", [1, "yes", "true"])
def test_only_the_plain_true_moves(word):
    with pytest.raises(ValueError, match="must be true or left out"):
        charts.moving_file({"bg": "photo:media/art/mini-race.jpg", "moving": word})


def test_a_moving_hook_before_a_payoff_picture_stands_still():
    """Dec 30 review: the hook gets the next card's picture as its background, so it may not ask for a loop any more."""
    from pathlib import Path
    line = [x for x in (Path(charts.__file__).parent / "make_video.py").read_text().splitlines() if 'bg=f"still:{st}"' in x]
    assert len(line) == 1 and "moving=False" in line[0]
    assert charts.moving_file({"bg": "still:/tmp/x.png", "moving": False}) is None
