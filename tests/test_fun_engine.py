"""Dec 23 fun-to-watch engine upgrade: "sound": 2 (voice-normalised mix, tonal reveal hits, bar-aligned bed start) and
"look": 2 (countdown slab de-duplication, neutral photo rotation, pink/cyan tint). Booked and reserve Shorts are
re-rendered on fresh containers, so an episode WITHOUT the keys must take exactly the old code path: the frozen values
below were produced by the code at the commit before this change (git show HEAD:studio/<file>.py, Dec 23)."""
import json
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np
import pytest

from studio import cardphotos, charts, make_video as mv, renderdeps, sound

AAC = ["-c:a", "aac", "-b:a", "192k"]
# make_video.mix_audio("v.mp4", music, sfx, "o.mp4", AAC, level, duck) with duration 12.345 s, from the pre-change code
BEFORE_MIX = {
    ("m.wav", "s.wav", 0.16, 6): ["ffmpeg", "-y", "-v", "error", "-i", "v.mp4", "-stream_loop", "-1", "-i", "m.wav", "-i",
                                  "s.wav", "-filter_complex", "[0:a]asplit=2[v][key];[1:a]volume=0.16,afade=t=in:d=0.8,"
                                  "afade=t=out:st=9.845:d=2.5,atrim=0:12.345,aformat=sample_rates=48000:channel_layouts="
                                  "stereo[mraw];[mraw][key]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350"
                                  "[m];[2:a]volume=0.55,aformat=sample_rates=48000:channel_layouts=stereo[s];[v][m][s]amix="
                                  "inputs=3:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy",
                                  "-c:a", "aac", "-b:a", "192k", "o.mp4"],
    ("m.wav", None, 0.45, 2.5): ["ffmpeg", "-y", "-v", "error", "-i", "v.mp4", "-stream_loop", "-1", "-i", "m.wav",
                                 "-filter_complex", "[0:a]asplit=2[v][key];[1:a]volume=0.45,afade=t=in:d=0.8,afade=t=out:"
                                 "st=9.845:d=2.5,atrim=0:12.345,aformat=sample_rates=48000:channel_layouts=stereo[mraw];"
                                 "[mraw][key]sidechaincompress=threshold=0.03:ratio=2.5:attack=15:release=350[m];[v][m]"
                                 "amix=inputs=2:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]", "-c:v",
                                 "copy", "-c:a", "aac", "-b:a", "192k", "o.mp4"],
    (None, "s.wav", 0.16, 6): ["ffmpeg", "-y", "-v", "error", "-i", "v.mp4", "-i", "s.wav", "-filter_complex",
                               "[0:a]asplit=2[v][key];[key]anullsink;[1:a]volume=0.55,aformat=sample_rates=48000:"
                               "channel_layouts=stereo[s];[v][s]amix=inputs=2:duration=first:normalize=0[a]", "-map",
                               "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "o.mp4"],
    (None, None, 0.16, 6): ["ffmpeg", "-y", "-v", "error", "-i", "v.mp4", "-filter_complex", "[0:a]asplit=2[v][key];"
                            "[key]anullsink;[v]amix=inputs=1:duration=first:normalize=0[a]", "-map", "0:v", "-map", "[a]",
                            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "o.mp4"],
}
FALLBACK = ["Inside, you can usually disable the alarm and destroy the footage.",
            "The safe code is usually written in the office.",
            "Those jobs get you the Snap Gun: use it on the back door.",
            "Sell to a fence: Yasmani pays the most."]
OTHER = ["Steal the fastest car in the garage", "A hidden easter egg on the map", "Vice City beach at night",
         "Ranking the Squalo boat"]
_O = "media/official/"
BEFORE_PICKS = {  # cardphotos.reset(); [pick(text, i) for i in range(6)]
    FALLBACK[0]: ["car-vapid-stanier-01", "vice-city-22", "stock-305-03", "vice-city-01", "vice-city-08", "vice-city-10"],
    FALLBACK[1]: ["vice-city-22", "stock-305-03", "vice-city-26", "vice-city-27", "vice-city-08", "vice-city-01"],
    FALLBACK[2]: ["vice-city-10", "vice-city-08", "vice-city-11", "vice-city-22", "stock-305-03", "vice-city-26"],
    FALLBACK[3]: ["car-grotti-cheetah-01", "vice-city-11", "vice-city-27", "vice-city-26", "stock-305-03", "vice-city-08"],
    OTHER[0]: ["rideout-customs-02", "car-grotti-cheetah-04", "car-vapid-buggy-02", "car-canis-one-eyed-willie-02",
               "car-vapid-buggy-03", "wyman-car-collection-04"],
    OTHER[1]: ["mount-kalaga-01", "grassrivers-05", "mount-kalaga-02", "leonida-keys-02", "mount-kalaga-06",
               "mount-kalaga-04"],
    OTHER[2]: ["vice-city-01", "vice-city-08", "vice-city-11", "vice-city-22", "vice-city-26", "vice-city-10"],
    OTHER[3]: ["car-squalo-01", "car-squalo-02", "leonida-keys-01", "leonida-keys-04", "leonida-keys-06",
               "leonida-keys-07"],
}
# cardphotos.reset(); [pick(t, i) for i, t in enumerate(FALLBACK + OTHER)] (one video: no repeats)
BEFORE_SEQUENCE = ["car-vapid-stanier-01", "stock-305-03", "vice-city-11", "vice-city-26", "car-vapid-buggy-03",
                   "grassrivers-05", "vice-city-22", "car-squalo-02"]
# the lowest voiced median we measured on real narration after normalising to VOICE_REF_LUFS (Dec 23: Kokoro EN
# -26.6..-27.3, Piper ES -25.6..-26.3 dBFS, 50 ms RMS frames above -50 dBFS)
REAL_VOICE_MEDIAN_FLOOR = -27.4


@pytest.fixture(autouse=True)
def _fresh_photo_pool():
    """cardphotos remembers the pictures one video used (no repeats); the picks below would leak into whichever test
    file runs next (tests/test_cardphotos.py expects a fresh pool), so every test here starts and ends fresh."""
    cardphotos.reset()
    yield
    cardphotos.reset()


def _capture(monkeypatch):
    calls = []
    monkeypatch.setattr(mv, "run", lambda cmd: calls.append(cmd) or "")
    monkeypatch.setattr(mv, "duration", lambda p: 12.345)
    return calls


# ---------- gating: no key = the old code path ----------

def test_keys_are_render_inputs_and_only_episodes_with_them_change_fingerprint():
    assert "sound" in renderdeps.SHARED_KEYS and "look" in renderdeps.SHARED_KEYS
    ep = {"short": [{"text": "Find it.", "chart": {"type": "kinetic", "lines": ["FIND IT"]}}], "mood": "bright"}
    old_keys = tuple(k for k in renderdeps.SHARED_KEYS if k not in ("sound", "look"))
    before = {"lang": "en", "item": "short", "segments": renderdeps.video_inputs(ep)["segments"],
              "episode": {k: ep[k] for k in old_keys + renderdeps.LANG_KEYS["en"] if k in ep},
              "voice_config": renderdeps._cfg_voice("en"), "lexicon": renderdeps.lexicon_hash("en"), "audio_files": {}}
    assert renderdeps.video_inputs(ep) == before  # no key: the same fingerprint as before the change
    with_keys = dict(ep, sound=2, look=2)
    assert renderdeps.h(renderdeps.video_inputs(with_keys)) != renderdeps.h(renderdeps.video_inputs(ep))
    assert renderdeps.video_inputs(with_keys)["episode"]["sound"] == 2


def test_plan_switches_need_the_exact_value():
    assert mv.sound_plan({"sound": 2}) and mv.look_plan({"look": 2})
    for ep in ({}, {"sound": 1}, {"sound": "2"}, {"sound": True}, None):
        assert not mv.sound_plan(ep) and not mv.look_plan({"look": (ep or {}).get("sound")})


def test_mix_without_sound_plan_is_byte_identical(monkeypatch):
    calls = _capture(monkeypatch)
    for (music, sfx, lvl, duck), cmd in BEFORE_MIX.items():
        calls.clear()
        mv.mix_audio("v.mp4", music, sfx, "o.mp4", AAC, music_level=lvl, duck_ratio=duck)
        assert calls == [cmd]
        calls.clear()  # the new arguments at their defaults are the same graph
        mv.mix_audio("v.mp4", music, sfx, "o.mp4", AAC, music_level=lvl, duck_ratio=duck, voice_gain_db=None,
                     music_offset=0.0)
        assert calls == [cmd]


def test_mix_with_sound_plan_normalises_voice_before_bed_and_key(monkeypatch):
    calls = _capture(monkeypatch)
    mv.mix_audio("v.mp4", "m.wav", "s.wav", "o.mp4", AAC, music_level=0.16, duck_ratio=6, voice_gain_db=-6.1,
                 music_offset=7.2)
    fc = calls[0][calls[0].index("-filter_complex") + 1]
    assert fc.startswith("[0:a]volume=-6.10dB,asplit=2[v][key];")  # the sidechain key is the normalised voice
    assert "[1:a]atrim=start=7.2000,asetpts=PTS-STARTPTS,volume=0.16,afade=t=in:d=0.8," in fc
    assert "sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350" in fc  # sidechain settings stay
    assert "[2:a]volume=0.55," in fc and fc.endswith("amix=inputs=3:duration=first:normalize=0[a]")
    calls.clear()  # episode music_level / music_duck keep working (now relative to the normalised voice)
    mv.mix_audio("v.mp4", "m.wav", None, "o.mp4", AAC, music_level=0.45, duck_ratio=2.5, voice_gain_db=0.0)
    fc = calls[0][calls[0].index("-filter_complex") + 1]
    assert fc.startswith("[0:a]volume=0.00dB,asplit") and "volume=0.45" in fc and "ratio=2.5" in fc
    assert "atrim=start" not in fc


def test_pinned_mix_is_only_for_the_new_recipe(monkeypatch):
    """Dec 24 (es-sound review): the narration stays on the picture's timeline for "recipe_version" >= 2 only. Without
    it every graph is the frozen one above, so approved renders stay byte for byte the same."""
    calls = _capture(monkeypatch)
    for (music, sfx, lvl, duck), cmd in BEFORE_MIX.items():
        calls.clear()
        mv.mix_audio("v.mp4", music, sfx, "o.mp4", AAC, music_level=lvl, duck_ratio=duck, pin=False)
        mv.mix_audio("v.mp4", music, sfx, "o.mp4", AAC, music_level=lvl, duck_ratio=duck, pin=True)
        k = cmd.index("-filter_complex") + 1
        assert calls[0] == cmd and calls[1][:k] + calls[1][k + 1:] == cmd[:k] + cmd[k + 1:]
        assert calls[1][k] == (cmd[k].replace("[0:a]", "[0:a]" + mv.PIN_VOICE, 1)[:-3] + ",atrim=0:12.345[a]")
    assert mv.loudness_filter() == mv.loudness_filter(False) == "loudnorm=I=-14:TP=-1.5:LRA=11"
    src = Path(mv.__file__).read_text()
    assert src.count("pin=_recipe2)") == 2 and "loudness_filter(_recipe2)" in src


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="needs ffmpeg")
def test_pinned_mix_keeps_the_voice_on_its_captions_without_a_hole(tmp_path):
    """Six cards joined the way the renderer joins them (AAC per card, stream copy). The old mix lets the voice slip
    later with every card; the pinned one keeps it, loses none of it, and its packets have no timestamp jump."""
    from studio import stemcheck as sc
    sr, rng, voices, parts, starts, t = sc.SR, np.random.default_rng(3), [], [], [], 0.0
    for i in range(6):
        secs = [2.31, 1.97, 2.13, 2.44, 2.05, 2.27][i]
        n = int(secs * sr)
        x = sc.band(rng.standard_normal(n)) * np.abs(np.sin(np.arange(n) / sr * np.pi * 4)) ** 0.5
        voices.append((0.4 * x / np.abs(x).max()).astype(np.float32))
        wav = tmp_path / f"v{i}.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
            w.writeframes((voices[-1] * 32767).astype("<i2").tobytes())
        part, dur = tmp_path / f"p{i}.mp4", secs + 0.45
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=64x64:r=30:d={dur}", "-i",
                        str(wav), "-af", "adelay=200:all=1,apad", "-t", str(dur), "-c:v", "libx264", "-c:a", "aac", "-ar",
                        "48000", "-ac", "2", str(part)], check=True)
        parts.append(part)
        starts.append(t + 0.2)
        t += mv.duration(part)
    (tmp_path / "l.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    joined = tmp_path / "joined.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(tmp_path / "l.txt"), "-c", "copy",
                    str(joined)], check=True)
    got = {}
    for pin in (False, True):
        mixed, final = tmp_path / f"m{pin}.mp4", tmp_path / f"f{pin}.mp4"
        mv.mix_audio(joined, None, None, mixed, AAC, pin=pin)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-af", mv.loudness_filter(pin), "-c:v", "copy",
                        *AAC, "-ar", "48000", str(final)], check=True)
        rep = sc.measure(sc._audio(final), voices, starts)
        assert rep["in_place"] == rep["windows"] > 200
        got[pin] = (rep, sc.timestamp_holes(final), mv.duration(final))
    drift = {p: got[p][0]["lines"][-1]["lag_last"] - got[p][0]["lines"][0]["lag_first"] for p in got}
    assert drift[False] > 0.03 and abs(drift[True]) <= 0.01  # 0.01: the cards' own frame rounding
    assert got[True][1] == [] and got[True][0]["intact"] and got[True][0]["end_margin"] > 0
    assert abs(got[True][2] - mv.duration(joined)) < 0.05


