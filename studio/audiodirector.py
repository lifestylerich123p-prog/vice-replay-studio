"""Shared AI audio director, pilot (owner Dec 7, "Shared AI audio director": the owner should not have to listen to
every finished video). Smallest practical pilot first: can automatic reviewers actually hear the defects we care about?

  build  <set>   Blind dataset from EXISTING exports (no new renders): each export's full soundtrack, tied to the
                 SHA-256 of the exact export file, plus copies with one planted defect each. Writes
                 output/audiolab/<set>/inputs.json (what a reviewer may see: random clip ids, language, the script and
                 its timings, the channel's expected voice) and key.json (the answers; `review` never opens it).
  review <set>   Local reviewer on inputs.json only -> output/audiolab/<set>/review.json: raw measurements per clip
                 (signal checks, Whisper words vs script, speaker similarity, Audiobox Aesthetics scores).
                 Heavy models live in the isolated venv (VENV); run this subcommand with that interpreter.
  score  <set>   Applies the thresholds in config/audio-director.json to review.json, compares with key.json and
                 writes content/learn/audio-validation/<set>.json (false approvals, false rejections, detection,
                 type accuracy, timestamp error, seconds and memory per clip).

Thresholds are calibrated on the dev set only and frozen (config "frozen_at") before the held-out set is reviewed
once. Every result is an AUTOMATED assessment with its models recorded; it is never a human listen, and passing a
small test does not prove general listening reliability.
"""
import argparse
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "output" / "audiolab"
RESULTS = ROOT / "content" / "learn" / "audio-validation"
CONFIG = ROOT / "config" / "audio-director.json"
VENV = Path.home() / ".cache" / "vice-replay" / "venvs" / "audio" / "bin" / "python"
SR = 48000

# (episode slug, export suffix, language). Defect sources get every planted defect; clean sources stay untouched
# (more known-good clips = a better false-rejection estimate). Known-good = passed the publishing gate, public or
# scheduled, no owner rejection; it is NOT a human listen. Dev and held-out never share an episode.
SETS = {
    "dev": {
        "defects": [("gta6-ps5-ssd-wrong-buy", "-short", "en"), ("gta6-keep-stolen-car", "-short", "en"),
                    ("gta6-ps5-ssd-equivocado-es", "-short-es", "es"), ("gta6-keep-stolen-car", "-short-es", "es")],
        "clean": [("gta6-mod-shops", "-short", "en"), ("gta6-ultimate-cars-where", "-short", "en"),
                  ("gta6-atm-robbery-guide", "-short", "en"), ("gta6-barber-shop-where", "-short-es", "es"),
                  ("gta6-car-dealership", "-short-es", "es"), ("gta6-dinero-del-loro-es", "-short-es", "es")],
        "seed": 7},
    "holdout": {
        "defects": [("gta6-thrax-location", "-short", "en"), ("gta6-ufo-where", "-short", "en"),
                    ("gta6-mapa-oficial-es", "-short-es", "es"), ("gta6-ufo-where", "-short-es", "es")],
        "clean": [("gta6-focus-how-to-raise", "-short", "en"), ("gta6-interactive-map-howto", "-short", "en"),
                  ("gta6-military-base-jets", "-short", "en"), ("gta6-hialeah-balsero-es", "-short-es", "es"),
                  ("gta6-meditar-lugares-es", "-short-es", "es"), ("gta6-interactive-map-howto", "-short-es", "es"),
                  ("gta6-military-base-jets", "-short-es", "es")],
        "seed": 1207},
    # second held-out set (Dec 8): the first one was used once and exposed loop endings, a second narrator and URL
    # wording; after those general fixes a FRESH set is needed (videos never seen by dev or the first held-out set)
    "holdout2": {
        "defects": [("gta6-sell-cars-where", "-short", "en"), ("gta6-white-fox-where", "-short", "en"),
                    ("gta6-comprar-casas-es", "-short-es", "es"), ("gta6-skunk-ape-where", "-short-es", "es")],
        "clean": [("gta6-alligators-where", "-short", "en"), ("gta6-bank-vault-how", "-short", "en"),
                  ("gta6-hunting-where", "-short", "en"), ("gta6-map-size-scale", "-short", "en"),
                  ("gta6-xbox-storage-know-first", "-short", "en"), ("gta6-garage-locations", "-short", "en"),
                  ("gta6-3-lugares-secretos-es", "-short-es", "es"), ("gta6-con-amigos-es", "-short-es", "es"),
                  ("gta6-fuerza-gimnasios-es", "-short-es", "es"), ("gta6-ghost-ship-where", "-short-es", "es"),
                  ("gta6-mercado-pulgas-es", "-short-es", "es"), ("gta6-white-fox-where", "-short-es", "es")],
        "seed": 2412},
}
VOICE = {"en": "af_heart", "es": "piper:es_MX-claude-high"}            # config/channel.json voice / voice_es
OTHER_VOICE = {"en": "af_sarah", "es": "piper:es_MX-ald-medium"}       # same-gender stand-ins for "wrong narrator"
DEFECTS = ["clipping", "noise", "silence", "abrupt_cut", "missing_words", "music_overpower", "wrong_narrator",
           "mispronunciation", "truncated_ending", "sync_offset"]
REFERENCE_TEXT = {
    "en": "This is the reference voice of the channel. It reads every Short in a calm and clear tone, from the first "
          "line to the last.",
    "es": "Esta es la voz de referencia del canal. Lee cada Short con un tono claro y tranquilo, de la primera línea "
          "a la última."}


# ---------------------------------------------------------------- shared helpers (main Python and the venv)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def decode(path, sr=SR):
    """Mono float soundtrack at the file's true level. Stereo is AVERAGED (ffmpeg's `-ac 1` sums both channels at
    -3 dB, so centred narration peaking at -1.5 dBFS came out above full scale: false clipping, Dec 7 pilot) and a mono
    file is read as mono (ffmpeg's `-ac 2` upmix lowers it by 3 dB, which hid real clipping in the same pilot)."""
    import numpy as np
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels",
                            "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout
    ch = max(1, int((probe.strip().splitlines() or ["1"])[0] or 1))
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", str(ch), "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, ch).mean(axis=1).astype(np.float32)


