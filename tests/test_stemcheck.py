"""Narration check against the known voice files (studio/stemcheck.py, Dec 24). The mixes here are built from made-up
voices (syllable-shaped noise, no TTS) over a chord + drum bed, then really damaged: a cut, a misplaced line, a dropout,
a file that stops early. Each damage must be found, and only an undamaged mix may clear a word-timing finding."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from studio import audiodirector as ad
from studio import stemcheck as sc

SR = sc.SR
CAPTIONS = [0.2, 3.7, 7.4, 11.0, 14.6]


def voice(seed, seconds=3.0):
    """Speech-like: band-limited noise in ~5 syllables a second with short gaps, 0.05 s of silence at both ends."""
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    x = sc.band(rng.standard_normal(n))
    x /= np.abs(x).max()
    env, k = np.zeros(n), int(0.05 * SR)
    while k < n - int(0.3 * SR):
        d = int(rng.uniform(0.12, 0.24) * SR)
        env[k:k + d] = np.maximum(env[k:k + d], np.sin(np.linspace(0, np.pi, d)) ** 0.5 * rng.uniform(0.6, 1.0))
        k += int(d * 0.9)
    return (0.5 * x * env).astype(np.float32)


VOICES = [voice(s) for s in range(5)]


def bed(n):
    t = np.arange(n) / SR
    chord = sum(np.sin(2 * np.pi * f * t) for f in (220, 261.6, 329.6, 523.3))
    kick = np.sin(2 * np.pi * 60 * t) * np.exp(-((t * 2) % 1.0) * 8)
    return (0.012 * chord + 0.05 * kick).astype(np.float32)


def mix(lags=(0, 0, 0, 0, 0), gain=0.6, music=1.0):
    n = int(18.0 * SR)
    x = np.zeros(n, np.float32)
    for v, c, lag in zip(VOICES, CAPTIONS, lags):
        a = int((c + lag) * SR)
        x[a:a + len(v)] += gain * v[:max(0, n - a)]
    return x + music * bed(n)


def measure(x):
    return sc.measure(x, VOICES, CAPTIONS)


def whisper_says(offsets, tail_missing=0):
    """The audio director's own verdict when Whisper puts the first word of each line at these offsets."""
    r = {"lang": "es", "aesthetics": {}, "speaker": {"lines": []},
         "signal": {"clip_events": [], "silence_events": [], "loudness_profile": [0.0] * 160, "end_db": -70.0,
                    "duration": 18.0, "script_end": 17.6},
         "speech": {"deletions": [], "substitutions": [], "tail_missing": tail_missing,
                    "median_offset": float(np.median(offsets)), "line_offsets": dict(enumerate(offsets)),
                    "line_starts": dict(enumerate(np.add(CAPTIONS, offsets)))}}
    return ad.decide(r, ad.config()["thresholds"])


# the jewelry-store Spanish Short of Dec 24: the last line's first word "heard" 0.27 s early, nothing cut
FALSE_ALARM = [-0.2, 0.12, 0.14, 0.16, -0.27]


def shifted(x, at, seconds):
    a, n = int(at * SR), int(seconds * SR)
    return np.concatenate([x[:a], x[a + n:]])


def test_whole_mix_is_in_place_and_clears_the_false_cut():
    rep = dict(measure(mix(lags=(0.02, 0.05, 0.07, 0.09, 0.11))), available=True)
    assert rep["intact"] and rep["in_place"] == rep["windows"] > 300 and rep["over_bed_db"] > 6
    verdict, found = whisper_says(FALSE_ALARM)
    assert verdict == "FAIL" and [f["type"] for f in found] == ["abrupt_cut"]
    keep, cleared = sc.reconcile(found, rep, 0)
    assert keep == [] and [f["type"] for f in cleared] == ["abrupt_cut"] and "in place" in cleared[0]["cleared"]


@pytest.mark.parametrize("seconds", [0.1, 0.2, 0.38, 0.6])
def test_real_cut_is_found_where_it_is_and_never_cleared(seconds):
    rep = dict(measure(shifted(mix(), 8.6, seconds)), available=True)
    assert not rep["intact"]
    cut = [f for f in rep["faults"] if f["type"] == "abrupt_cut"]
    assert any(abs(f["t"] - 8.6) < 0.3 for f in cut)
    assert any(abs(f["s"] - seconds) <= 0.05 for f in cut)  # and how much is gone
    for found in ([], whisper_says(FALSE_ALARM)[1]):  # Whisper noticed nothing, or gave the same finding as above
        keep, cleared = sc.reconcile(found, rep, 0)
        assert cleared == [] and any(f["type"] == "abrupt_cut" and f["severity"] == "critical" for f in keep)


def test_dropout_under_running_music_is_found():
    x = mix()
    a = int(12.0 * SR)
    x[a:a + int(0.2 * SR)] = bed(len(x))[a:a + int(0.2 * SR)]  # the voice drops out, the bed goes on
    rep = measure(x)
    assert any(f["type"] == "abrupt_cut" and abs(f["t"] - 12.0) < 0.2 for f in rep["faults"])