def test_voice_gain_and_reference():
    assert -23.0 <= mv.VOICE_REF_LUFS <= -22.4  # Kokoro af_heart as joined by the renderer (measured Dec 23)
    assert mv.voice_gain(-16.6) == pytest.approx(-6.1)
    assert mv.voice_gain(mv.VOICE_REF_LUFS) == 0.0 and mv.voice_gain(None) == 0.0
    assert mv.voice_gain(-80.0) == mv.VOICE_GAIN_LIMIT_DB and mv.voice_gain(5.0) == -mv.VOICE_GAIN_LIMIT_DB


def test_bed_offset_is_bar_aligned_deterministic_and_varied():
    for mood in ("night", "bright", "hype", "tension", "latino"):
        bpm = mv.mood_bpm(mood)
        bar = 4 * 60.0 / bpm
        offs = [mv.bed_offset(f"gta6-spot-{k}-where", bpm) for k in range(40)]
        assert all(abs(o / bar - round(o / bar)) < 1e-3 and 0 <= round(o / bar) < mv.BED_OFFSET_BARS for o in offs)
        assert len({round(o / bar) for o in offs}) >= 5
    assert mv.bed_offset("gta6-a", 118) == mv.bed_offset("gta6-a", 118)
    assert mv.bed_offset("gta6-a", None) == 0.0 and mv.bed_offset("", 118) == 0.0
    assert mv.mood_bpm("bright") == sound.MOODS["bright"][0] and mv.mood_bpm("night") == 100