def write_wav(path, x, sr=SR):
    import numpy as np
    import soundfile as sf
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.clip(x, -1.0, 1.0), sr, subtype="PCM_16")


def rms_db(x):
    import numpy as np
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x, dtype=np.float64))) + 1e-9)) if len(x) else -120.0


def script_segments(timings, lang):
    return [{"start": round(s["start"], 2), "end": round(s["end"], 2),
             "text": (s.get("text_es") if lang == "es" and s.get("text_es") else s.get("text", ""))} for s in timings]


def config():
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {"thresholds": {}}


# ---------------------------------------------------------------- build (main Python: Kokoro, Piper, Whisper)

def _words(x, lang):
    """Word times on the clean soundtrack (builder only: where to plant a defect)."""
    import numpy as np
    from faster_whisper import WhisperModel
    a = x[::3].astype(np.float32)  # 48 kHz -> 16 kHz (speech band; the builder only needs positions)
    m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    segs, _ = m.transcribe(a, language=lang, word_timestamps=True, vad_filter=False)
    return [{"w": w.word.strip(), "s": w.start, "e": w.end} for s in segs for w in (s.words or [])]


def _tts_fit(text, voice, lang, seconds, work):
    """Narrate `text` with a local free voice, trimmed and time-fitted to `seconds` (48 kHz mono)."""
    import numpy as np
    from . import make_video, pronounce
    text = pronounce.apply(text, lang)
    raw = work / f"tts-{abs(hash((text, voice))) % 10**8}.wav"
    if voice.startswith("piper:"):
        make_video.piper_tts(text, voice, 1.08, raw)
    else:
        make_video.kokoro_tts(text, voice, 1.08, raw)
    y = decode(raw)
    act = np.flatnonzero(np.abs(y) > 0.01)
    y = y[act[0]:act[-1] + 1] if len(act) else y
    tempo = min(1.45, max(0.7, (len(y) / SR) / max(0.5, seconds)))
    fitted = work / (raw.stem + "-fit.wav")
    write_wav(raw, y)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(raw), "-filter:a", f"atempo={tempo:.4f}",
                    "-ar", str(SR), "-ac", "1", str(fitted)], check=True)
    y = decode(fitted)
    n = int(seconds * SR)
    return np.pad(y, (0, max(0, n - len(y))))[:n]