def test_whoosh_over_a_fading_word_is_not_a_cut_but_a_cut_under_it_is():
    """gta6-mod-shops (es), Dec 24: the next card's whoosh is 12-16 dB over the last word's fade, nothing is cut."""
    fade = VOICES[2].copy()
    last = np.flatnonzero(np.abs(fade) > 0.05)[-1]
    a = last - int(0.12 * SR)
    fade[a:] *= np.r_[np.linspace(0.45, 0.1, last - a), np.full(len(fade) - last, 0.1)].astype(np.float32)
    voices = VOICES[:2] + [fade] + VOICES[3:]
    x = mix()
    c = int(CAPTIONS[2] * SR)
    x[c:c + len(fade)] += 0.6 * (fade - VOICES[2])
    t = np.arange(int(0.3 * SR)) / SR
    w = 0.35 * sc.band(np.random.default_rng(9).standard_normal(len(t))) * np.sin(np.pi * t / 0.3)
    x[c + a:c + a + len(w)] += w.astype(np.float32)
    assert sc.measure(x, voices, CAPTIONS)["intact"]
    assert not sc.measure(shifted(x, 8.6, 0.1), voices, CAPTIONS)["intact"]
    gone = x.copy()
    gone[c + a - int(0.25 * SR):c + a] = bed(len(x))[c + a - int(0.25 * SR):c + a]
    assert not sc.measure(gone, voices, CAPTIONS)["intact"]


@pytest.mark.parametrize("lags,kind", [((0, 0, -0.15, 0, 0), "abrupt_cut"), ((0, 0, 0.15, 0.15, 0.15), "inserted_gap"),
                                       ((0.3,) * 5, "sync_offset"), ((-0.3,) * 5, "sync_offset")])
def test_real_misalignment_is_a_fault(lags, kind):
    rep = dict(measure(mix(lags=tuple(max(x, -c) for x, c in zip(lags, CAPTIONS)))), available=True)
    assert not rep["intact"] and kind in [f["type"] for f in rep["faults"]]
    assert sc.reconcile(whisper_says(FALSE_ALARM)[1], rep, 0)[1] == []


def test_a_sync_finding_is_never_cleared():
    """Dec 24 review: a finished mix moved 0.25 s early (its voice 0.16 s ahead of the captions) was cleared to PASS."""
    says = [{"type": "sync_offset", "start": 0, "end": 17.5, "severity": "critical", "evidence": "narration starts early"}]
    early = dict(measure(mix(lags=tuple(max(-0.15, -c) for c in CAPTIONS))), available=True)
    assert not early["intact"] and "sync_offset" in [f["type"] for f in early["faults"]]
    assert sc.reconcile(says, early, 0)[1] == []
    whole = dict(measure(mix()), available=True)
    assert whole["intact"] and sc.reconcile(says, whole, 0) == (says, [])


def test_file_that_stops_on_the_last_word():
    x = mix()
    last = np.flatnonzero(np.abs(VOICES[-1]) > 0.05)[-1] / SR
    end = CAPTIONS[-1] + last - 0.12
    rep = dict(measure(x[:int(end * SR)]), available=True)
    assert not rep["intact"] and rep["end_margin"] < -0.1
    found = [{"type": "truncated_ending", "start": 17, "end": 17.5, "severity": "critical", "evidence": ""}]
    assert sc.reconcile(found, rep, 0)[1] == []


def test_truncated_ending_needs_every_last_word_heard():
    rep = dict(measure(mix()), available=True)
    assert rep["end_margin"] > 0
    found = [{"type": "truncated_ending", "start": 17, "end": 17.5, "severity": "critical", "evidence": ""}]
    assert len(sc.reconcile(found, rep, 0)[1]) == 1
    for missing in (1, 2, None):
        assert sc.reconcile(found, rep, missing) == (found, [])


def test_other_findings_are_never_cleared():
    rep = dict(measure(mix()), available=True)
    found = [{"type": t, "start": 1, "end": 2, "severity": "critical", "evidence": ""}
             for t in ad.DEFECTS + ["low_quality"] if t not in ("abrupt_cut", "sync_offset", "truncated_ending")]
    assert len(found) >= 7 and sc.reconcile(found, rep, 0) == (found, [])


def test_missing_line_or_wrong_voice_files_clear_nothing():
    x = mix()
    a = int(CAPTIONS[2] * SR)
    x[a:a + len(VOICES[2])] = bed(len(x))[a:a + len(VOICES[2])]
    wrong = sc.measure(mix(), [voice(s) for s in range(50, 55)], CAPTIONS)
    for rep, n in ((measure(x), 1), (wrong, 5)):
        assert not rep["intact"] and sum(f["type"] == "missing_line" for f in rep["faults"]) == n
        assert sc.reconcile(whisper_says(FALSE_ALARM)[1], dict(rep, available=True), 0)[1] == []


def test_nothing_measured_clears_nothing(tmp_path):
    (tmp_path / "a-short.mp4").write_bytes(b"")
    rep = sc.check(tmp_path / "a-short.mp4")
    assert not rep["available"] and not rep["intact"] and rep["why"]
    found = whisper_says(FALSE_ALARM)[1]
    assert sc.reconcile(found, rep, 0) == (found, [])
    assert sc.reconcile(found, {"available": False, "intact": True}, 0) == (found, [])