def test_slab_rule_without_look_is_unchanged_and_look2_drops_step_repeats():
    cases = [("STEP 1", {"type": "countdown", "n": 1}), ("PASO 2", {"type": "countdown", "n": 2}),
             ("A REAL UFO", {"type": "kinetic", "lines": ["GTA 6 HAS", "A REAL UFO"]}),
             ("STEP 1", {"type": "text", "text": "STEP 1 now"})]
    assert [mv._said_by_card(h, c) for h, c in cases] == [False, False, True, True]  # pre-change answers
    assert [mv._said_by_card(h, c, None) for h, c in cases] == [False, False, True, True]
    assert [mv._said_by_card(h, c, 2) for h, c in cases] == [True, True, True, True]
    cd = {"type": "countdown", "n": 3, "of": 4, "label": "Open the safe"}
    assert mv._said_by_card("Step 3:", cd, 2) and mv._said_by_card("PASO #3", cd, 2)
    assert not mv._said_by_card("PS5 STEP 3", cd, 2)  # the slab adds something: keep it
    assert not mv._said_by_card("STEP 2", cd, 2)  # a different number: keep it
    assert not mv._said_by_card("STEP 3: THE SAFE", cd, 2)


# ---------- reveal hits (P8) ----------

def test_reveal_hit_times_follow_the_drawing_code():
    assert charts.reveal_hits({"type": "map", "at": "Vice City"}, 4.0) == [(pytest.approx(2.2), "ping")]
    assert charts.reveal_hits({"type": "map", "style": "route", "from": "a", "at": "b"}, 4.0) == [(2.0, "ping")]
    steps = charts.reveal_hits({"type": "map", "style": "steps", "steps": [{"at": "a"}, {"at": "b"}, {"at": "c"}]}, 3.0)
    assert [k for _, k in steps] == ["ping"] * 3 and [round(t, 3) for t, _ in steps] == [0.0, 0.8, 1.6]
    (t_area, k_area), = charts.reveal_hits({"type": "map", "style": "area", "at": "x"}, 4.0)
    assert k_area == "ping" and charts._ease(t_area / (4.0 * 0.55)) == pytest.approx(0.99, abs=1e-6)
    rows = charts.reveal_hits({"type": "list", "items": [[str(k), "IN"] for k in range(8)]}, 4.0)
    assert rows == [(pytest.approx(0.35), "ping"), (pytest.approx(0.15 + 0.4 * 5 + 0.2), "sting")]  # first + last (of 6)
    assert charts.reveal_hits({"type": "list", "items": [["a", "IN"]]}, 2.0) == [(pytest.approx(0.35), "ping")]
    assert charts.reveal_hits({"type": "quiz", "q": "?", "options": ["a", "b"], "reveal": True}, 2.0) == [(0.1, "sting")]
    for spec in ({"type": "quiz", "q": "?", "options": ["a"]}, {"type": "kinetic", "lines": ["A"]},
                 {"type": "map", "at": "x", "cover": True}, {"type": "list", "items": [["a", 1]], "cover": True}):
        assert charts.reveal_hits(spec, 3.0) == []


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg needed")
def test_chart_hits_file_is_unchanged_without_the_key(tmp_path):
    from studio import vicecards
    kin = {"type": "kinetic", "lines": ["A", "B", "C"]}
    out = charts.render(kin, 1.2, 108, 192, tmp_path / "k.mp4")
    assert json.loads(out.with_suffix(".hits.json").read_text()) == [round(x, 3) for x in vicecards.hits(kin, 1.2)]
    lst = {"type": "list", "items": [["a", "IN"], ["b", "IN"], ["c", "CUT"]]}
    out = charts.render(lst, 1.2, 108, 192, tmp_path / "l.mp4")
    assert not out.with_suffix(".hits.json").exists()  # old path: a list card never had hits
    out = charts.render(dict(lst, _sound=2), 1.2, 108, 192, tmp_path / "l2.mp4")
    assert json.loads(out.with_suffix(".hits.json").read_text()) == [[0.35, "ping"], [1.15, "sting"]]
    out = charts.render(dict(kin, _sound=2), 1.2, 108, 192, tmp_path / "k2.mp4")  # pops stay plain numbers
    assert json.loads(out.with_suffix(".hits.json").read_text()) == [round(x, 3) for x in vicecards.hits(kin, 1.2)]


