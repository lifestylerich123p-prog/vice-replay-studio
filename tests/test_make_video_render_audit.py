"""Dec 22 render audit (RV-1, RV-4, RV-8): what render_segment hands to the map card and to ffmpeg, and Piper takes."""
import hashlib
from pathlib import Path

import pytest

from studio import brand, charts
from studio import make_video as mv


def _render(tmp_path, monkeypatch, seg):
    """render_segment with ffmpeg, the voice length and the chart clip stubbed: returns (filter graph, chart spec)."""
    calls, specs = [], []
    monkeypatch.setattr(mv, "run", lambda cmd: calls.append(cmd))
    monkeypatch.setattr(mv, "duration", lambda p: 2.0)
    monkeypatch.setattr(charts, "load_map", lambda strict=False: None)

    def fake_render(spec, dur, w, h, out, seed=0):
        specs.append(spec)
        Path(out).write_bytes(b"x")
        return Path(out)
    monkeypatch.setattr(charts, "render", fake_render)
    mv.render_segment(1, dict(seg, _align=False), tmp_path / "vo.wav", 1080, 1920, True, tmp_path, [])
    cmd = calls[-1]
    return cmd[cmd.index("-filter_complex") + 1], specs[-1]


def test_a_pin_the_view_cant_lift_renders_its_card_without_captions(tmp_path, monkeypatch):
    """Dec 22 (audit RV-1): captions covered pin #52 and its label (ES Mile Zero). A card whose final pin still ends in
    the caption band loses its captions; any other map card keeps them."""
    fc, _ = _render(tmp_path, monkeypatch, {"text": "It is on Abismo Key.", "headline": "ABISMO KEY",
                                           "chart": {"type": "map", "at": "Abismo Key", "label": "Spot", "n": 1}})
    assert "subtitles=" not in fc
    fc, _ = _render(tmp_path, monkeypatch, {"text": "Mile Zero Air Station, west of Key Lento.", "headline": "MILE ZERO",
                                           "chart": {"type": "map", "at": "Mile Zero Air Station", "dy": -0.02, "n": 1}})
    assert "subtitles=" in fc  # the view now lifts this pin above the captions


def test_a_wrapped_headline_moves_the_map_series_badge_under_the_slab(tmp_path, monkeypatch):
    """Dec 22 (audit RV-8): 'DÓNDE ESTÁ EL CANGREJO GIGANTE' wraps to 2 lines (slab down to ~31%) and hid LUGAR #53.
    render_segment tells the map card where the slab ends; the badge goes under it."""
    import numpy as np
    head = "DÓNDE ESTÁ EL CANGREJO GIGANTE"
    _, spec = _render(tmp_path, monkeypatch, {"text": "Está en Vice Beach.", "headline": head, "_lang": "es",
                                             "chart": {"type": "map", "at": "Vice Beach", "n": 53, "spot": 53,
                                                       "spot_lang": "es"}})
    bottom = brand.headline_bottom(head, 1080, 1920, True)
    assert bottom > brand.headline_bottom("MILE ZERO", 1080, 1920, True) and bottom > 0.262 * 1920
    assert abs(spec["_slab_y1"] * 1920 - bottom) < 2
    # the badge as drawn sits below the slab, so it is still visible once the headline overlay is on top
    monkeypatch.undo()  # the real map loader again
    frame = charts.map_frame(None, dict(spec, _dur=2.0), 1.9, 1080, 1920).convert("RGBA")
    frame.alpha_composite(brand.headline_card(head, 1080, 1920, True, None, None, "es"))
    a = np.asarray(frame.convert("RGB"))
    below = a[bottom + 2:bottom + 130, 40:400]
    assert np.all(below == np.array(brand.PINK, np.uint8), axis=2).sum() > 5000


def test_piper_runs_seeded_per_take(tmp_path, monkeypatch):
    """Dec 22 (audit RV-4): Piper drew new random noise on every run (5/5 Spanish reserve restores differed). Each run
    now seeds onnxruntime first: same line + take = same seed; another take = another seed."""
    seen = []

    def fake_run(cmd, **kw):
        seen.append(cmd)
        Path(cmd[cmd.index("-f") + 1]).write_bytes(b"RIFF" + b"\0" * 2000)
        return type("R", (), {"returncode": 0, "stderr": ""})()
    monkeypatch.setattr(mv.subprocess, "run", fake_run)
    monkeypatch.setattr(mv, "peak_limit", lambda wav: None)
    monkeypatch.setattr(mv, "VOICE_DIR", tmp_path)
    (tmp_path / "es_MX-claude-high.onnx").write_bytes(b"x")
    for take in (0, 0, 1):
        mv.piper_tts("Hola.", "piper:es_MX-claude-high", 1.08, tmp_path / f"t{len(seen)}.wav", take)
    assert all("set_seed" in " ".join(c) for c in seen)
    seeds = [c[c.index("-c") + 2] for c in seen]
    assert seeds[0] == seeds[1] != seeds[2]


@pytest.mark.skipif(not (mv.VOICE_DIR / "es_MX-claude-high.onnx").exists(), reason="Piper voice model not downloaded")
def test_piper_line_is_reproducible(tmp_path):
    """The real voice: the same line twice gives the same wav (it differed on every run before)."""
    a = mv.piper_tts("Mile Zero Air Station, al oeste de Key Lento.", "piper:es_MX-claude-high", 1.08, tmp_path / "a.wav")
    b = mv.piper_tts("Mile Zero Air Station, al oeste de Key Lento.", "piper:es_MX-claude-high", 1.08, tmp_path / "b.wav")
    assert hashlib.sha256(Path(a).read_bytes()).digest() == hashlib.sha256(Path(b).read_bytes()).digest()