def test_voice_files_must_match_the_lines(tmp_path):
    work = tmp_path / "work_x-short"
    work.mkdir()
    for i in range(3):
        (work / f"vo_{i:02d}.wav").write_bytes(b"x")
        (work / f"vo_{i:02d}.align.json").write_text("{}")
    mp4 = tmp_path / "x-short.mp4"
    assert [p.name for p in sc.voice_files(mp4, 3)] == ["vo_00.wav", "vo_01.wav", "vo_02.wav"]
    assert sc.voice_files(mp4, 2) is None and sc.voice_files(mp4, 4) is None
    assert sc.voice_files(tmp_path / "gone-short.mp4", 3) is None


def test_lines_are_voiced_again_only_when_it_is_sure_what_was_read(tmp_path, monkeypatch):
    from studio import make_video
    said = []
    monkeypatch.setattr(sc, "ROOT", tmp_path)
    monkeypatch.setattr(make_video, "tts", lambda t, v, r, out: said.append((t, v, r)) or out)
    monkeypatch.setattr(sc, "_audio", lambda p: np.zeros(int(2.0 * SR)))  # every line voiced again lasts 2.00 s
    (tmp_path / "episodes").mkdir()
    out = tmp_path / "output" / "x"
    out.mkdir(parents=True)
    ep = {"rate": "+8%", "rate_es": "+4%", "short": [{"text": "One.", "text_es": "Uno.", "say_es": "Uuno."},
                                                      {"text": "Two.", "text_es": "Dos.", "pad": 0.5}]}
    (tmp_path / "episodes" / "x.json").write_text(json.dumps(ep))
    mp4, man = out / "x-short-es.mp4", {"lang": "es", "item": "short", "voice": "piper:es_MX-claude-high"}
    shown = [{"text": "One.", "text_es": "Uno.", "start": 0.2, "end": 1.95},
             {"text": "Two.", "text_es": "Dos.", "start": 2.4, "end": 4.45}]
    (out / "x-short-es.inputs.json").write_text(json.dumps(man))
    assert len(sc.voice_again(mp4, shown, tmp_path)) == 2
    assert said == [("Uuno.", man["voice"], "+4%"), ("Dos.", man["voice"], "+4%")]
    said_once = len(said)
    assert sc.voice_again(mp4, [shown[0], dict(shown[1], text_es="Tres.")], tmp_path) is None  # edited since: not voiced
    assert len(said) == said_once
    assert sc.voice_again(mp4, [shown[0], dict(shown[1], end=4.49)], tmp_path) is None  # another reading: 0.04 s longer
    del said[said_once:]
    for v in ("recorded:everygen-viral-adam", "eleven:abc", "openai:nova", None):
        (out / "x-short-es.inputs.json").write_text(json.dumps(dict(man, voice=v)))
        assert sc.voice_again(mp4, shown, tmp_path) is None
    assert len(said) == 2


def test_timestamp_jump_is_reported(monkeypatch):
    step = 1024 / SR
    t, rows = 0.0, []
    for i in range(200):
        gap = 0.0933 if i == 120 else 0.0
        rows.append(f"{t:.6f},{step + gap:.6f}")
        t += step + gap
    monkeypatch.setattr(sc.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": "\n".join(rows)})())
    holes = sc.timestamp_holes("x.mp4")
    assert len(holes) == 1 and holes[0][0] == pytest.approx(121 * step, abs=0.01)
    assert holes[0][1] == pytest.approx(0.093, abs=0.002)


def test_stricter_than_the_word_timing_rule_and_report_only():
    thr = ad.config()["thresholds"]
    assert sc.STEP_S < thr["cut_step_s"] == 0.2 and sc.GONE_S < thr["cut_step_s"] and sc.SYNC_S <= thr["offset_center"] + thr["offset_tol_s"]
    assert -sc.EARLY_S >= thr["offset_center"] - thr["offset_tol_s"]  # early side: never looser than the director
    src = Path(sc.__file__).read_text()
    assert not re.search(r"approvals|youtube|postguard|spend", src) and "not a human" in src


def test_another_reading_of_the_lines_is_never_a_fault():
    """gta6-snap-gun-how-to (es) of Dec 20, voiced again on Dec 24 after the voicing code changed: real lengths."""
    lines = [4.3, 3.83, 6.09, 2.21, 1.14]
    timings, t = [], 0.0
    for x in lines:
        timings.append({"start": round(t + 0.2, 2), "end": round(t + 0.2 + x, 2)})
        t += x + 0.45
    own = [x + 0.25 + d for x, d in zip(lines, (0.005, -0.004, 0.0, 0.003, -0.005))]
    again = [x + d for x, d in zip(lines, (0.216, 0.199, 0.296, 0.275, 0.265))]
    assert sc.same_reading(own, timings, [0.2] * 5)
    assert not sc.same_reading(again, timings, [0.2] * 5) and not sc.same_reading(own[:4], timings, [0.2] * 5)