def _read(path):
    with wave.open(str(path)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2)


def test_sfx_track_without_typed_hits_is_unchanged_and_old_effects_keep_their_level(tmp_path):
    args = (12.0, [2.0, 4.0, 8.0], [0.0], [1.0, 3.0, 9.0])
    plain = _read(sound.sfx_track(tmp_path / "a.wav", *args))
    assert np.array_equal(plain, _read(sound.sfx_track(tmp_path / "b.wav", *args, typed=())))
    early = _read(sound.sfx_track(tmp_path / "c.wav", *args, typed=[(3.0, "ping"), (6.9, "sting")]))
    assert np.array_equal(plain, early)  # nothing new before 7 s: same track
    typed = _read(sound.sfx_track(tmp_path / "d.wav", *args, typed=[(7.5, "ping"), (10.0, "sting"), (11.0, "bogus")]))
    sr = sound.SR
    windows = [(int(7.5 * sr), int((7.5 + 0.4) * sr)), (int(10.0 * sr), int((10.0 + 0.63) * sr))]
    keep = np.ones(len(plain), bool)
    for a, b in windows:
        keep[a:b] = False
    assert np.array_equal(plain[keep], typed[keep])  # every older effect sample is identical
    assert all(np.abs(typed[a:b].astype(int) - plain[a:b].astype(int)).max() > 0 for a, b in windows)