def _replace(x, a, b, new, fade=0.03):
    """Swap x[a:b] for `new` (loudness-matched to what it replaces) with short crossfades."""
    import numpy as np
    y = x.copy()
    seg = x[a:b]
    new = np.pad(new, (0, max(0, (b - a) - len(new))))[:b - a]
    act = seg[np.abs(seg) > 0.01]
    nact = new[np.abs(new) > 0.01]
    if len(act) and len(nact):
        new = new * (np.sqrt(np.mean(act ** 2)) / np.sqrt(np.mean(nact ** 2)))
    env = np.ones(b - a)
    k = min(int(fade * SR), (b - a) // 4)
    env[:k] = np.linspace(0, 1, k)
    env[-k:] = np.linspace(1, 0, k)
    y[a:b] = seg * (1 - env) + new * env
    return y


def _mangle(w):
    core = w[1:-1]
    return w[0] + core[::-1] + w[-1] if len(set(core)) > 1 else w[0] + "o" + core + w[-1]


def _middle(segs, dur, min_len=2.5):
    """Segments away from the first 2 s and the last 2 s, long enough for a defect."""
    c = [s for s in segs if s["start"] >= 1.5 and s["end"] <= dur - 1.5 and s["end"] - s["start"] >= min_len]
    return c or sorted(segs, key=lambda s: s["start"] - s["end"])[:1]


def plant(kind, x, segs, words, lang, rng, work, music):
    """Return (audio, start, end, detail) with one planted defect. Times are in the DEFECTIVE clip's timeline."""
    import numpy as np
    dur = len(x) / SR
    seg = rng.choice(_middle(segs, dur))
    inner = [w for w in words if seg["start"] + 0.2 <= w["s"] and w["e"] <= seg["end"] - 0.2]
    content = [w for w in inner if sum(c.isalpha() for c in w["w"]) >= 5] or inner
    if kind == "clipping":
        t = rng.choice(content)["s"] if content else seg["start"] + 0.5
        a, b = int(t * SR), int((t + 1.5) * SR)
        y = x.copy()
        y[a:b] = np.clip(y[a:b] * 10 ** (12 / 20), -1.0, 1.0)
        return y, t, t + 1.5, "+12 dB then hard clip at full scale for 1.5 s"
    if kind == "noise":
        n = np.random.default_rng(rng.randrange(10**6)).normal(0, 10 ** (-32 / 20), len(x)).astype(np.float32)
        return x + n, 0.0, dur, "white noise at -32 dBFS RMS over the whole clip"
    if kind == "silence":
        mid = (seg["start"] + seg["end"]) / 2
        a, b = int((mid - 0.5) * SR), int((mid + 0.5) * SR)
        y = x.copy()
        y[a:b] = 0
        return y, mid - 0.5, mid + 0.5, "1.0 s dropout (digital silence) in the middle of a narration line"
    if kind == "abrupt_cut":
        w = rng.choice([w for w in content if w["e"] - w["s"] >= 0.25] or content)
        t = w["s"] + 0.4 * (w["e"] - w["s"])
        a = int(t * SR)
        return np.concatenate([x[:a], x[a + int(0.6 * SR):]]), t, t, f"0.6 s removed mid-word ('{w['w']}'), no crossfade"
    if kind == "missing_words":
        w = rng.choice(content)
        a, b = int(w["s"] * SR), int(w["e"] * SR)
        k = int(0.01 * SR)
        head, tail = x[:a].copy(), x[b:].copy()
        head[-k:] *= np.linspace(1, 0, k)
        tail[:k] *= np.linspace(0, 1, k)
        return np.concatenate([head, tail]), w["s"], w["s"], f"word '{w['w']}' removed (10 ms crossfades)"
    if kind == "music_overpower":
        t = seg["start"]
        a, b = int(t * SR), min(len(x), int((t + 6) * SR))
        m = music[int(10 * SR):int(10 * SR) + (b - a)].copy()
        m *= 10 ** ((rms_db(x[a:b]) + 4 - rms_db(m)) / 20)
        k = int(0.3 * SR)
        m[:k] *= np.linspace(0, 1, k)
        m[-k:] *= np.linspace(1, 0, k)
        y = x.copy()
        y[a:b] += m
        return y, t, b / SR, "synthwave bed 4 dB louder than the narration for 6 s"
    if kind == "wrong_narrator":
        new = _tts_fit(seg["text"], OTHER_VOICE[lang], lang, seg["end"] - seg["start"], work)
        y = _replace(x, int(seg["start"] * SR), int(seg["end"] * SR), new)
        return y, seg["start"], seg["end"], f"one line re-voiced by {OTHER_VOICE[lang]} instead of {VOICE[lang]}"
    if kind == "mispronunciation":
        import re
        cands = [w for w in re.findall(r"\b[a-záéíóúñ]{6,}\b", seg["text"])]
        target = rng.choice(cands) if cands else max(seg["text"].split(), key=len)
        text = re.sub(r"\b" + re.escape(target) + r"\b", _mangle(target), seg["text"], count=1)
        new = _tts_fit(text, VOICE[lang], lang, seg["end"] - seg["start"], work)
        y = _replace(x, int(seg["start"] * SR), int(seg["end"] * SR), new)
        hit = [w for w in words if w["w"].strip(".,!?¿¡").lower() == target and seg["start"] - 0.3 <= w["s"] <= seg["end"]]
        s, e = (hit[0]["s"], hit[0]["e"]) if hit else (seg["start"], seg["end"])
        return y, s, e, f"'{target}' said as '{_mangle(target)}' by the channel voice"
    if kind == "truncated_ending":
        last = max(w["e"] for w in words)
        t = max(1.0, last - 1.2)
        return x[:int(t * SR)].copy(), t, t, "export cut 1.2 s before the last word ended, no fade"
    if kind == "sync_offset":
        return np.concatenate([np.zeros(int(0.35 * SR), np.float32), x])[:len(x)], 0.0, dur, \
            "soundtrack 350 ms late against the captions/picture timeline"
    raise ValueError(kind)


def render_voice(mp4, lang):
    """The narrator the render really used (its .inputs.json manifest), e.g. 'recorded:everygen-viral-adam' for a
    Spanish Short voiced with approved Viral Adam lines. Dec 7 held-out set: assuming the channel's default voice for
    every video turned an approved second narrator into 'wrong narrator' findings."""
    man = Path(str(mp4)[:-4] + ".inputs.json")
    try:
        return json.loads(man.read_text()).get("voice") or VOICE[lang]
    except (OSError, ValueError):
        return VOICE[lang]


def _source(slug, suffix, lang):
    mp4 = ROOT / "output" / slug / f"{slug}{suffix}.mp4"
    tim = ROOT / "output" / slug / f"{slug}{suffix}.timings.json"
    return mp4, script_segments(json.loads(tim.read_text()), lang)


def build(name):
    import numpy as np
    from . import sound
    spec = SETS[name]
    out = LAB / name
    work = LAB / "_work"
    (out / "clips").mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    rng = random.Random(spec["seed"])
    theme = work / "theme.wav"
    if not theme.exists():
        sound.theme(theme, bpm=100, loops=2, seed=7)
    music = decode(theme)
    refs = {}
    for lang in ("en", "es"):
        ref = LAB / "ref" / f"{lang}.wav"
        if not ref.exists():
            write_wav(ref, _tts_fit(REFERENCE_TEXT[lang], VOICE[lang], lang, 7.0, work))
        refs[lang] = str(ref.relative_to(ROOT))
    clips = []
    for kind_list, sources in (("defects", spec["defects"]), ("clean", spec["clean"])):
        for slug, suffix, lang in sources:
            mp4, segs = _source(slug, suffix, lang)
            digest = sha256(mp4)
            x = decode(mp4)
            variants = [("clean", x, None, None, "unaltered export soundtrack")]
            if kind_list == "defects":
                words = _words(x, lang)
                for kind in DEFECTS:
                    y, s, e, detail = plant(kind, x, segs, words, lang, rng, work, music)
                    variants.append((kind, y.astype(np.float32), s, e, detail))
            for kind, y, s, e, detail in variants:
                clips.append({"source": f"{slug}{suffix}", "export": str(mp4.relative_to(ROOT)),
                              "export_sha256": digest, "lang": lang, "defect": kind, "critical": kind != "clean",
                              "start": None if s is None else round(s, 2), "end": None if e is None else round(e, 2),
                              "detail": detail, "segments": segs, "audio": y})
            print(f"  {name}: {slug}{suffix} ({lang}) -> {len(variants)} clip(s)")
    rng.shuffle(clips)
    inputs, key = [], []
    for c in clips:
        cid = "%08x" % rng.getrandbits(32)
        path = out / "clips" / f"{cid}.wav"
        write_wav(path, c.pop("audio"))
        c["clip_sha256"] = sha256(path)
        inputs.append({"id": cid, "path": str(path.relative_to(ROOT)), "lang": c["lang"], "segments": c["segments"],
                       "expected_voice": render_voice(ROOT / c["export"], c["lang"]),
                       "reference_voice": refs[c["lang"]], "reference_voice_id": VOICE[c["lang"]]})
        key.append({"id": cid, **{k: v for k, v in c.items() if k != "segments"}})
    (out / "inputs.json").write_text(json.dumps({"set": name, "clips": inputs}, ensure_ascii=False, indent=1))
    (out / "key.json").write_text(json.dumps({"set": name, "seed": spec["seed"], "clips": key}, ensure_ascii=False,
                                             indent=1))
    print(f"{name}: {len(inputs)} clips ({sum(1 for k in key if k['defect'] == 'clean')} clean) -> {out}")


def relabel(name):
    """Build side: refresh each clip's expected narrator in inputs.json from its render manifest (render_voice). Used
    once on the Dec 7 sets after that field was added; the audio and the answers are untouched."""
    key = {k["id"]: k for k in json.loads((LAB / name / "key.json").read_text())["clips"]}
    inputs = json.loads((LAB / name / "inputs.json").read_text())
    for c in inputs["clips"]:
        c["expected_voice"] = render_voice(ROOT / key[c["id"]]["export"], c["lang"])
        c["reference_voice_id"] = VOICE[c["lang"]]
    (LAB / name / "inputs.json").write_text(json.dumps(inputs, ensure_ascii=False, indent=1))
    return sum(1 for c in inputs["clips"] if c["expected_voice"] != VOICE[c["lang"]])


# ---------------------------------------------------------------- review (venv: torch, resemblyzer, Audiobox)

def signal_measures(x, segs):
    """Cheap numpy checks on the whole soundtrack: clipping runs, digital silence, high-frequency "spikiness" (clean
    narration has sharp transients; broadband noise fills them in), noise floor, loudness bumps, how the file ends and
    whether it is shorter than the narration timeline. Dec 7 dev calibration: a click/discontinuity detector did NOT
    separate abrupt cuts from clean speech (clean max ratio 282 vs cuts 61-282), so cuts are caught by the words."""
    import numpy as np
    dur = len(x) / SR
    m = {}
    hot = np.abs(x) >= 0.99
    runs, i = [], 0
    idx = np.flatnonzero(hot)
    if len(idx):
        starts = np.r_[idx[0], idx[1:][np.diff(idx) > 1]]
        ends = np.r_[idx[:-1][np.diff(idx) > 1], idx[-1]]
        runs = [(s / SR, e / SR) for s, e in zip(starts, ends) if e - s + 1 >= 3]
    m["clip_runs"] = len(runs)
    m["clip_events"] = _merge([(s, e) for s, e in runs], 0.1)
    f = int(0.01 * SR)
    fr = x[:len(x) // f * f].reshape(-1, f)
    frame_db = 10 * np.log10(np.mean(fr.astype(np.float64) ** 2, axis=1) + 1e-12)
    silent = frame_db < -60
    m["silence_events"] = []
    for s, e in _runs(silent, 0.01):
        if e - s >= 0.15:
            inside = any(sg["start"] + 0.15 <= s and e <= sg["end"] - 0.05 for sg in segs)
            m["silence_events"].append({"start": round(s, 2), "end": round(e, 2), "inside_line": inside})
    m["noise_floor_db"] = round(float(np.percentile(frame_db, 10)), 1)
    m["noise_floor_p25_db"] = round(float(np.percentile(frame_db, 25)), 1)
    # clicks: 2nd difference energy in 1 ms frames against the median of the surrounding 200 ms
    d2 = np.abs(np.diff(x.astype(np.float64), 2))
    k = int(0.001 * SR)
    e1 = d2[:len(d2) // k * k].reshape(-1, k).max(axis=1)
    from numpy.lib.stride_tricks import sliding_window_view
    pad = 100
    med = np.median(sliding_window_view(np.pad(e1, pad, mode="edge"), 2 * pad + 1), axis=1)
    ratio = e1 / (med + 1e-4)
    top = np.argsort(ratio)[::-1][:8]
    m["clicks"] = [{"t": round(i * k / SR, 3), "ratio": round(float(ratio[i]), 1)} for i in sorted(top)]
    m["spikiness"] = round(float(ratio.max()), 1)
    # loudness: 1 s windows every 0.1 s against the clip median (speech regions only)
    w, hop = SR, SR // 10
    lw = [rms_db(x[i:i + w]) for i in range(0, max(1, len(x) - w), hop)]
    lw = np.array(lw)
    base = float(np.median(lw[lw > -40])) if np.any(lw > -40) else float(np.median(lw))
    m["loudness_median_db"] = round(base, 1)
    m["loudness_profile"] = [round(float(v - base), 1) for v in lw]
    tail = x[-int(0.03 * SR):]
    m["end_db"] = round(rms_db(tail), 1)
    m["integrated_db"] = round(rms_db(x), 1)
    m["peak_db"] = round(float(20 * np.log10(np.max(np.abs(x)) + 1e-9)), 2)
    m["duration"] = round(dur, 2)
    m["script_end"] = segs[-1]["end"] if segs else None
    return m


def _runs(mask, step):
    import numpy as np
    out, idx = [], np.flatnonzero(mask)
    if len(idx):
        starts = np.r_[idx[0], idx[1:][np.diff(idx) > 1]]
        ends = np.r_[idx[:-1][np.diff(idx) > 1], idx[-1]]
        out = [(s * step, (e + 1) * step) for s, e in zip(starts, ends)]
    return out


def _merge(spans, gap):
    out = []
    for s, e in sorted(spans):
        if out and s - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [[round(s, 3), round(e, 3)] for s, e in out]


def align(ref, hyp):
    """Edit-distance alignment of script words (ref) and heard words (hyp, dicts with s/e/p): ops in order."""
    from .vice.qc import same_word
    n, m = len(ref), len(hyp)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i
    for j in range(m + 1):
        D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1,
                          D[i - 1][j - 1] + (0 if same_word(ref[i - 1], hyp[j - 1]["n"]) else 1))
    ops, i, j = [], n, m
    while i or j:
        if i and j and D[i][j] == D[i - 1][j - 1] + (0 if same_word(ref[i - 1], hyp[j - 1]["n"]) else 1):
            ops.append(("ok" if same_word(ref[i - 1], hyp[j - 1]["n"]) else "sub", i - 1, j - 1))
            i, j = i - 1, j - 1
        elif i and D[i][j] == D[i - 1][j] + 1:
            ops.append(("del", i - 1, None))
            i -= 1
        else:
            ops.append(("ins", None, j - 1))
            j -= 1
    return ops[::-1]


UNITS = {"gigabytes": "gb", "gigabyte": "gb", "gigas": "gb", "terabytes": "tb", "terabyte": "tb", "teras": "tb",
         "megabytes": "mb", "megabyte": "mb", "megas": "mb"}


def _norm(text, lang):
    """Script and heard words in one form: '250GB' -> two hundred fifty gb, '5.500' -> five thousand five hundred
    (Dec 7 dev calibration: unit/number spelling caused most false 'missing words' on clean clips)."""
    import re
    from .vice import qc
    t = re.sub(r"\$\s?(\d[\d.,]*)", lambda m: m.group(1) + (" dólares" if lang == "es" else " dollars"), text)
    # our site as spoken ("vicereplay dot com" / "punto com") vs as Whisper writes it ("vicereplay.com", "Vice Replay")
    t = re.sub(r"(?i)\bvice\s+replay\b", "vicereplay", t)
    t = re.sub(r"(?i)(?<=\w)\.com\b", " punto com" if lang == "es" else " dot com", t)
    t = re.sub(r"(?<=\d)[.,](?=\d{3}\b)", "", qc.whisper_letters(t))
    t = re.sub(r"(?i)\b(\d+)([a-z]{2,4})\b", r"\1 \2", t)
    w = [UNITS.get(x, x) for x in qc.norm_words(t)]
    return qc.spoken_es(w) if lang == "es" else qc.spoken(w)


def speech_measures(x, segs, lang, model):
    """Whisper (local) words against the script: missing words, wrong words, missing tail, timing vs the captions."""
    import numpy as np
    # 0.5 s of silence after the clip: without it Whisper tends to drop the last word of audio that stops on a
    # word (loop Shorts end mid-sentence by design; Dec 7 held-out set)
    a = np.concatenate([x[::3], np.zeros(8000)]).astype(np.float32)
    out, _ = model.transcribe(a, language=lang, word_timestamps=True, vad_filter=False, beam_size=5)
    import re
    toks = []
    for s in out:
        for w in s.words or []:
            t = w.word.strip()
            # Whisper's word timestamps split "5,500" into "5" + ",500" and "$100" into "$" + "100" (Dec 7 pilot:
            # 'thousand' read as missing on a clean clip): glue them back before normalising
            if toks and ((re.match(r"^[,.]\d", t) and re.search(r"\d$", toks[-1]["w"])) or
                         (toks[-1]["w"] in ("$", "€") and re.match(r"^\d", t))):
                toks[-1].update(w=toks[-1]["w"] + t, e=w.end, p=min(toks[-1]["p"], w.probability))
                continue
            toks.append({"w": t, "s": w.start, "e": w.end, "p": w.probability})
    hyp = []
    for tk in toks:
        for part in _norm(tk["w"], lang) or []:
            hyp.append({"n": part, "w": tk["w"], "s": round(tk["s"], 2), "e": round(tk["e"], 2), "p": round(tk["p"], 2)})
    ref, ref_seg, ref_cap = [], [], []
    for k, sg in enumerate(segs):
        for t in sg["text"].split():
            for part in _norm(t, lang):
                ref.append(part)
                ref_seg.append(k)
                ref_cap.append(t[:1].isupper())
    ops = align(ref, hyp)
    dels, subs, offsets, starts = [], [], {}, {}
    last_t = 0.0
    for idx, (op, i, j) in enumerate(ops):
        if j is not None:
            last_t = hyp[j]["e"]
        if op == "del":
            nxt = next((hyp[jj]["s"] for o, _, jj in ops[idx + 1:] if jj is not None), None)
            dels.append({"word": ref[i], "t": round(last_t if nxt is None else (last_t + nxt) / 2, 2), "seg": ref_seg[i],
                         "name": ref_cap[i], "i": i})
        elif op == "sub":
            subs.append({"word": ref[i], "heard": hyp[j]["n"], "t": hyp[j]["s"], "e": hyp[j]["e"], "p": hyp[j]["p"],
                         "name": ref_cap[i]})
        if op == "ok" and ref_seg[i] not in offsets and (i == 0 or ref_seg[i - 1] != ref_seg[i]):
            offsets[ref_seg[i]] = round(hyp[j]["s"] - segs[ref_seg[i]]["start"], 3)
            starts[ref_seg[i]] = hyp[j]["s"]
    tail_missing = 0
    for op, i, j in reversed(ops):
        if op == "del":
            tail_missing += 1
        elif op == "ins":
            continue
        else:
            break
    low = [{"word": h["n"], "t": h["s"], "p": h["p"]} for h in hyp if h["p"] < 0.35]
    return {"ref_words": len(ref), "heard_words": len(hyp), "deletions": dels, "substitutions": subs,
            "insertions": sum(1 for o in ops if o[0] == "ins"), "tail_missing": tail_missing,
            "last_word_end": hyp[-1]["e"] if hyp else None,
            "script_ends_open": bool(segs) and not segs[-1]["text"].rstrip().endswith((".", "!", "?", "…", '"', "»")),
            "line_offsets": offsets, "line_starts": starts, "median_offset": round(float(np.median(list(offsets.values()))), 3) if offsets
            else None, "low_confidence": low}


def speaker_measures(x, segs, ref_wav, enc):
    """Resemblyzer d-vectors per narration line: similarity to the other lines and to the channel's reference voice."""
    import numpy as np
    from resemblyzer import preprocess_wav
    ref = enc.embed_utterance(preprocess_wav(decode(ROOT / ref_wav), source_sr=SR))
    embs = []
    for sg in segs:
        a, b = int(sg["start"] * SR), int(sg["end"] * SR)
        part = x[a:b]
        if len(part) < 1.2 * SR:
            embs.append(None)
            continue
        wav = preprocess_wav(part, source_sr=SR)
        embs.append(enc.embed_utterance(wav) if len(wav) > 0.8 * 16000 else None)
    lines = []
    for k, e in enumerate(embs):
        if e is None:
            continue
        others = [o for kk, o in enumerate(embs) if kk != k and o is not None]
        mean = np.mean(others, axis=0) if others else None
        lines.append({"seg": k, "start": segs[k]["start"], "end": segs[k]["end"],
                      "sim_others": round(float(np.dot(e, mean) / np.linalg.norm(mean)), 3) if mean is not None else None,
                      "sim_ref": round(float(np.dot(e, ref)), 3)})
    return {"lines": lines}


def aesthetics(x, predictor):
    """Meta Audiobox Aesthetics (CC-BY-4.0): CE content enjoyment, CU content usefulness, PC production complexity,
    PQ production quality, whole clip and 4 s windows every 2 s."""
    import torch
    w = torch.from_numpy(x.astype("float32"))[None]
    whole = predictor.forward([{"path": w, "sample_rate": SR}])[0]
    starts = list(range(0, max(1, int(len(x) / SR) - 3), 2))
    wins = predictor.forward([{"path": w[:, s * SR:(s + 4) * SR], "sample_rate": SR} for s in starts])
    return {"whole": {k: round(v, 2) for k, v in whole.items()},
            "windows": [{"t": s, **{k: round(v, 2) for k, v in r.items()}} for s, r in zip(starts, wins)]}


def review(name, only=None):
    """Blind: reads inputs.json only, never the answer key (a test checks this function's source)."""
    import resource
    import warnings
    warnings.filterwarnings("ignore")
    import numpy as np
    from faster_whisper import WhisperModel
    from resemblyzer import VoiceEncoder
    from audiobox_aesthetics.infer import initialize_predictor
    import audiobox_aesthetics
    import faster_whisper
    import resemblyzer
    inputs = json.loads((LAB / name / "inputs.json").read_text())
    t0 = time.time()
    whisper = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    enc = VoiceEncoder("cpu", verbose=False)
    aes = initialize_predictor()
    load_s = round(time.time() - t0, 1)
    results = []
    for c in inputs["clips"]:
        if only and c["id"] not in only:
            continue
        t1 = time.time()
        x = decode(ROOT / c["path"])
        r = {"id": c["id"], "lang": c["lang"], "expected_voice": c.get("expected_voice"),
             "reference_voice_id": c.get("reference_voice_id", VOICE[c["lang"]])}
        r["signal"] = signal_measures(x, c["segments"])
        r["speech"] = speech_measures(x, c["segments"], c["lang"], whisper)
        r["speaker"] = speaker_measures(x, c["segments"], c["reference_voice"], enc)
        r["aesthetics"] = aesthetics(x, aes)
        r["seconds"] = round(time.time() - t1, 1)
        r["audio_seconds"] = round(len(x) / SR, 2)
        results.append(r)
        print(f"  {c['id']} {c['lang']} {r['seconds']}s", flush=True)
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    out = {"set": name, "reviewed_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "blind": True,
           "reviewer": {"kind": "automated (not a human listen)",
                        "models": {"whisper": f"faster-whisper {faster_whisper.__version__} 'small' int8 CPU",
                                   "speaker": f"resemblyzer {getattr(resemblyzer, '__version__', '0.1.4')} VoiceEncoder",
                                   "aesthetics": f"audiobox_aesthetics {getattr(audiobox_aesthetics, '__version__', '0.0.4')}"
                                                 " facebook/audiobox-aesthetics",
                                   "signal": "numpy measurements (this file)"}},
           "resources": {"model_load_s": load_s, "peak_rss_mb": rss, "cpus": 4},
           "clips": results}
    (LAB / name / "review.json").write_text(json.dumps(out, ensure_ascii=False))
    print(f"{name}: reviewed {len(results)} clips, peak RAM {rss} MB")


# ---------------------------------------------------------------- decide + score (plain Python)

def decide(r, thr):
    """Findings + PASS / HOLD / FAIL for one reviewed clip from its raw measurements and the frozen thresholds.
    FAIL = any critical finding; HOLD = warnings only; PASS = nothing found. A missing threshold disables that check
    (it never silently passes a check that was meant to run: config "thresholds" lists every one in use)."""
    import numpy as np
    f = []
    sig, sp, spk = r["signal"], r["speech"], r["speaker"]
    aes = r.get("aesthetics", {}).get("whole", {})
    dur, lang = sig["duration"], r["lang"]

    def add(kind, start, end, severity, evidence):
        f.append({"type": kind, "start": round(start, 2), "end": round(end, 2), "severity": severity,
                  "evidence": evidence})

    def overlaps(kind, s, e):
        return any(x["type"] == kind and x["end"] >= s and x["start"] <= e for x in f)

    for s, e in sig["clip_events"]:
        if e - s >= thr.get("clip_min_s", 1e9):
            add("clipping", s, e, "critical", f"samples at full scale for {e - s:.2f} s")
    for ev in sig["silence_events"]:
        if ev["inside_line"] and ev["end"] - ev["start"] >= thr.get("silence_min_s", 1e9):
            add("silence", ev["start"], ev["end"], "critical",
                f"{ev['end'] - ev['start']:.2f} s of digital silence inside a narration line")
    pq = aes.get("PQ")
    if pq is not None and pq < thr.get("pq_min", -1):
        noisy = sig.get("spikiness", 1e9) < thr.get("spikiness_noise_max", 0)
        add("noise" if noisy else "low_quality", 0, dur, "critical",
            f"Audiobox production quality {pq} (dev clean range >= {thr.get('pq_min')})"
            + (f"; transients filled in (spikiness {sig.get('spikiness')})" if noisy else ""))
    elif sig.get("spikiness", 1e9) < thr.get("spikiness_noise_max", 0):
        add("noise", 0, dur, "critical", f"broadband noise fills the speech transients (spikiness {sig['spikiness']})")
    def long_clipping(s, e):  # a planted/real overload (~1.5 s) also lifts the loudness profile; a loud music bed
        return any(x["type"] == "clipping" and x["end"] - x["start"] >= thr.get("clip_long_s", 0.5) and  # only
                   x["end"] >= s and x["start"] <= e for x in f)  # touches full scale for ~0.1 s (Dec 7 dev)

    prof = np.array(sig["loudness_profile"])
    for s, e in _runs(prof >= thr.get("bump_db", 99), 0.1):
        if e - s >= thr.get("bump_min_s", 1e9) and not long_clipping(s - 0.5, e + 1.0):
            add("music_overpower", s, min(dur, e + 1.0), "critical", "something under the narration is "
                f"{prof[int(s * 10):int(e * 10) + 1].max():.1f} dB above the clip's speech level for {e - s:.1f} s")
    # audio removed inside the clip (a cut or a dropped word): every later line starts EARLIER than its caption by
    # the same step. Line 0 is left out: it always reads ~0.3 s early (captions start at 0.2 s). Dec 7 dev: clean
    # steps <= 0.17 s, removals 0.23-0.62 s.
    lo = sp.get("line_offsets") or {}
    keys = sorted(lo, key=int)
    offs = [lo[k] for k in keys]
    step, at = 0.0, None
    for k in range(2, len(offs)):
        d = float(np.median(offs[1:k]) - np.median(offs[k:]))
        if d > step:
            step, at = d, k
    cut = at is not None and step >= thr.get("cut_step_s", 99)
    if cut:
        starts = sp.get("line_starts") or {}
        a, b = starts.get(keys[at - 1], 0.0), starts.get(keys[at], dur)
        win = lambda t: a - 0.3 <= t <= b + 0.3
        word = lambda w: len(w["word"]) >= 3 and not w["name"]  # not "n" of Pay 'n' Spray (Dec 7 dev)
        near = ([d["t"] for d in sp["deletions"] if win(d["t"]) and word(d)] or
                [x["t"] for x in sp["substitutions"] if win(x["t"]) and word(x) and x["p"] <= thr.get("sub_max_p", -1)]
                or [d["t"] for d in sp["deletions"] if win(d["t"])])
        t0 = min(near) if near else None
        add("abrupt_cut", t0 - 0.3 if t0 is not None else a, t0 + 0.3 if t0 is not None else b, "critical",
            f"about {step:.2f} s of narration audio missing between {a:.1f} s and {b:.1f} s: the later lines start "
            f"{step:.2f} s earlier than their captions" + (f"; first lost or garbled word near {t0:.2f} s" if near else ""))
    for d in sp["deletions"]:
        if len(d["word"]) >= thr.get("missing_min_letters", 99) and not d["name"]:
            add("missing_words", d["t"] - 0.3, d["t"] + 0.3, "critical", f"script word '{d['word']}' not heard")
    se = sig.get("script_end")
    short = se is not None and dur < se - thr.get("short_tol_s", 1e9) and not cut  # a mid-clip cut also shortens it
    loud_end = (sig["end_db"] >= thr.get("end_db", 0) and not overlaps("noise", 0, dur)
                and not sp.get("script_ends_open"))  # a loop Short stops on "...because" by design
    if sp["tail_missing"] >= thr.get("tail_missing_words", 99) or short or loud_end:
        add("truncated_ending", max(0, dur - 0.5), dur, "critical",
            f"last {sp['tail_missing']} script word(s) not heard; audio {dur:.2f} s vs narration timeline "
            f"{se} s; final 30 ms at {sig['end_db']} dBFS")
    for s in sp["substitutions"]:
        if len(s["word"]) >= thr.get("sub_min_letters", 99) and not s["name"] and s["p"] <= thr.get("sub_max_p", -1):
            add("mispronunciation", s["t"], s["e"], "warning", f"script '{s['word']}', heard '{s['heard']}' (p={s['p']})")
    mo = sp["median_offset"]
    if mo is not None and not cut and abs(mo - thr.get("offset_center", 0)) >= thr.get("offset_tol_s", 9):
        add("sync_offset", 0, dur, "critical", f"narration starts {mo:+.2f} s against the caption timeline "
            f"(dev clean centre {thr.get('offset_center')} s)")
    ref_applies = r.get("expected_voice") in (None, r.get("reference_voice_id"))  # else only line-to-line checks
    for ln in spk["lines"]:
        if overlaps("music_overpower", ln["start"], ln["end"]):
            continue  # the voice print is polluted by the loud bed; that finding already fails the clip
        if ln["end"] - ln["start"] < thr.get("voice_min_line_s", 0):
            continue  # too short for a reliable voice print (Dec 7 held-out: a 1.3 s line read 0.80)
        low_o = ln["sim_others"] is not None and ln["sim_others"] < thr.get(f"sim_others_min_{lang}", -1)
        low_r = ref_applies and ln["sim_ref"] < thr.get(f"sim_ref_min_{lang}", -1)
        if low_o or low_r:
            add("wrong_narrator", ln["start"], ln["end"], "critical",
                f"voice similarity {ln['sim_others']} to the other lines, {ln['sim_ref']} to the channel voice")
    verdict = "FAIL" if any(x["severity"] == "critical" for x in f) else "HOLD" if f else "PASS"
    return verdict, f


def score(name, write=True):
    import numpy as np
    cfg = config()
    thr = cfg["thresholds"]
    rev = json.loads((LAB / name / "review.json").read_text())
    key = {k["id"]: k for k in json.loads((LAB / name / "key.json").read_text())["clips"]}
    rows = []
    for r in rev["clips"]:
        k = key[r["id"]]
        verdict, findings = decide(r, thr)
        row = {"id": r["id"], "lang": k["lang"], "defect": k["defect"], "verdict": verdict,
               "findings": findings, "seconds": r["seconds"], "audio_seconds": r["audio_seconds"],
               "source": k["source"], "export_sha256": k["export_sha256"], "clip_sha256": k["clip_sha256"]}
        if k["defect"] != "clean":
            win = (k["start"] - 0.5, k["end"] + 0.5)
            near = [x for x in findings if x["end"] >= win[0] and x["start"] <= win[1]]
            typed = [x for x in near if x["type"] == k["defect"]]
            row["detected"] = verdict != "PASS" and bool(near)
            row["type_correct"] = bool(typed)
            if typed and k["end"] - k["start"] < 3:
                row["timestamp_error_s"] = round(min(abs(x["start"] - k["start"]) for x in typed), 2)
        rows.append(row)
    bad = [r for r in rows if r["defect"] != "clean"]
    clean = [r for r in rows if r["defect"] == "clean"]
    per = {}
    for d in DEFECTS:
        rr = [r for r in bad if r["defect"] == d]
        if rr:
            per[d] = {"n": len(rr), "not_passed": sum(r["verdict"] != "PASS" for r in rr),
                      "detected_at_location": sum(r["detected"] for r in rr),
                      "type_correct": sum(r["type_correct"] for r in rr)}
    ts = [r["timestamp_error_s"] for r in bad if "timestamp_error_s" in r]
    summary = {
        "clips": len(rows), "clean": len(clean), "defective": len(bad),
        "false_approvals": sum(r["verdict"] == "PASS" for r in bad),
        "false_rejections": sum(r["verdict"] == "FAIL" for r in clean),
        "false_holds": sum(r["verdict"] == "HOLD" for r in clean),
        "defects_not_passed": sum(r["verdict"] != "PASS" for r in bad),
        "detected_at_location": sum(r["detected"] for r in bad),
        "type_correct": sum(r["type_correct"] for r in bad),
        "timestamp_error_median_s": round(float(np.median(ts)), 2) if ts else None,
        "timestamp_error_max_s": round(max(ts), 2) if ts else None,
        "seconds_per_clip": round(float(np.mean([r["seconds"] for r in rows])), 1),
        "audio_seconds_per_clip": round(float(np.mean([r["audio_seconds"] for r in rows])), 1),
        "by_language": {lang: {"defective": sum(r["lang"] == lang for r in bad),
                               "false_approvals": sum(r["lang"] == lang and r["verdict"] == "PASS" for r in bad),
                               "clean": sum(r["lang"] == lang for r in clean),
                               "clean_not_passed": sum(r["lang"] == lang and r["verdict"] != "PASS" for r in clean)}
                        for lang in ("en", "es")},
    }
    out = {"set": name, "scored_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "thresholds_frozen_at": cfg.get("frozen_at"), "thresholds_version": cfg.get("version"),
           "reviewer": rev["reviewer"], "resources": rev["resources"], "summary": summary, "by_defect": per,
           "clips": rows,
           "limits": "Automated assessment, not a human listen. Planted defects are synthetic; a small set does not "
                     "prove general listening reliability. Creative judgments (emotionally fitting music, satisfying "
                     "ending) are not measured by these local tools."}
    if write:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def plan(episode_path, short=True, lang="en"):
    """Sound-design plan for one episode from what the renderer will actually do (studio/make_video.py: music mood
    per format, sidechain ducking, fades, transition/impact/pop SFX, loudnorm) and the narration timings. Read-only:
    it changes no episode and renders nothing."""
    ep = json.loads(Path(episode_path).read_text())
    slug = Path(episode_path).stem
    ident = config().get("identities", {}).get(f"vice-replay-{lang}", {})
    suffix = ("-short" if short else "") + ("-es" if lang == "es" else "")
    tim = ROOT / "output" / slug / f"{slug}{suffix}.timings.json"
    segs = script_segments(json.loads(tim.read_text()), lang) if tim.exists() else []
    music = ep.get("music")
    mood = None if music == "none" else ep.get("mood") or {"news": "hype", "comparison": "tension", "ranking": "tension",
                                                            "quiz": "bright", "details": "bright"}.get(ep.get("format"),
                                                                                                        "night")
    sfx = ep.get("sfx", True)
    from .sound import transition_choice
    trans = transition_choice()
    end = segs[-1]["end"] if segs else None
    p = {"episode": slug, "lang": lang, "export": f"output/{slug}/{slug}{suffix}.mp4",
         "identity": ident or "not defined yet",
         "opening_sound": ("impact on the hook at 0.0 s (studio/sound.py impact)" if sfx else
                           "none: the narration starts at %.2f s on silence" % (segs[0]["start"] if segs else 0)),
         "narration": {"voice": VOICE[lang], "lines": [{"start": s["start"], "end": s["end"],
                                                        "words": len(s["text"].split())} for s in segs],
                       "speech_rate_wps": round(sum(len(s["text"].split()) for s in segs) /
                                                max(0.1, sum(s["end"] - s["start"] for s in segs)), 2) if segs else None},
         "music_mood": mood or "none (episode sets \"music\": \"none\")",
         "background_atmosphere": "none (no ambience layer in the renderer yet; owner gameplay audio only when "
                                  "recorded with radio/music off)",
         "sfx_timestamps": ([{"t": s["start"], "sound": f"transition: {trans} (config transition_sound)"} for s in segs[1:]] +
                            [{"t": "card hits", "sound": "pop (studio/vicecards.py hits, known at render)"}]) if sfx
         else [],
         "ducking": ({"music_level": float(ep.get("music_level", 0.16)), "sidechain_ratio": float(ep.get("music_duck", 6)),
                      "threshold": 0.03, "attack_ms": 15, "release_ms": 350} if mood else None),
         "transitions": f"{trans} on each line change" if sfx else "hard cuts with the narration's own pauses",
         "ending_payoff": ("music fades out over the last 2.5 s" if mood else
                           "narration ends at %.2f s; no musical button" % end if end else None),
         "loudness": "loudnorm I=-14 LUFS, TP -1.5 dBTP, LRA 11 (YouTube playback level)",
         "checks_after_render": "python -m studio.audiodirector review (automated, not a human listen) + "
                                "studio.vice publish QC (silence, loudness, true peak, Whisper vs script)",
         "alternative_mix": "only when a check fails or the reviewer finds music over speech"}
    return p


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.audiodirector", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("build", "review", "score"):
        p = sub.add_parser(c)
        p.add_argument("set", choices=sorted(SETS))
    p = sub.add_parser("plan", help="sound-design plan for one episode (read-only)")
    p.add_argument("episode")
    p.add_argument("--lang", choices=("en", "es"), default="en")
    p.add_argument("--long", action="store_true", help="the main video instead of the Short")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        print(json.dumps(plan(a.episode, short=not a.long, lang=a.lang), ensure_ascii=False, indent=1))
    elif a.cmd == "build":
        build(a.set)
    elif a.cmd == "review":
        if Path(sys.executable).resolve() != VENV.resolve() and VENV.exists():
            sys.exit(subprocess.call([str(VENV), "-W", "ignore", "-m", "studio.audiodirector", "review", a.set],
                                     cwd=ROOT))
        review(a.set)
    else:
        out = score(a.set)
        print(json.dumps(out["summary"], indent=1))
        print(json.dumps(out["by_defect"], indent=1))


if __name__ == "__main__":
    main()