def test_reveal_sounds_are_tonal_and_deterministic():
    import inspect
    for make in (sound.pin_ping, sound.reveal_sting):
        x = make()
        assert np.array_equal(x, make()) and len(x) < sound.SR  # same every time, under a second
        src = inspect.getsource(make)
        assert "rng" not in src and "random" not in src and "noise" not in src.split('"""')[-1]
        spec = np.abs(np.fft.rfft(x)) ** 2
        top = np.sort(spec)[::-1]
        assert top[: len(top) // 100].sum() / spec.sum() > 0.9  # energy in a few partials, not spread like noise
        flat = np.exp(np.mean(np.log(spec + 1e-12))) / np.mean(spec)
        assert flat < 0.01
    assert set(sound.TYPED) == {"ping", "sting"} and sound.REVEAL_MIN_T == 7.0


def _speechlike(seconds=8.0, sr=48000, seed=3):
    """Syllable-shaped harmonic bursts with pauses and a 12 dB spread of syllable levels (a voice-like level profile),
    peaking near full scale like Piper's raw lines."""
    rng = np.random.default_rng(seed)
    out, t = np.zeros(int(seconds * sr)), 0.05
    while t < seconds - 0.4:
        dur = rng.uniform(0.16, 0.3)
        n = int(dur * sr)
        tt = np.arange(n) / sr
        f0 = rng.uniform(110, 220) * (1 + 0.08 * np.sin(2 * np.pi * 3 * tt))
        ph = 2 * np.pi * np.cumsum(f0) / sr
        syl = sum(np.sin(k * ph) / k for k in range(1, 9)) * np.sin(np.pi * tt / dur) ** 2
        s = int(t * sr)
        out[s:s + n] += syl * 10 ** (rng.uniform(-12, 0) / 20)
        t += dur + rng.uniform(0.04, 0.12) + (0.4 if rng.random() < 0.15 else 0.0)
    return 0.9 * out / np.max(np.abs(out))


def _rms_db(x, win=2400, hop=480):
    k = (len(x) - win) // hop + 1
    idx = np.arange(win)[None, :] + hop * np.arange(k)[:, None]
    return 20 * np.log10(np.sqrt((x[idx] ** 2).mean(1)) + 1e-9)


def _decode(p):
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(p), "-vn", "-ac", "1", "-ar", "48000", "-f",
                          "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg needed")
def test_reveal_hits_peak_at_least_6db_under_the_voice_median(tmp_path):
    """The mix a "sound": 2 render makes (make_video.mix_audio with the measured voice gain), measured: each reveal
    hit's loudest 50 ms vs the median 50 ms level of the voiced narration (frames above -50 dBFS)."""
    sr, speech = 48000, _speechlike()
    vs = len(speech) / sr
    total = vs + 3.0
    voice = np.concatenate([speech, np.zeros(int(3.0 * sr))])
    wav = tmp_path / "voice.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
        w.writeframes((voice * 32767).astype(np.int16).tobytes())
    video = tmp_path / "joined.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s=64x64:d={total}:r=30", "-i",
                    str(wav), "-t", str(total), "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-ac", "2", str(video)], check=True)
    measured = mv.voice_lufs(video)
    assert measured is not None and measured > mv.VOICE_REF_LUFS + 2  # a loud (Piper-like) line, so the gain matters
    gain = mv.voice_gain(measured)
    hits = [(vs + 0.5, "ping"), (vs + 1.6, "sting")]  # in the pause after the narration, so they can be measured alone
    sfx = sound.sfx_track(tmp_path / "sfx.wav", total, [2.0, 4.0, 6.0], [0.0], [1.0, 3.0, 5.0], typed=hits)
    voice_only, full = tmp_path / "a.mp4", tmp_path / "b.mp4"
    mv.mix_audio(video, None, None, voice_only, AAC, voice_gain_db=gain)
    mv.mix_audio(video, None, sfx, full, AAC, voice_gain_db=gain)
    assert abs(mv.voice_lufs(voice_only) - mv.VOICE_REF_LUFS) < 1.0  # the narration now sits at the reference
    frames = _rms_db(_decode(voice_only), hop=2400)
    median = float(np.median(frames[frames > -50]))
    lev = _rms_db(_decode(full))
    for t, kind in hits:
        peak = float(lev[int(t * 100):int((t + 0.7) * 100)].max())
        assert peak > -60, kind  # the hit is really there
        assert median - peak >= 6.0, (kind, median, peak)
        assert REAL_VOICE_MEDIAN_FLOOR - peak >= 6.0, (kind, peak)  # and under the quietest real narration we measured


# ---------- look 2 (P9 photos + tint) ----------

def _names(picks):
    return [p.rsplit("/", 1)[-1][:-4] for p in picks]


def test_photo_picks_without_rotation_are_unchanged():
    for text, want in BEFORE_PICKS.items():
        for rot in ("absent", None, 0, 3):  # 0 / 3: a run's 'city' turn keeps the old choice
            cardphotos.reset()
            got = [cardphotos.pick(text, i) if rot == "absent" else cardphotos.pick(text, i, rotate=rot)
                   for i in range(6)]
            assert _names(got) == want, (text, rot)
    cardphotos.reset()
    assert _names([cardphotos.pick(t, i) for i, t in enumerate(FALLBACK + OTHER)]) == BEFORE_SEQUENCE


def test_rotation_only_moves_fallback_cards_into_neutral_scenery():
    vehicles = {n for n in cardphotos.POOL["cars"]} | {n for n in cardphotos.POOL["water"] if n.startswith("car-")}
    for text in FALLBACK:
        for i in range(1, 6):
            for rot, group in ((1, "world"), (2, "water"), (4, "world"), (5, "water")):
                cardphotos.reset()
                name = _names([cardphotos.pick(text, i, rotate=rot)])[0]
                assert name in cardphotos.SCENERY[group], (text, i, rot, name)
                assert name not in vehicles and name not in cardphotos.NOT_IN_VIDEO
                assert name not in cardphotos.EXPLICIT_ONLY and name in cardphotos.SAFE
        cardphotos.reset()  # the hook (index 0) never rotates: it keeps its bright HOOK pick
        assert _names([cardphotos.pick(text, 0, rotate=1)]) == BEFORE_PICKS[text][:1]
    for text in OTHER:  # exact names and topic matches are untouched by any rotation
        cardphotos.reset()
        assert _names([cardphotos.pick(text, i, rotate=1) for i in range(6)]) == BEFORE_PICKS[text]
    assert not any(n.startswith("car-") for n in cardphotos.SCENERY["water"])
    assert set(cardphotos.ROTATION) == set(cardphotos.SCENERY) and "cars" not in cardphotos.SCENERY


def test_new_recipe_rotation_skips_people_and_vehicle_scenery_and_old_episodes_are_unchanged():
    """Dec 23 night (upgrade inspectors, lesson L-look2-people-scenery): a woman on a mobility scooter with her face
    centred, dirt-bike riders and a news helicopter rotated in behind lines that didn't name them. Episodes written for
    the Dec 23 rules (recipe_version 2 -> reset(safe_scenery=True)) skip SCENERY_SKIP; every other episode keeps its
    exact old picks, so no approved render changes."""
    assert cardphotos.SCENERY_SKIP <= set(cardphotos.SCENERY["world"]) | set(cardphotos.SCENERY["water"])
    seen_old = set()
    for text in FALLBACK:
        for i in range(1, 6):
            for rot in (1, 2, 4, 5):
                cardphotos.reset(safe_scenery=True)
                assert _names([cardphotos.pick(text, i, rotate=rot)])[0] not in cardphotos.SCENERY_SKIP, (text, i, rot)
                cardphotos.reset()
                old = _names([cardphotos.pick(text, i, rotate=rot)])[0]
                cardphotos.reset(safe_scenery=False)
                assert _names([cardphotos.pick(text, i, rotate=rot)])[0] == old
                seen_old.add(old)
    cardphotos.reset()
    assert not cardphotos._SAFE_SCENERY[0]   # every new video starts with the old behaviour unless asked


def test_make_video_turns_safe_scenery_on_only_for_the_new_recipe():
    src = Path(mv.__file__).read_text()
    assert 'int(ep.get("recipe_version") or 0) >= 2' in src and "cardphotos.reset(safe_scenery=_recipe2)" in src


def test_photo_runs_follow_back_to_back_fallback_cards():
    k = lambda line: {"text": line, "chart": {"type": "kinetic", "lines": ["X"]}}
    segs = [k(FALLBACK[0]), k(FALLBACK[1]), k(FALLBACK[2]), {"text": "Here.", "chart": {"type": "map", "at": "Vice City"}},
            k(FALLBACK[3]), k(OTHER[0]), k(FALLBACK[0]), {"text": "x", "chart": {"type": "kinetic", "bg": "vice"}},
            k(FALLBACK[1]), {"text": "footage only"}]
    assert mv.photo_runs(segs, True, payoff=False) == {0: 0, 1: 1, 2: 2, 4: 0, 6: 0, 8: 0}
    assert mv.photo_runs(segs, True, payoff=True) == {1: 0, 2: 1, 4: 0, 6: 0, 8: 0}  # the payoff hook shows a still


def test_tint_alternates_only_on_photo_cards():
    assert mv.tinted({"type": "list", "bg": "photo:media/official/vice-city-01.jpg"}, 0)["_tint"] == "pink"
    assert mv.tinted({"type": "list", "bg": "photo:media/official/vice-city-01.jpg"}, 3)["_tint"] == "cyan"
    for chart in ({"type": "map"}, {"type": "kinetic", "bg": "vice"}, {"type": "kinetic", "bg": "still:x.png"}):
        assert mv.tinted(chart, 1) == chart


def test_photo_base_without_tint_is_the_old_picture_and_tints_differ():
    p = "media/official/vice-city-01.jpg"
    plain = charts._photo_base(p, 108, 192)
    assert plain.tobytes() == charts._photo_base(p, 108, 192, None).tobytes()
    pink, cyan = charts._photo_base(p, 108, 192, "pink"), charts._photo_base(p, 108, 192, "cyan")
    a, pk, cy = (np.asarray(x, dtype=float).reshape(-1, 3).mean(0) for x in (plain, pink, cyan))
    assert pk[1] < a[1] and pk[0] > pk[1] - a[1] + a[0] - 1  # pink: green pulled down more than red
    assert cy[0] < a[0] and cy[2] >= a[2] - 1  # cyan: red pulled down, blue kept
    assert pink.tobytes() != cyan.tobytes() and pink.size == plain.size


@pytest.mark.parametrize("photo", ["vice-city-08", "car-squalo-01", "leonida-keys-01", "grassrivers-05",
                                   "car-electric-fang-01"])
def test_tint_keeps_the_untinted_brightness(photo):
    """Dec 24 review of the pilot: the plain multiply darkened every card 4-20% and lowered the scene change at every
    cut. The tint must change the colour, not the brightness: mean luma within 2% of the untinted picture."""
    from PIL import ImageStat
    p = f"media/official/{photo}.jpg"
    luma = lambda im: ImageStat.Stat(im.convert("L")).mean[0]
    plain = luma(charts._photo_base(p, 270, 480))
    for tint in charts.TINTS:
        assert abs(luma(charts._photo_base(p, 270, 480, tint)) - plain) <= 0.02 * plain, (photo, tint)


def test_keep_luma_is_capped_and_leaves_black_alone():
    from PIL import Image
    black = Image.new("RGB", (30, 30), (0, 0, 0))
    assert charts._keep_luma(black, black).tobytes() == black.tobytes()
    dim, bright = Image.new("RGB", (30, 30), (40, 40, 40)), Image.new("RGB", (30, 30), (200, 200, 200))
    out = np.asarray(charts._keep_luma(dim, bright), dtype=float)
    assert out.mean() == pytest.approx(40 * charts.TINT_GAIN_MAX, abs=1)  # never brightened past the cap
    same = Image.new("RGB", (30, 30), (90, 120, 60))
    assert charts._keep_luma(same, same).tobytes() == same.tobytes()


# ---------- P10 callout on the map's own pin ----------

def test_pin_callout_uses_the_renderers_pin_position():
    card = {"type": "map", "at": "Vice City", "label": "here"}
    c = mv.pin_callout({"pin": True, "at": 0.5, "label": "THE SHOP"}, card, 1080, 1920, 4.0)
    (px, py), = charts.final_pins(card, 1080, 1920)
    assert c["x"] == round(px / 1080, 4) and c["y"] == round(py / 1920, 4) and "pin" not in c
    assert c["at"] == pytest.approx(2.2) and c["label"] == "THE SHOP"  # never before the camera stops on the pin
    assert mv.pin_callout({"pin": True, "at": 3.0}, card, 1080, 1920, 4.0)["at"] == 3.0
    steps = {"type": "map", "style": "steps", "steps": [{"at": "Vice City"}, {"at": "Port Gellhorn"}]}
    c2 = mv.pin_callout({"pin": 1}, steps, 1080, 1920, 4.0)
    assert (c2["x"], c2["y"]) == tuple(round(v, 4) for v in (charts.final_pins(steps, 1080, 1920)[0][0] / 1080,
                                                              charts.final_pins(steps, 1080, 1920)[0][1] / 1920))
    assert c2["at"] == pytest.approx(0.25)
    assert mv.pin_callout({"pin": 3}, steps, 1080, 1920, 4.0) is None  # no third pin: no guessed ring
    assert mv.pin_callout({"pin": True}, {"type": "kinetic", "lines": ["A"]}, 1080, 1920, 4.0) is None
    for typo in ("two", None, [1], {"k": 1}, False, 0, -1):  # Dec 24 review: a typo skips the ring, never the render
        assert mv.pin_callout({"pin": typo}, steps, 1080, 1920, 4.0) is None, typo
    assert mv.pin_callout({"pin": "2"}, steps, 1080, 1920, 4.0)["x"] == round(
        charts.final_pins(steps, 1080, 1920)[1][0] / 1080, 4)  # a number written as text still names pin 2


def test_segment_callout_keeps_hand_placed_callouts_and_routes_every_pin_key():
    hand = {"x": 0.4, "y": 0.5, "r": 0.06, "at": 1.0, "label": "HUD"}
    assert mv.segment_callout({"callout": hand}, {"type": "kinetic"}, 1080, 1920, 4.0) is hand  # the old path, as is
    assert mv.segment_callout({}, None, 1080, 1920, 4.0) is None
    card = {"type": "map", "at": "Vice City", "label": "here"}
    placed = mv.segment_callout({"callout": {"pin": True, "at": 0.5}}, card, 1080, 1920, 4.0)
    assert placed == mv.pin_callout({"pin": True, "at": 0.5}, card, 1080, 1920, 4.0) and "x" in placed
    for typo in (0, False, None, "two"):  # no x/y to fall back on: skipped, never a KeyError mid-render
        assert mv.segment_callout({"callout": {"pin": typo, "at": 0.5}}, card, 1080, 1920, 4.0) is None, typo


# ---------- the render manifest records the engine ----------

def test_manifest_records_code_hash_and_keys_only_when_given(tmp_path):
    video = tmp_path / "x-short.mp4"
    video.write_bytes(b"0" * 2048)
    ep = {"short": [{"text": "Hi.", "chart": {"type": "kinetic", "lines": ["HI"]}}], "sound": 2}
    m = renderdeps.write(video, ep, engine={"code": mv.code_hash(), "sound": 2, "look": None})
    assert m["engine"] == {"code": mv.code_hash(), "sound": 2, "look": None}
    assert json.loads(renderdeps.manifest_path(video).read_text())["engine"]["sound"] == 2
    assert renderdeps.status(video, ep) == "current"  # informational: never part of the freshness check
    assert "engine" not in renderdeps.write(video, ep)  # other writers (studio/promo.py) unchanged
    assert len(mv.code_hash()) == 64 and Path(mv.__file__).name in mv.RESUME_CODE
