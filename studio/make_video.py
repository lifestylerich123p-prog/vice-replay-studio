"""Vice Replay Studio: turn an episode script (JSON) into a finished YouTube video.

    python -m studio.make_video episodes/launch-week.json            # 16:9 main video
    python -m studio.make_video episodes/launch-week.json --short    # 9:16 YouTube Short
    python -m studio.make_video episodes/launch-week.json --preview  # fast low-res draft

Output lands in output/<slug>/: video, thumbnail.jpg, description.txt.
"""
import argparse
import asyncio
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from . import brand, lanes

ROOT = Path(__file__).resolve().parent.parent
FPS = 30
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".webp"}
DEFAULT_VOICE = "af_heart"  # Kokoro grade A (am_michael is C+); config/channel.json "voice" overrides


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit("Command failed:\n" + " ".join(map(str, cmd)) + "\n" + r.stderr[-3000:])
    return r.stdout


def join_clips(lst, clips, out):
    """Join finished cards without re-encoding, and stop when one is missing. Dec 25: two renders of one Short shared a
    work folder, a card was gone, and ffmpeg's concat printed an error, wrote the first 15 of 26 seconds and exited 0."""
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    gone = [str(c) for c in clips if not Path(c).exists() or not Path(c).stat().st_size]
    if gone:
        sys.exit("Join stopped, missing card(s): " + ", ".join(gone))
    want = sum(duration(c) for c in clips)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)])
    got = duration(out)
    if got < want - 0.5:
        sys.exit(f"Join stopped: {out} is {got:.1f} s, its cards add up to {want:.1f} s")
    return out


def duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)]).strip())


# ---------- voice ----------

VOICE_DIR = ROOT / "assets" / "voice"
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
KOKORO_FILES = ["kokoro-v1.0.int8.onnx", "voices-v1.0.bin"]
_kokoro = None


def kokoro_tts(text, voice, speed, wav):
    """Kokoro: free open-source neural voice that runs locally (no API key, no internet after first run)."""
    global _kokoro
    if _kokoro is None:
        import urllib.request
        from kokoro_onnx import Kokoro
        VOICE_DIR.mkdir(parents=True, exist_ok=True)
        for f in KOKORO_FILES:
            if not (VOICE_DIR / f).exists():
                print(f"  downloading voice model {f} (one time)...")
                urllib.request.urlretrieve(KOKORO_URL + f, VOICE_DIR / (f + ".part"))
                (VOICE_DIR / (f + ".part")).rename(VOICE_DIR / f)
        _kokoro = Kokoro(str(VOICE_DIR / KOKORO_FILES[0]), str(VOICE_DIR / KOKORO_FILES[1]))
    import soundfile as sf
    samples, sr = _kokoro.create(text, voice=voice, speed=speed, lang="es" if voice[:3] in ("ef_", "em_") else "en-us")
    sf.write(str(wav), samples, sr)
    return wav


PIPER_URL = "https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang}/{region}/{name}/{quality}/"


# Dec 22 (audit RV-4): Piper's model draws random noise on every run, so the same line came out different each time
# (5/5 Spanish reserve restores differed from the registered take). Seeding onnxruntime before the voice loads keeps
# the voice's own noise settings (same delivery) and makes a line reproducible: same text, voice, speed, take -> same
# wav. `take` picks another reading of the same line (promo best-of-N).
# Dec 23: the same seeded run goes through Piper's Python API, so the voice also reports how many audio samples each
# phoneme got (its own alignments, written to <wav>.align.json: exact caption timing instead of a Whisper guess). The
# wav is the CLI's, byte for byte (8/8 Spanish lines at the same seed + length, Dec 23): one chunk per sentence, no
# added silence. Without onnx (requirements: piper-tts[alignment]), with an older Piper or with an empty sidecar path
# it runs Piper's command line exactly as before and writes no alignments.
# argv: <seed> <sidecar path or ""> -m <model> -f <wav> --length_scale <x>
_PIPER_SEEDED = r'''
import importlib.util, runpy, sys
import onnxruntime
getattr(onnxruntime, 'set_seed', lambda s: None)(int(sys.argv.pop(1)))
side = sys.argv.pop(1)
try:
    import inspect, json, wave
    try:
        from piper_tts import PiperVoice, SynthesisConfig
    except ImportError:  # piper-tts 1.8 and older: the same API, module name `piper`
        from piper import PiperVoice, SynthesisConfig
    aligned = (bool(side) and importlib.util.find_spec('onnx') is not None
               and 'include_alignments' in inspect.signature(PiperVoice.load).parameters)
except Exception:
    aligned = False
if not aligned:  # Piper's command line, as before Dec 23
    sys.argv[0] = 'piper'
    runpy.run_module('piper_tts' if importlib.util.find_spec('piper_tts') else 'piper', run_name='__main__',
                     alter_sys=True)
    sys.exit(0)
arg = dict(zip(sys.argv[1::2], sys.argv[2::2]))
voice = PiperVoice.load(arg['-m'], include_alignments=True)
cfg = SynthesisConfig(length_scale=float(arg['--length_scale']))
lines, sentences = [], []
with wave.open(arg['-f'], 'wb') as wav:
    wav.setframerate(voice.config.sample_rate)
    wav.setsampwidth(2)
    wav.setnchannels(1)
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        for chunk in voice.synthesize(line, cfg, include_alignments=True):
            wav.writeframes(chunk.audio_int16_bytes)
            al = chunk.phoneme_alignments
            sentences.append({'samples': int(len(chunk.audio_int16_array)),
                              'phonemes': None if al is None else [[a.phoneme, int(a.num_samples)] for a in al]})
        # each word on its own: how many phoneme words it makes (a number or an acronym can make several)
        lines.append({'text': line, 'words': [' '.join(''.join(s) for s in voice.phonemize(w)) for w in line.split()]})
with open(side, 'w', encoding='utf-8') as f:
    json.dump({'sample_rate': voice.config.sample_rate, 'lines': lines, 'sentences': sentences}, f, ensure_ascii=False)
'''


def _piper_run(text, seed, side, model, wav, length):
    return subprocess.run([sys.executable, "-c", _PIPER_SEEDED, str(seed), str(side), "-m", str(model), "-f", str(wav),
                           "--length_scale", f"{length:.3f}"], input=text, text=True, capture_output=True)


def _piper_ok(r, wav):
    return not r.returncode and Path(wav).exists() and Path(wav).stat().st_size >= 1000


def alignment_path(wav):
    """Piper's phoneme alignments for this voice file (written by piper_tts)."""
    return Path(wav).with_suffix(".align.json")


def piper_tts(text, voice, speed, wav, take=0, source=None):
    """Piper: free open-source neural voice that runs locally (owner Nov 26: natural Spanish narration without paid
    credits). voice = "piper:es_MX-claude-high" (Apache-2.0; Nov 26 test: Whisper heard "GTA 6" correctly, 0.71 word
    match vs 0.65 for Kokoro em_alex). The model (~63 MB) downloads once into assets/voice/ (not committed).
    Dec 23: also writes alignment_path(wav) (Piper's own phoneme timing; `source` = the line before the pronunciation
    respellings, so captions can map spoken words back to the displayed ones). No alignments = no file, same wav."""
    name = voice.split(":", 1)[1]
    locale, speaker, quality = name.rsplit("-", 2)[0], name.rsplit("-", 2)[1], name.rsplit("-", 2)[2]
    model = VOICE_DIR / f"{name}.onnx"
    if not model.exists():
        import urllib.request
        VOICE_DIR.mkdir(parents=True, exist_ok=True)
        base = PIPER_URL.format(lang=locale.split("_")[0], region=locale, name=speaker, quality=quality)
        for f in (f"{name}.onnx", f"{name}.onnx.json"):
            print(f"  downloading voice model {f} (one time)...")
            urllib.request.urlretrieve(base + f, VOICE_DIR / (f + ".part"))
            (VOICE_DIR / (f + ".part")).rename(VOICE_DIR / f)
    length = 1 / max(0.5, speed)  # piper's --length_scale: below 1 = faster
    side = alignment_path(wav)
    part = side.with_name(side.name + ".part")
    for p in (side, part):  # never a stale timing file next to a new voice line
        p.unlink(missing_ok=True)
    try:
        r = _piper_run(text, 1 + int(take), part, model, wav, length)
        if not _piper_ok(r, wav):  # the aligned run failed: Piper's command line as before (fresh process, same seed)
            part.unlink(missing_ok=True)
            r = _piper_run(text, 1 + int(take), "", model, wav, length)
        if not _piper_ok(r, wav):
            raise RuntimeError(f"piper failed: {r.stderr[-200:]}")
        peak_limit(wav)
        _save_alignment(part, side, wav, text, source, voice)
    finally:
        part.unlink(missing_ok=True)
    return wav


def _save_alignment(part, side, wav, spoken, source, voice):
    """Finish Piper's alignment file: bound to the final wav (after peak_limit) by its hash, with the spoken line and
    the line before respellings. Any problem = no file (captions then use Whisper, as before)."""
    try:
        if not part.exists():
            return
        meta = json.loads(part.read_text(encoding="utf-8"))
        from . import pronounce
        meta.update(v=1, wav_sha256=hashlib.sha256(Path(wav).read_bytes()).hexdigest(), spoken=spoken,
                    source=spoken if source is None else source, lang=pronounce.lang_of_voice(voice))
        side.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    except Exception:  # noqa: BLE001
        side.unlink(missing_ok=True)
    finally:
        part.unlink(missing_ok=True)


def peak_limit(wav, ceiling_db=-1.5):
    """Phase 3 voice check (Nov 26): Piper's raw output peaks at 0 dBFS with samples at full scale (clipping). Scale
    the whole line down so its peak sits at `ceiling_db` (no compression: the delivery stays as spoken)."""
    import wave
    import numpy as np
    with wave.open(str(wav)) as w:
        params, raw = w.getparams(), w.readframes(w.getnframes())
    if params.sampwidth != 2:
        return
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64)
    peak = np.max(np.abs(x)) if len(x) else 0
    ceiling = 32767 * 10 ** (ceiling_db / 20)
    if peak > ceiling:
        y = np.clip(np.round(x * (ceiling / peak)), -32768, 32767).astype(np.int16)
        with wave.open(str(wav), "wb") as w:
            w.setparams(params)
            w.writeframes(y.tobytes())


def http_tts(url, headers, payload, out):
    import os
    import urllib.request
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=120) as r:
        out.write_bytes(r.read())
    return out


def premium_tts(text, voice, out_base):
    """Paid voices. Keys come from env vars, or from the Claude cloud proxy, which injects the saved
    key for the host (the placeholder value is then replaced on the way out)."""
    import os
    engine, _, name = voice.partition(":")
    mp3 = out_base.with_suffix(".mp3")
    if engine == "eleven":
        key = os.environ.get("ELEVENLABS_API_KEY", "set-by-proxy")
        return http_tts(f"https://api.elevenlabs.io/v1/text-to-speech/{name}?output_format=mp3_44100_128",
                        {"xi-api-key": key},
                        {"text": text, "model_id": "eleven_multilingual_v2",
                         "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35}}, mp3)
    if engine == "openai":
        key = os.environ.get("OPENAI_API_KEY", "set-by-proxy")
        return http_tts("https://api.openai.com/v1/audio/speech", {"Authorization": f"Bearer {key}"},
                        {"model": "gpt-4o-mini-tts", "voice": name or "onyx", "input": text, "response_format": "mp3",
                         "instructions": "Energetic, confident YouTube gaming news narrator. Punchy, fast-paced, "
                                         "clear. Slight excitement on big numbers and reveals."}, mp3)
    raise ValueError(f"unknown voice engine: {engine}")


def tts(text, voice, rate, out_base, take=0):
    """Voice engines: "eleven:<voice_id>" (ElevenLabs) and "openai:<voice>" (OpenAI) are paid APIs;
    Kokoro voices (am_*, af_*, bm_*, bf_*) run locally for free; en-US-*Neural voices use Microsoft
    edge-tts (needs a normal internet connection). Falls back to robotic espeak-ng. `take`: another Piper reading of
    the same line (Piper is reproducible per take since Dec 22)."""
    from . import pronounce  # Phase 3: GTA names said right (config/pronounce-<lang>.json); captions keep the spelling
    source, text = text, pronounce.apply(text, pronounce.lang_of_voice(voice))
    if voice.startswith("piper:"):  # free local voice (Spanish default since Nov 26)
        try:
            speed = 1 + int(rate.strip("%+")) / 100 if rate.strip("%+-").isdigit() else 1.08
            return piper_tts(text, voice, speed, out_base.with_suffix(".wav"), take, source=source)
        except Exception as e:
            print(f"  ! Piper voice failed ({type(e).__name__}: {e}); using Kokoro em_alex")
            voice = "em_alex"
    if ":" in voice:
        try:
            return premium_tts(text, voice, out_base)
        except Exception as e:
            print(f"  ! {voice.split(':')[0]} voice failed ({type(e).__name__}: {e}); using free Kokoro voice")
            voice = channel_setting("voice") or DEFAULT_VOICE
    if not voice.endswith("Neural"):
        try:
            speed = 1 + int(rate.strip("%+")) / 100 if rate.strip("%+-").isdigit() else 1.08
            return kokoro_tts(text, voice, speed, out_base.with_suffix(".wav"))
        except Exception as e:
            print(f"  Kokoro voice failed ({type(e).__name__}: {e}); trying fallback")
    mp3 = out_base.with_suffix(".mp3")
    try:
        import edge_tts
        v = voice if voice.endswith("Neural") else "en-US-AndrewNeural"
        asyncio.run(edge_tts.Communicate(text, v, rate=rate).save(str(mp3)))
        if mp3.stat().st_size > 1000:
            return mp3
    except Exception as e:  # network blocked, package missing, ...
        print(f"  edge-tts unavailable ({type(e).__name__}); using offline espeak-ng voice")
    if not shutil.which("espeak-ng"):
        sys.exit("No voice engine: run `pip install edge-tts` (recommended) or install espeak-ng.")
    wav = out_base.with_suffix(".wav")
    run(["espeak-ng", "-v", "en-us+m3", "-s", "168", "-w", str(wav), text])
    return wav


# ---------- captions ----------

def ass_time(t):
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


_WHISPER = {}


def _norm_word(w):
    return re.sub(r"[^\w']", "", w.lower()).strip("'")


def align_words(text, audio, lang="en"):
    """Real word timings for our own narration: faster-whisper word timestamps on the TTS audio, matched to the
    script words (difflib). Unmatched script words are interpolated between matched neighbours. Returns a list of
    (start, end) per script word, or None when the match is too weak (then captions fall back to estimates)."""
    try:
        import difflib
        import numpy as np
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    try:
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(audio), "-f", "s16le", "-ac", "1", "-ar",
                              "16000", "-"], capture_output=True).stdout
        pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
        if "m" not in _WHISPER:
            _WHISPER["m"] = WhisperModel("base", device="cpu", compute_type="int8")
        segs, _ = _WHISPER["m"].transcribe(pcm, language=lang, word_timestamps=True, vad_filter=False)
        heard = [(w.word, w.start, w.end) for sg in segs for w in (sg.words or [])]
    except Exception as e:  # model download blocked, decode error...
        print(f"  (caption alignment skipped: {type(e).__name__})")
        return None
    script = text.split()
    a = [_norm_word(x) for x in script]
    b = [_norm_word(x[0]) for x in heard]
    times = [None] * len(script)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = (heard[blk.b + k][1], heard[blk.b + k][2])
    matched = sum(t is not None for t in times)
    if not script or matched / len(script) < 0.6:
        return None
    total = len(pcm) / 16000
    i = 0
    while i < len(times):  # fill gaps: spread unmatched words between the matched neighbours by length
        if times[i] is None:
            j = i
            while j < len(times) and times[j] is None:
                j += 1
            t0 = times[i - 1][1] if i > 0 else 0.0
            t1 = times[j][0] if j < len(times) else total
            lens = [len(script[k]) + 1 for k in range(i, j)]
            acc = t0
            for k, ln in zip(range(i, j), lens):
                d = (t1 - t0) * ln / sum(lens)
                times[k] = (acc, acc + d)
                acc += d
            i = j
        else:
            i += 1
    return times


# ---- Dec 23: exact caption timing from Piper's own phoneme alignments (no Whisper guess for Piper lines) ----
_PIPER_MARKS = {"^", "$", "_"}  # Piper's sentence start / end / silence: never part of a word
_PIPER_PUNCT = set("!'\"(),-.:;?¡¿«»…—–")  # espeak-ng's clause punctuation: a pause, not speech


def _phoneme_words(phonemes):
    """espeak-ng phoneme text -> its words (split on spaces, punctuation stripped, empty dropped)."""
    out = []
    for w in phonemes.split(" "):
        w = "".join(c for c in w if c not in _PIPER_PUNCT)
        if w:
            out.append(w)
    return out


def _piper_spoken_times(meta):
    """One (start, end) in seconds per spoken word (the respelled line Piper read, split on spaces), from Piper's
    per-phoneme sample counts; None when the alignments are missing or don't add up. A word's span runs from its
    first to its last phoneme (pauses for punctuation and sentence ends left out). Each word was also phonemized on its
    own: "2021" or "IShowSpeed" make several phoneme words, and those counts must add up to the sentence's words."""
    sr = float(meta["sample_rate"])
    spans, off = [], 0
    for s in meta["sentences"]:
        if s.get("phonemes") is None or sum(int(n) for _, n in s["phonemes"]) != int(s["samples"]):
            return None
        cur, pos = None, off
        for ph, n in s["phonemes"]:
            n = int(n)
            if ph == " " or ph in _PIPER_MARKS:
                if cur:
                    spans.append(cur)
                cur = None
            elif not all(c in _PIPER_PUNCT for c in ph):
                cur = [pos, pos + n] if cur is None else [cur[0], pos + n]
            pos += n
        if cur:
            spans.append(cur)
        off += int(s["samples"])
    words = [w for ln in meta["lines"] for w in ln["words"]]
    if len(words) != len(str(meta.get("spoken", "")).split()):
        return None
    counts = [len(_phoneme_words(w)) for w in words]
    if sum(counts) != len(spans):
        return None
    out, k, last = [], 0, 0.0
    for c in counts:
        if c:
            a, b = spans[k][0] / sr, spans[k + c - 1][1] / sr
            out.append((a, b))
            last = b
            k += c
        else:  # punctuation-only word ("—"): no sound of its own
            out.append((last, last))
    return out


def _respell_groups(text, lang, spoken=None):
    """Which spoken words each displayed word became, through the pronunciation respellings (config/pronounce-
    <lang>.json, applied exactly like studio.pronounce.apply): [(display indexes, spoken indexes)] in order, e.g.
    "PS5," -> "pe ese cinco," = ([3], [3, 4, 5]). None when the result isn't what was spoken or a group is ambiguous
    (several displayed words became a different number of spoken words)."""
    from . import pronounce
    terms = pronounce.terms(lang)
    org, wi, gap = [], -1, True  # per character: the displayed word(s) it comes from
    for c in text:
        if c.isspace():
            org.append(frozenset())
            gap = True
        else:
            if gap:
                wi, gap = wi + 1, False
            org.append(frozenset((wi,)))
    s = text
    for k in sorted(terms, key=len, reverse=True):
        pat = re.compile(r"(?<![\w'])" + re.escape(k) + r"(?![\w'])", flags=re.I)
        parts, org2, pos = [], [], 0
        for m in pat.finditer(s):
            src = frozenset().union(*org[m.start():m.end()])
            rep = m.expand(terms[k])
            parts += [s[pos:m.start()], rep]
            org2 += org[pos:m.start()] + [frozenset() if c.isspace() else src for c in rep]
            pos = m.end()
        parts.append(s[pos:])
        s, org = "".join(parts), org2 + org[pos:]
    if s != pronounce.apply(text, lang) or (spoken is not None and s != spoken):
        return None
    sw, cur = [], None  # per spoken word: the displayed words it comes from
    for c, o in zip(s, org):
        if c.isspace():
            cur = None
            continue
        if cur is None:
            cur = set()
            sw.append(cur)
        cur |= o
    groups = []
    for j, ds in enumerate(sw):
        if not ds:
            return None
        if groups and ds & groups[-1][0]:
            groups[-1][0] |= ds
            groups[-1][1].append(j)
        else:
            groups.append([set(ds), [j]])
    groups = [(sorted(d), sp) for d, sp in groups]
    if [x for d, _ in groups for x in d] != list(range(wi + 1)):
        return None  # a displayed word said nowhere, twice or out of order
    if any(len(d) > 1 and len(d) != len(sp) for d, sp in groups):
        return None
    return groups


def piper_word_times(text, audio):
    """One (start, end) per displayed word of `text` from Piper's own alignments (alignment_path(audio)), or None:
    no alignment file (Kokoro, a ready-made voice file, Piper without onnx), a file for another wav or another line
    (a "say" line differs from the caption), counts that don't add up, an ambiguous respelling. A displayed word
    respelled into several spoken words ("PS5" -> "pe ese cinco") gets the span of all of them."""
    try:
        side = alignment_path(audio)
        if not side.exists():
            return None
        meta = json.loads(side.read_text(encoding="utf-8"))
        if meta.get("v") != 1 or meta.get("source") != text or \
                meta.get("wav_sha256") != hashlib.sha256(Path(audio).read_bytes()).hexdigest():
            return None
        spoken = _piper_spoken_times(meta)
        groups = spoken and _respell_groups(text, meta.get("lang", "es"), meta.get("spoken"))
        if not groups:
            return None
        out = [None] * len(text.split())
        for d, sp in groups:
            if len(d) == 1:
                out[d[0]] = (spoken[sp[0]][0], spoken[sp[-1]][1])
            else:
                for x, j in zip(d, sp):
                    out[x] = spoken[j]
        if not out or any(t is None for t in out) or any(b[0] < a[0] for a, b in zip(out, out[1:])):
            return None
        return out
    except Exception:  # noqa: BLE001  (a caption must never fail a render)
        return None


def word_times(text, audio, lang="en"):
    """Caption timing for a narration line: Piper's own alignments when they map cleanly onto the displayed words,
    else Whisper (align_words), else None (character-count estimates)."""
    return piper_word_times(text, audio) or align_words(text, audio, lang)


_ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                       "fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: 10 * i for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
_SCALES = {"hundred": 100, "thousand": 1000, "million": 1_000_000, "billion": 1_000_000_000}
_UNITS = {"hours", "hour", "minutes", "minute", "seconds", "percent", "feet", "dollars", "dollar", "million", "billion",
          "thousand", "players", "views", "days", "years", "credits", "fps", "gigabytes", "gb", "cheats", "stars"}


def _num_value(run):
    """Value of a run of English number words ("fifty two", "two hundred fifty thousand"), or None."""
    if len(run) >= 2 and all(w in _ONES and _ONES[w] <= 9 for w in run):
        return None  # a code read digit by digit is not a number to add up (see _digit_code)
    total, cur = 0, 0
    for w in run:
        # spoken years: "nineteen ninety eight" = 19|98, "twenty thirteen" = 20|13 (a tens word or a teen after a
        # number already in progress starts the next two digits; Nov 22 a caption showed "FROM 117" for 1998)
        if cur % 100 and ((w in _TENS) or (w in _ONES and _ONES[w] >= 10)):
            cur = cur * 100 + (_TENS.get(w) or _ONES[w])
        elif w in _ONES:
            cur += _ONES[w]
        elif w in _TENS:
            cur += _TENS[w]
        elif w == "hundred":
            cur = max(cur, 1) * 100
        elif w in _SCALES:
            total += max(cur, 1) * _SCALES[w]; cur = 0
        else:
            return None
    return total + cur


def _digit_code(run):
    """A code read digit by digit ("five two seven zero") as the viewer types it: "5270", or None. Dec 25: the four
    digits were added up and the caption of a door code said "CODE 14"."""
    if len(run) >= 2 and all(w in _ONES and _ONES[w] <= 9 for w in run):
        return "".join(str(_ONES[w]) for w in run)
    return None


def _decimal_at(words, low, i):
    """A spoken decimal starting at word i: "<number words> point <digit words> [million|billion|thousand|percent]".
    Returns (caption text, index of its last word) or None."""
    ends = lambda k: bool(re.search(r"[.,!?;:]$", words[k]))
    j = i
    while j < len(low) and (low[j] in _ONES or low[j] in _TENS or low[j] == "hundred") and not (j > i and ends(j - 1)):
        j += 1
    if j == i or j >= len(low) or low[j] != "point" or ends(j - 1):
        return None
    whole = _num_value(low[i:j])
    k, digits = j + 1, ""
    while k < len(low) and low[k] in _ONES and _ONES[low[k]] <= 9:
        digits += str(_ONES[low[k]])
        k += 1
        if ends(k - 1):
            break
    if whole is None or not digits:
        return None
    txt, last = f"{whole}.{digits}", k - 1
    if not ends(last) and k < len(low) and low[k] in ("million", "billion", "thousand", "percent"):
        txt += "%" if low[k] == "percent" else f" {low[k]}"
        last = k
    tail = re.search(r"[.,!?;:]+$", words[last])
    return txt + (tail.group(0) if tail else ""), last


def display_tokens(words, lang="en"):
    """Caption tokens: runs of spoken number words become digits ("fifty two" -> "52", "ninety eight percent" ->
    "98%"), only when it's clearly a number (2+ words, 10 or more, or followed by a unit), so "number one" and
    "this one floats" stay words. English only: in Spanish "ten cuidado" must not become "10 cuidado".
    Returns [(text, first_word_index, last_word_index, is_number)]."""
    out, i, low = [], 0, [re.sub(r"[^\w]", "", w.lower()) for w in words]
    numw = (set(_ONES) | set(_TENS) | {"hundred"} | set(_SCALES)) if lang == "en" else set()
    while i < len(words):
        dec = _decimal_at(words, low, i) if lang == "en" else None
        if dec:  # "one point eight four billion" -> "1.84 billion" (Nov 23: it showed "one point 12,000,000,000")
            txt, last = dec
            out.append((txt, i, last, True))
            i = last + 1
            continue
        j = i
        while j < len(words) and low[j] in numw and not re.search(r"[.,!?;:]$", words[j][:-1] if j > i else ""):
            j += 1
            if re.search(r"[.,!?;:]$", words[j - 1]):
                break
        run = low[i:j]
        code = _digit_code(run)
        if code:
            tail = re.search(r"[.,!?;:]+$", words[j - 1])
            out.append((code + (tail.group(0) if tail else ""), i, j - 1, True))
            i = j
            continue
        val = _num_value(run) if run else None
        nxt = low[j] if j < len(words) else ""
        if val is not None and (len(run) >= 2 or val >= 10 or nxt in _UNITS) and not (len(run) == 1 and run[0] in _SCALES):
            tail = re.search(r"[.,!?;:]+$", words[j - 1])
            year = 1900 <= val <= 2100 or (1000 <= val < 1900 and not any(w in _SCALES for w in run))
            txt = f"{val}" if year else f"{val:,}"  # 1998, not 1,998
            if run[-1] in ("million", "billion") and val % _SCALES[run[-1]] == 0:  # "800 million", not 800,000,000
                txt = f"{val // _SCALES[run[-1]]:,} {run[-1]}"
            if nxt == "percent":
                txt += "%"; j += 1
                tail = re.search(r"[.,!?;:]+$", words[j - 1])
            out.append((txt + (tail.group(0) if tail else ""), i, j - 1, True))
            i = j
            continue
        if low[i] == "gta" and i + 1 < len(words) and re.fullmatch(r"(5|6|v|vi)s?", low[i + 1]):  # "GTA 6" never splits
            out.append((f"{words[i]} {words[i + 1]}", i, i + 1, False))
            i += 2
            continue
        out.append((words[i], i, i, bool(re.search(r"\d|\$|%", words[i]))))
        i += 1
    return out


def channel_setting(key, default=None):
    """A channel-wide setting from config/channel.json (e.g. "voice", "voice_es", "caption_style")."""
    try:
        return json.loads((ROOT / "config" / "channel.json").read_text()).get(key, default)
    except Exception:  # noqa: BLE001
        return default


def caption_style():
    """"animated" (pop-in groups, bouncing spoken word, numbers as pink digits) or "classic". Set in
    config/channel.json "caption_style" ("animated" since the owner approved it on Nov 21, 2026); the env var
    VR_CAPTIONS overrides it for one render."""
    import os
    if os.environ.get("VR_CAPTIONS"):
        return os.environ["VR_CAPTIONS"]
    try:
        return json.loads((ROOT / "config" / "channel.json").read_text()).get("caption_style", "classic")
    except Exception:  # noqa: BLE001
        return "classic"


CAP_WIDTH = 0.633  # Dec 22, measured: libass draws Montserrat ExtraBold at ASS Fontsize s ~0.633x PIL's width at size s


def caption_fits(texts, size, avail):
    """True when one caption group stays on one line (libass wraps a wider one upward onto a second line, over the
    follow pill on the last segment and over a map pin above the captions). Counts the spoken word's 124% bounce and
    the outline."""
    from PIL import ImageFont
    f = ImageFont.truetype(brand.BODY_FONT, max(8, int(size)))
    up = [str(t).upper() for t in texts]
    full = f.getlength(" ".join(up)) * CAP_WIDTH
    widest = max(f.getlength(t) for t in up) * CAP_WIDTH
    return full + 0.24 * widest + 2 * max(4, size // 10) <= avail


def split_wide_groups(groups, size, avail, fits=None):
    """Dec 22 (Spanish 'DESDE EL ESTACIONAMIENTO,' wrapped to two lines over 'LUGAR #51 PRONTO'): a caption group too
    wide for one line is cut into shorter groups, in order (words are never dropped or reordered; one word that is
    still too wide stays on its own)."""
    fits = fits or (lambda g: caption_fits([tk[0] for tk in g], size, avail))
    out = []
    for g in groups:
        rest = list(g)
        while rest:
            k = len(rest)
            while k > 1 and not fits(rest[:k]):
                k -= 1
            out.append(rest[:k])
            rest = rest[k:]
    return out


def caption_file(text, start, total, out, w, h, vertical, times=None, lang="en"):
    """Burned-in animated captions, 3 (Shorts) or 5 tokens at a time. Each group pops in (85% -> 100%), the token
    being spoken bounces (124% -> 112%) in cyan, and numbers show as digits in hot pink ("52 HOURS", "98%").
    Timed to the real speech when `times` (one (start, end) per script word, from word_times: Piper's own alignments
    or Whisper's align_words) is given; otherwise estimated from character counts."""
    words = text.split()
    animated = caption_style() == "animated"
    toks = display_tokens(words, lang) if animated else [(wd, k, k, False) for k, wd in enumerate(words)]
    groups, cur = [], []
    for tk in toks:
        cur.append(tk)
        if len(cur) >= (3 if vertical else 5) or re.search(r"[.,!?;:]$", tk[0]):
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    size = int(h * (0.052 if vertical else 0.058))
    margin_v = int(h * (0.30 if vertical else 0.08))
    groups = split_wide_groups(groups, size, w - 120)  # Dec 22: one line, never wrapped up over the pill or a map pin
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Cap,Montserrat ExtraBold,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C1F00FF,1,0,0,0,100,100,0,0,1,{max(4, size // 10)},3,2,60,60,{margin_v},1",
        "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    PINK, CYAN, WHITE = r"&H8E1FFF&", r"&HD2E500&", r"&HFFFFFF&"

    def render(group, j, first):
        # every token carries its own colour + scale tags, so the group pop-in (85% -> 100%) and the spoken token's
        # bounce (-> 124% -> 112%) don't cancel each other
        if not animated:  # classic look: the spoken word in cyan, a little bigger, no motion
            return " ".join((rf"{{\c{CYAN}\fscx112\fscy112}}{tx.upper()}{{\c{WHITE}\fscx100\fscy100}}" if q == j else tx.upper())
                            for q, (tx, _, _, _) in enumerate(group))
        start_scale = r"\fscx85\fscy85" if first else r"\fscx100\fscy100"
        parts = []
        for q, (tx, _, _, is_num) in enumerate(group):
            if q == j:
                hi = PINK if is_num else CYAN
                parts.append(rf"{{\c{hi}{start_scale}\t(0,80,\fscx124\fscy124)\t(80,160,\fscx112\fscy112)}}{tx.upper()}")
            else:
                col = PINK if is_num else WHITE
                grow = r"\t(0,90,\fscx100\fscy100)" if first else ""
                parts.append(rf"{{\c{col}{start_scale}{grow}}}{tx.upper()}")
        return " ".join(parts)

    if times and len(times) == len(words):
        ev = []
        for g in groups:
            for j, (_, i0, i1, _) in enumerate(g):
                s0 = start + times[i0][0]
                nxt = g[j + 1][1] if j + 1 < len(g) else None
                s1 = start + (times[nxt][0] if nxt is not None else times[i1][1] + 0.12)
                ev.append([s0, max(s1, s0 + 0.06), render(g, j, j == 0)])
        for a, b in zip(ev, ev[1:]):  # never two groups on screen at once (they'd overlap)
            a[1] = max(a[0] + 0.04, min(a[1], b[0]))
        lines += [f"Dialogue: 0,{ass_time(a)},{ass_time(b)},Cap,,0,0,0,,{txt}" for a, b, txt in ev]
        out.write_text("\n".join(lines), encoding="utf-8")
        return out
    span = total - start - 0.15
    weights = [sum(len(t[0]) + 2 for t in g) + 4 for g in groups]
    t = start
    for g, wt in zip(groups, weights):
        d = span * wt / sum(weights)
        ww = [len(x[0]) + 2 for x in g]
        wt0 = t
        for j, word_len in enumerate(ww):
            wd = d * word_len / sum(ww)
            lines.append(f"Dialogue: 0,{ass_time(wt0)},{ass_time(wt0 + wd)},Cap,,0,0,0,,{render(g, j, j == 0)}")
            wt0 += wd
        t += d
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


# ---------- visuals ----------

def visual_input(media, dur, w, h, seed, work, start=None):
    """ffmpeg input args + filter for the segment background. Clip audio is never used
    (trailer music is what triggers Content ID claims)."""
    if media and Path(media).suffix.lower() in VIDEO_EXT:
        if start is None:  # spread segments across the clip so the same shot isn't reused
            length = duration(media)
            start = (seed * 7.3) % max(1.0, length - dur) if length > dur + 1 else 0
        args = ["-ss", f"{start:.2f}", "-stream_loop", "-1", "-i", str(media)]
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},eq=brightness=-0.04:saturation=1.15"
        return args, vf
    if media and Path(media).suffix.lower() in IMAGE_EXT:
        src = media
    else:
        src = work / f"bg_{seed}.png"
        if not src.exists():
            brand.neon_background(int(w * 1.2), int(h * 1.2), seed=seed).save(src)
    # slow Ken Burns pan across a 120% image (smooth, unlike zoompan)
    bw, bh = int(w * 1.2) // 2 * 2, int(h * 1.2) // 2 * 2
    dx = "(iw-ow)*t/{d}" if seed % 2 == 0 else "(iw-ow)*(1-t/{d})"
    vf = (f"scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
          f"crop={w}:{h}:x='{dx.format(d=dur)}':y='(ih-oh)*0.5'")
    return ["-loop", "1", "-framerate", str(FPS), "-i", str(src)], vf


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


def callout_png(c, w, h, path):
    """Ring + label marking one detail on screen (Details/Tested formats). c: x, y, r (0-1 of width), label."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, r = c["x"] * w, c["y"] * h, c.get("r", 0.08) * w
    for grow, col, wid in ((10, brand.CYAN + (110,), 18), (0, brand.PINK + (255,), 10)):
        d.ellipse([cx - r - grow, cy - r - grow, cx + r + grow, cy + r + grow], outline=col, width=wid)
    if c.get("label"):
        f = brand.font(brand.HEADLINE_FONT, int(w * 0.075))
        tw = f.getlength(c["label"])
        tx = min(max(24, cx - tw / 2), w - tw - 24)
        above = cy - r - w * 0.13 > h * 0.30 and not c.get("label_below")
        ty = cy - r - int(w * 0.13) if above else cy + r + int(w * 0.03)
        d.text((tx, ty), c["label"], font=f, fill=brand.WHITE + (255,), stroke_width=6, stroke_fill=brand.NIGHT + (255,))
    img.save(path)
    return path


def seg_effects(seg, vf, w, h, dur):
    """Optional per-segment editing: smart crop ("focus"), freeze frame ("freeze"), punch-in ("zoom")."""
    focus = seg.get("focus")
    if focus is not None and f"crop={w}:{h}" in vf:  # which part of a wide shot a vertical frame keeps (0 left .. 1 right)
        fx, fy = (focus, 0.5) if isinstance(focus, (int, float)) else (focus[0], focus[1])
        vf = vf.replace(f"crop={w}:{h}", f"crop={w}:{h}:x=(iw-ow)*{fx}:y=(ih-oh)*{fy}", 1)
    pre = ""
    fz = seg.get("freeze")
    if fz:  # play up to `at` seconds (source time), then hold that frame
        pre += f"trim=end={fz['at']},setpts=PTS-STARTPTS,"
    if seg.get("speed"):  # honest slow motion for very short clips (0.5-0.8)
        pre += f"setpts=PTS/{seg['speed']},"
    if fz:
        pre += f"tpad=stop_mode=clone:stop_duration={dur + 1},"
    m = seg.get("magnify")
    if m:  # "magnifier": a box of the full-resolution frame shown large over the blurred, darkened shot
        x0, y0, x1, y1 = m["box"]
        mw = int(w * m.get("width", 0.7)) // 2 * 2
        my = int(h * m.get("y", 0.31))
        vf = (f"split=2[ma][mb];[ma]{vf},boxblur=16:2,eq=brightness=-0.22[mbg];"
              f"[mb]crop=iw*{x1 - x0}:ih*{y1 - y0}:iw*{x0}:ih*{y0},scale={mw}:-2:flags=lanczos,"
              f"drawbox=x=0:y=0:w=iw:h=ih:color=0xFF1F8E@1:t=8[mz];[mbg][mz]overlay=(W-w)/2:{my}")
    vf = pre + vf
    z = seg.get("zoom")
    if z:  # smooth punch-in toward (x, y) starting at `at`
        at, ramp, to = z.get("at", 0), max(0.1, z.get("dur", 0.5)), z.get("to", 1.4)
        ze = f"if(lt(t,{at}),1,min({to},1+({to}-1)*(t-{at})/{ramp}))"  # per-frame scale + crop (zoompan buffered)
        vf += (f",scale=w='trunc({w}*{ze}/2)*2':h='trunc({h}*{ze}/2)*2':eval=frame,"
               f"crop={w}:{h}:x='max(0,min(iw-{w},{z['x']}*iw-{w}/2))':y='max(0,min(ih-{h},{z['y']}*ih-{h}/2))'")
    return vf


def shots_background(i, seg, dur, w, h, work, base):
    """Pacing: a segment with "shots" ([{"media", "start", "focus"?, "gamma"?}, ...]) gets a background that cuts between
    them, evenly across the narration (or by each shot's "dur"). Silent; clip audio is never used."""
    shots = seg["shots"]
    fixed = sum(x.get("dur", 0) for x in shots)
    free = [x for x in shots if not x.get("dur")]
    each = max(0.6, (dur + 0.3 - fixed) / max(1, len(free)))
    parts = []
    for k, sh in enumerate(shots):
        d = sh.get("dur") or each
        m = Path(sh["media"])
        m = m if m.is_absolute() else (base / m).resolve()
        fx = sh.get("focus", seg.get("focus", 0.5))
        sp = sh.get("speed", 1.0)
        st = sh.get("start", 0)
        cut = [c for c in scene_cuts(str(m)) if st + 0.05 < c < st + d * sp]
        if cut or any(abs(c - st) < 0.05 for c in scene_cuts(str(m))):
            print(f"  ! segment {i} shot {k}: {m.name} changes shot at {(cut or [st])[0]:.1f}s inside this shot; "
                  f"check the picture matches the narration")
        out = work / f"shot_{i}_{k}.mp4"
        # a still loops with -loop 1 and a finite -t (with -stream_loop its timestamps never advance and ffmpeg never ends)
        src = (["-loop", "1", "-framerate", str(FPS), "-t", f"{d + 0.5:.2f}", "-i", str(m)] if m.suffix.lower() in IMAGE_EXT
               else ["-ss", f"{sh.get('start', 0):.2f}", "-stream_loop", "-1", "-i", str(m)])
        still = m.suffix.lower() in IMAGE_EXT
        # stills drift sideways (~60 px over the shot) so every shot moves, like the single-image Ken Burns
        cx = f"'clip((iw-ow)*{fx}-30+60*t/{d:.2f},0,iw-ow)'" if still else f"(iw-ow)*{fx}"
        run(["ffmpeg", "-y", "-v", "error", *src,
             "-vf", f"setpts=PTS/{sp},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:x={cx}:y=(ih-oh)/2,"
                    f"eq=brightness=-0.04:saturation=1.15:gamma={sh.get('gamma', 1.0)},setsar=1,fps={FPS}",
             "-t", f"{d:.2f}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)])
        parts.append(out)
    lst = work / f"shots_{i}.txt"
    return join_clips(lst, parts, work / f"shots_{i}.mp4")


_CUTS = {}


def scene_cuts(media):
    """Times (s) where a source clip cuts to a different shot (cached)."""
    if media not in _CUTS:
        r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", str(media), "-vf", "select='gt(scene,0.3)',showinfo",
                            "-f", "null", "-"], capture_output=True, text=True)
        _CUTS[media] = [float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    return _CUTS[media]


def warn_scene_cut(i, seg, dur):
    """A background that runs past a cut inside its clip can show something the narration isn't about."""
    m = seg.get("media")
    if not m or Path(m).suffix.lower() not in VIDEO_EXT or seg.get("freeze") or not Path(m).exists():
        return
    st = seg.get("media_start") or 0
    span = dur * seg.get("speed", 1.0)
    hit = [c for c in scene_cuts(m) if st + 0.3 < c < st + span]
    if hit:
        print(f"  ! segment {i}: background crosses a shot change in {Path(m).name} at {hit[0]:.1f}s; "
              f"check it still shows what the narration says (or use shots/speed)")


def fix_timestamps(path):
    """Nov 22: a card-only Short decoded with "non monotonically increasing dts" (30 fps cards in a 29.97 fps video;
    two frames rounded to the same time) and failed QC's decode check. If the finished file has any decode error,
    re-encode it once at a steady 29.97 fps (same length, audio copied)."""
    path = Path(path)
    err = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"], capture_output=True, text=True).stderr
    if not err.strip():
        return False
    tmp = path.with_name(path.stem + ".fix.mp4")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vf", "fps=30000/1001", "-c:v", "libx264",
                        "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags",
                        "+faststart", str(tmp)], capture_output=True, text=True)
    if r.returncode == 0 and tmp.exists():
        tmp.replace(path)
        print(f"  (fixed timestamps in {path.name}: {err.strip().splitlines()[0][:90]})")
        return True
    tmp.unlink(missing_ok=True)
    return False


def chart_words(chart):
    """The words a chart shows besides names and numbers (label, note, the VS label): what needs a Spanish `chart_es`."""
    words = [chart.get("label"), chart.get("note"), (chart.get("vs") or {}).get("label"), chart.get("text"),
             chart.get("who"), chart.get("q"), chart.get("title"), chart.get("sub"), chart.get("kicker"),
             chart.get("ticker"), *(chart.get("lines") or []),
             *[(chart.get(k) or [None, None])[0] for k in ("a", "b")]]
    return [x for x in words if x and isinstance(x, str) and not x.replace(" ", "").replace(".", "").isdigit()]



_STEP_SLAB = re.compile(r"^\s*(?:STEP|PASO)\s*#?\s*(\d+)\s*[:.!]?\s*$", re.IGNORECASE)


def _said_by_card(headline, chart, look=None):
    """True when every word of the pink headline slab is already in the card's own lettering (kinetic / text cards).
    Dec 23 (fun-to-watch P3, `look` 2 only): a countdown card whose slab only repeats "STEP n" / "PASO n" while the
    card already shows that n big (one statement instead of two). Without look 2 this is exactly the old rule."""
    if look == 2 and (chart or {}).get("type") == "countdown":
        m = _STEP_SLAB.match(headline or "")
        try:
            return bool(m) and int(m.group(1)) == int(chart.get("n", 1))
        except (TypeError, ValueError):
            return False
    if (chart or {}).get("type") not in ("kinetic", "text", "headline", "quote"):
        return False
    import re as _re
    card = " ".join(chart_words(chart)).upper()
    words = _re.findall(r"[A-Z0-9$%]+", headline.upper())
    return bool(words) and all(w_ in card for w_ in words)

def slab_covered(headline, chart, look=None):
    """True when a Short's pink headline slab must not be drawn: the card already says it, or the card's lettering sits
    at the top (`band` "top"), right where the slab goes (Dec 25: 'ACTIVA LA GRABACIÓN' covered 'GRABACIÓN')."""
    return (chart or {}).get("band") == "top" or _said_by_card(headline, chart, look)


def _card_says_it(text, chart):
    """True when at least half the spoken words are already in a lettering hook card (then captions only repeat it)."""
    if (chart or {}).get("type") not in ("kinetic", "headline", "text"):
        return False
    import re as _re
    card = set(_re.findall(r"[a-z0-9$%']+", " ".join(chart_words(chart)).lower()))
    said = [x for x in _re.findall(r"[a-z0-9$%']+", text.lower()) if x not in ("a", "the", "and", "in", "of", "to")]
    return bool(said) and sum(x in card for x in said) / len(said) >= 0.5


def clear_of_button(chart):
    """The closing card without its small line: the follow button is drawn exactly there and covered it (Dec 25,
    'Health · Stamina · Focus'). Lettering at the top of the frame ("band": "top") keeps it: the button is far below."""
    if (chart or {}).get("type") != "kinetic" or not chart.get("sub") or chart.get("band") == "top":
        return chart
    print(f"  ! closing card: small line {chart['sub']!r} left out (the follow button covers it)")
    return {k: v for k, v in chart.items() if k != "sub"}


_CODE_HASH = []
RESUME_CODE = ("make_video.py", "charts.py", "vicecards.py", "cardphotos.py", "brand.py", "mappins.py", "sound.py")


def code_hash():
    """Fingerprint of the renderer's own code: a fix in any of these files invalidates every saved card."""
    if not _CODE_HASH:
        h = hashlib.sha256()
        for name in RESUME_CODE:
            p = Path(__file__).resolve().parent / name
            h.update(p.read_bytes() if p.exists() else name.encode())
        _CODE_HASH.append(h.hexdigest())
    return _CODE_HASH[0]


def segment_key(i, seg, w, h, vertical, enc, voice, rate, vo_file=None):
    """Everything that decides card i's clip: its spec, size, encoder, voice (or ready-made voice file), the photos
    earlier cards already took (cards never repeat a picture) and the renderer's code."""
    from . import cardphotos
    vo = None
    if vo_file and (ROOT / vo_file).exists():
        vo = hashlib.sha256((ROOT / vo_file).read_bytes()).hexdigest()
    from . import mappins, pronounce, renderdeps
    payload = {"i": i, "seg": seg, "w": w, "h": h, "vertical": vertical, "enc": enc, "voice": voice, "rate": rate,
               "vo": vo, "photos_before": sorted(cardphotos.used()), "code": code_hash(),
               "lexicon": pronounce.terms(pronounce.lang_of_voice(voice)),  # a respelling change re-voices the card
               "map": mappins.map_identity(),  # Dec 22 (audit RV-6): HD map vs the fallback poster
               "art": renderdeps.art_files(seg)}  # Dec 25 (review V1): a drawing corrected under the same name
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()


def resume_hit(work, i, key):
    """The saved card i when it was rendered with exactly these inputs and its clip is intact, else None.
    VR_NO_RESUME=1 turns resuming off."""
    if os.environ.get("VR_NO_RESUME") == "1":
        return None
    side = work / f"seg_{i:02d}.resume.json"
    try:
        meta = json.loads(side.read_text())
    except (OSError, ValueError):
        return None
    clip = Path(meta.get("clip", ""))
    if meta.get("key") != key or not clip.exists() or clip.stat().st_size < 1024:
        return None
    try:
        if abs(duration(clip) - float(meta["d"])) > 0.25:  # a clip cut short by the crash: render it again
            return None
    except Exception:
        return None
    return {**meta, "clip": clip, "d": float(meta["d"])}


def resume_save(work, i, key, clip, d, hits, photos):
    """Written only after the card's clip is complete (atomic rename), so a crash never leaves a 'done' marker."""
    side = work / f"seg_{i:02d}.resume.json"
    tmp = side.with_suffix(".tmp")
    tmp.write_text(json.dumps({"key": key, "clip": str(clip), "d": d, "hits": hits, "photos": photos}))
    tmp.replace(side)


def payoff_chart(seg):
    """The next card's chart that a payoff hook shows under its lettering, in the render's language. Dec 22: on a
    Spanish Short the still kept the English map credit ("Map: Rockstar Games (official)"), because the Spanish locale
    was only set on the segment's own chart, not on the previewed one."""
    nxt = seg["_payoff"]
    es = seg.get("_lang") == "es"
    pc = dict(nxt.get("chart_es") if es and nxt.get("chart_es") else nxt["chart"])
    if es:
        pc.setdefault("locale", "es")
    return pc


# ---------- Dec 23 fun-to-watch upgrade: opt-in episode keys (an episode without them renders exactly as before) ----------
# Booked Shorts are re-rendered on fresh containers (studio/spend.py), reserves are restored by re-rendering
# (studio/reserve.py) and the backup publisher renders on an empty runner (studio/fallback.py), so every engine change
# below runs ONLY when the episode carries the key (both are in renderdeps.SHARED_KEYS: the approval fingerprint sees
# them). "sound": 2 = voice brought to VOICE_REF_LUFS before the bed + sidechain (P2), tonal hits on reveal moments
# (P8), the bed starting on a slug-derived bar line (P11). "look": 2 = a countdown slab that only repeats "STEP n" is
# dropped (P3), back-to-back fallback photos rotate through neutral scenery and photo cards alternate a pink / cyan
# tint (P9). content/episode-format.md "Fun to watch" says which Shorts may carry them while experiments run.
SOUND_PLAN, LOOK_PLAN = 2, 2
# Kokoro af_heart (the English voice the current mix was tuned on), segments joined exactly as build() joins them and
# AAC-encoded: 4 English Shorts measured -22.6 / -22.7 / -22.8 / -22.8 LUFS integrated (Dec 23). Piper es_MX measured
# -16.4 to -16.8 on 3 Spanish Shorts, so its bed sat ~6 dB further under the voice than the English bed.
VOICE_REF_LUFS = -22.7
VOICE_GAIN_LIMIT_DB = 18.0  # never move a voice track more than this (a near-silent or clipped track is left as it is)
BED_OFFSET_BARS = 8  # the bed starts on one of the first 8 bar lines (one 4-chord pass of every generated mood)
MOOD_BPM = {"night": 100, "latino": 96}  # the other moods: studio/sound.MOODS
LAST_RENDER = {}  # what the last build() did beyond the episode's own keys (sound 2: measured voice, gain, bed start)


def sound_plan(ep):
    return (ep or {}).get("sound") == SOUND_PLAN


def look_plan(ep):
    return (ep or {}).get("look") == LOOK_PLAN


def tinted(chart, i):
    """look 2 (P9): a photo card gets a warm pink (even cards) or cool cyan (odd cards) tint over the same darkening, so a
    cut between two night skylines reads as a cut. Cards without a photo are returned unchanged."""
    if not str((chart or {}).get("bg", "")).startswith("photo:"):
        return chart
    return dict(chart, _tint="pink" if i % 2 == 0 else "cyan")


def voice_lufs(video):
    """Integrated loudness (LUFS) of a file's audio, or None when ffmpeg can't measure it (no audio, all silence)."""
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "info", "-i", str(video), "-vn", "-af", "ebur128", "-f", "null",
                        "-"], capture_output=True, text=True)
    found = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    try:
        v = float(found[-1])
    except (IndexError, ValueError):
        return None
    return v if v > -70 else None


def voice_gain(measured):
    """dB that bring a voice measured at `measured` LUFS to VOICE_REF_LUFS (0 when unmeasured; capped)."""
    if measured is None:
        return 0.0
    return round(max(-VOICE_GAIN_LIMIT_DB, min(VOICE_GAIN_LIMIT_DB, VOICE_REF_LUFS - measured)), 2)


def bed_offset(slug, bpm, bars=BED_OFFSET_BARS):
    """sound 2 (P11): where the bed starts, in seconds: a whole number of bars (0 .. bars-1) from the slug's SHA-256, so
    the same Short always gets the same start and different Shorts don't all open on bar 1. No new music."""
    if not bpm or not slug:
        return 0.0
    k = int(hashlib.sha256(str(slug).encode()).hexdigest(), 16) % bars
    return round(k * 4 * 60.0 / float(bpm), 4)


def mood_bpm(mood):
    if mood in MOOD_BPM:
        return MOOD_BPM[mood]
    from . import sound
    return sound.MOODS[mood][0] if mood in sound.MOODS else MOOD_BPM["night"]


def photo_runs(segments, vertical, payoff):
    """look 2 (P9): {segment index: position in a run of back-to-back FALLBACK photo cards} (cards whose words name no
    exact picture and match no topic, which all used to land in the same 'city' pool). Computed from the episode alone,
    so a resumed render gets the same pictures. A card without a picked photo (a map, an explicit "bg", footage, the
    payoff hook's still) ends a run."""
    from . import cardphotos
    if not cardphotos.enabled():
        return {}
    out, run_ = {}, -1
    for i, s in enumerate(segments):
        es = s.get("_lang") == "es"
        chart = (s.get("chart_es") if es and s.get("chart_es") else s.get("chart")) or {}
        picks = bool(s.get("chart")) and chart.get("type") != "map" and "bg" not in chart and \
            s.get("_card_photos", True) and not (vertical and i == 0 and payoff)
        if not picks:
            run_ = -1
            continue
        if vertical and i == 1 and payoff:  # build() picks card 1's photo early, from the English chart's words
            words = " ".join(str(s.get(k, "")) for k in ("headline", "text")) + " " + " ".join(chart_words(s["chart"]))
        else:
            words = " ".join(str(s.get(k, "")) for k in ("headline", "text")) + " " + " ".join(chart_words(chart))
        if cardphotos.falls_back(words):
            run_ += 1
            out[i] = run_
        else:
            run_ = -1
    return out


def reveal_landing(spec, dur):
    """When a map card's camera has stopped on its final pin (seconds into the card, `dur` = the card's length)."""
    style = spec.get("style", "zoom")
    if style == "route":
        return dur * 0.9
    if style == "steps":
        stops = spec.get("steps") or [{}]
        return (len(stops) - 1) * dur * 0.8 / len(stops) + 0.25
    return dur * 0.55


def pin_callout(c, card, w, h, dur, cover=False):
    """P10: a {"pin": true | k, "at": s, "label"?, "r"?} callout placed on the map card's own pin k (1-based; true = the
    last / only pin), from charts.final_pins (the renderer's view maths), shown no earlier than the camera has stopped.
    Not a map card or an unknown place: None (no ring) rather than a guessed spot."""
    from . import charts
    out = {k: v for k, v in c.items() if k != "pin"}
    try:
        pins = charts.final_pins(card, w, h) if (card or {}).get("type") == "map" else []
    except (KeyError, ValueError, TypeError):
        pins = []
    k = c["pin"]
    try:  # a typo ("two", null, a list) skips the ring with the warning below instead of stopping the render
        idx = (len(pins) - 1) if k is True else int(k) - 1
    except (TypeError, ValueError):
        idx = -1
    if not pins or not 0 <= idx < len(pins):
        print(f"  ! callout on pin {k}: no such pin on this card; callout skipped")
        return None
    px, py = pins[idx]
    land = 0.0 if cover else reveal_landing(card, dur)
    if (card or {}).get("style") == "steps" and k is not True:
        n = len(card.get("steps") or [{}])
        land = 0.0 if cover else idx * dur * 0.8 / n + 0.25
    return dict(out, x=round(px / w, 4), y=round(py / h, 4), at=round(max(float(c.get("at", 0)), land), 3))


def segment_callout(seg, card, w, h, dur, cover=False):
    """The ring a segment draws: its own hand-placed callout exactly as before, or, when the callout carries a "pin"
    key (Dec 23, P10), the map card's own pin via pin_callout. A "pin" typo (0, false, null, "two") skips the ring with a
    warning instead of failing on the missing x/y (Dec 24 review). None = no ring."""
    c = seg.get("callout")
    if isinstance(c, dict) and "pin" in c:
        return pin_callout(c, card, w, h, dur, cover)
    return c


def render_segment(i, seg, audio, w, h, vertical, work, enc):
    voice_dur = duration(audio)
    # "pad": seconds held after the line (default 0.45); "hard_cut": no dip to black between segments. Montage Shorts
    # (Nov 22, "match the energy" of the top GTA 6 montages) use pad ~0.1 + hard cuts so the pictures change on the beat.
    # Shorts default to the montage energy (Nov 22, owner: "match the energy"): 0.2 s after each line and hard cuts;
    # long videos keep 0.45 s and the soft dip between segments. A segment can still set either key itself.
    dur = round(voice_dur + float(seg.get("pad", 0.2 if vertical else 0.45)), 2)
    warn_scene_cut(i, seg, dur)
    lang_ = seg.get("_lang", "en")
    slab = seg.get("headline", "")
    if vertical and seg.get("chart") and slab and (slab_covered(slab, seg.get("chart_es") if lang_ == "es" and
                                                    seg.get("chart_es") else seg["chart"], seg.get("_look")) or
                                                   (i == 0 and seg.get("_payoff"))):
        slab = ""  # Nov 24 hook v2 + review: the card already shouts it; one statement instead of three (any segment)
    if seg.get("chart"):  # our own animated graphic (studio/charts.py): original visuals, not reused footage
        from . import charts
        chart = seg["chart"]
        if "map" in (chart.get("type"), ((seg.get("_payoff") or {}).get("chart") or {}).get("type")):
            charts.load_map(strict=True)  # Dec 22 (audit RV-6): never a silent low-resolution map in a video
        if seg.get("_lang") == "es":  # Nov 22: Spanish Shorts showed the English labels/notes and 3,790.5-style numbers
            chart = dict(seg.get("chart_es") or chart)
            chart.setdefault("locale", "es")
            if not seg.get("chart_es") and chart_words(chart) and chart.get("locale") == "es" and \
                    not seg["chart"].get("locale") == "es":
                print(f"  ! segment {i}: Spanish render shows the English chart text {chart_words(chart)}; add `chart_es`")
        if vertical and seg.get("cta"):
            chart = clear_of_button(chart)
        if vertical and i == 0:  # a Short's first frame is its cover: show the whole hook card at once
            chart = dict(chart, cover=True)
        if vertical and slab and chart.get("type") == "map":  # Dec 22 (audit RV-8): the series badge goes under the
            chart = dict(chart, _slab_y1=round(brand.headline_bottom(slab, w, h, True) / h, 4))  # slab's real bottom
        if vertical and i == 0 and seg.get("_payoff") and chart.get("type") == "kinetic":
            # Nov 24 review ("show the payoff in the first frame"): the hook lettering sits on top of the next card's
            # finished picture (the pinned map, the tier board) instead of a photo card that says nothing yet.
            pc = payoff_chart(seg)
            band_y1 = 0.285
            if pc.get("type") == "tier":  # the taller Shorts board starts at 26.5%: lettering above it, no board title
                pc, band_y1 = dict(pc, title=None), 0.25
            if seg.get("_look") == 2:  # the hook shows card 1's picture with card 1's tint
                pc = tinted(pc, 1)
            st = charts.still(pc, w, h, work / f"payoff_{i}.png", seed=i + 1)
            chart = dict(chart, bg=f"still:{st}", band="top", band_y1=band_y1, moving=False)  # the payoff picture stands still
        if "bg" not in chart and chart.get("type") != "map" and seg.get("_card_photos", True):  # photo cards (owner approved Nov 24)
            from . import cardphotos
            if cardphotos.enabled():
                words = " ".join(str(seg.get(k, "")) for k in ("headline", "text")) + " " + " ".join(chart_words(chart))
                if seg.get("_look") == 2:  # Dec 23 (P9): neutral-scenery rotation for back-to-back fallback cards
                    ph = cardphotos.pick(words, i, used=seg.get("_photos_used", ()), rotate=seg.get("_photo_rot"))
                else:
                    ph = cardphotos.pick(words, i, used=seg.get("_photos_used", ()))
                if ph:
                    chart = dict(chart, bg=f"photo:{ph}")
        if seg.get("_look") == 2:
            chart = tinted(chart, i)
        if seg.get("_sound") == 2:  # Dec 23 (P8): the card reports its reveal moments as typed hits
            chart = dict(chart, _sound=2)
        seg = dict(seg, media=str(charts.render(chart, dur + 0.5, w, h, work / f"chart_{i}.mp4", seed=i)),
                   media_start=0, focus=None)
    if seg.get("shots"):
        seg = dict(seg, media=str(shots_background(i, seg, dur, w, h, work, Path(seg.get("_base", ".")))),
                   media_start=0, focus=None)
    media = seg.get("media")
    if media and not Path(media).exists():
        print(f"  ! media not found, using generated background: {media}")
        media = None
    vin, vf = visual_input(media, dur, w, h, i, work, seg.get("media_start"))
    vf = seg_effects(seg, vf, w, h, dur)
    ov = work / f"ov_{i}.png"
    brand.headline_card(slab, w, h, vertical, seg.get("cta"), seg.get("_series"), lang_).save(ov)
    lang = seg.get("_lang", "en")
    times = word_times(seg["text"], audio, lang) if seg.get("_align", True) else None  # Dec 23: Piper's own first
    seg["_aligned"] = bool(times)
    subs = caption_file(seg["text"], 0.2, dur, work / f"cap_{i}.ass", w, h, vertical, times=times, lang=lang)
    caps = f"subtitles='{subs}':fontsdir='{brand.FONTS}',"
    card = seg.get("chart_es") if lang_ == "es" and seg.get("chart_es") else seg.get("chart")  # the card ON SCREEN
    if vertical and i == 0 and (seg.get("_payoff") or _card_says_it(seg["text"], card)):
        caps = ""  # Nov 24 review: one text layer per idea; the hook lettering already says it (and on a payoff hook the
        # captions ran under the pin and its label)
    if vertical and seg.get("_look") == 2 and seg.get("cta") and _card_says_it(seg["text"], card):
        caps = ""  # Dec 24: the closing card already shows these words; the captions ran into the follow badge
    if vertical and caps and (card or {}).get("style", "zoom") != "steps":  # one-pin cards (zoom / route / area)
        from . import charts
        low = charts.pin_under_captions(card, w, h)
        if low:  # Dec 22 (audit RV-1): the view can't bring this pin above the captions (map edge): no captions on
            caps = ""  # this card, so the pin and its number stay readable (the narration still says the place)
            print(f"  ! segment {i}: the map pin ends at {low:.0%} of the height, in the caption band; no captions here")
    out = work / f"seg_{i:02d}.mp4"
    hard = bool(seg.get("hard_cut", vertical))
    fade_in = "" if (vertical and i == 0) or hard else "fade=t=in:st=0:d=0.25,"  # a Short's first frame is its cover
    fade_out = "null" if hard else f"fade=t=out:st={dur - 0.25}:d=0.25"
    extra, co = [], ""
    c = segment_callout(seg, card, w, h, dur + 0.5, cover=vertical and i == 0)
    if c:
        extra = ["-loop", "1", "-i", str(callout_png(c, w, h, work / f"callout_{i}.png"))]
        co = f"[c0];[c0][3:v]overlay=0:0:enable='gte(t,{c.get('at', 0)})'"
    fc = (f"[0:v]{vf},setsar=1,fps={FPS}[bg];[bg][1:v]overlay=0:0{co},"
          f"{caps}"
          f"{fade_in}{fade_out}[v];"
          f"[2:a]adelay=200|200,apad,atrim=0:{dur},aformat=sample_rates=48000:channel_layouts=stereo[a]")
    run(["ffmpeg", "-y", "-v", "error", *vin, "-loop", "1", "-i", str(ov), "-i", str(audio), *extra,
         "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-t", str(dur), *enc, str(out)])
    return out, dur


def render_card(name, img, dur, work, enc, w, h):
    """Still card (intro/outro) with a gentle zoom-in and fades, silent audio."""
    out = work / f"{name}.mp4"
    vf = (f"scale={int(w * 1.08)}:-2,crop={w}:{h}:x='(iw-ow)/2':y='(ih-oh)/2',"
          f"scale={w}:{h},zoompan=z='1+0.04*on/{int(dur * FPS)}':d=1:s={w}x{h}:fps={FPS},"
          f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur - 0.35}:d=0.35")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", str(img),
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-vf", vf, "-t", str(dur), *enc, str(out)])
    return out


STING = ROOT / "assets" / "intro" / "sting.mp4"  # AI-made neon flythrough (Everygen, Nov 20): graphics only, no text


def intro_overlay(title, w, h, path):
    """Wordmark + title on a transparent layer, for the animated intro."""
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 70)))
    wm = brand.wordmark(int(h * 0.13))
    img.alpha_composite(wm, ((w - wm.width) // 2, int(h * 0.26)))
    f, lines = brand.fit_lines(title.upper(), brand.HEADLINE_FONT, int(w * 0.85), int(h * 0.06), 30)
    d = ImageDraw.Draw(img)
    y = int(h * 0.26) + wm.height + int(h * 0.04)
    for ln in lines:
        d.text(((w - f.getlength(ln)) / 2, y), ln, font=f, fill=brand.WHITE, stroke_width=5, stroke_fill=brand.NIGHT)
        y += int(f.size * 1.15)
    img.save(path)
    return path


def render_intro(title, work, enc, w, h, dur=3.0):
    """Long-video intro: the animated neon sting under the wordmark and title (falls back to the still card)."""
    if not STING.exists():
        return render_card("intro", intro_image(title, w, h, work / "intro.png"), 2.6, work, enc, w, h)
    ov = intro_overlay(title, w, h, work / "intro_overlay.png")
    out = work / "intro.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(STING), "-loop", "1", "-t", str(dur), "-i", str(ov),
         "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-filter_complex",
         f"[0:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={FPS}[bg];"
         f"[1:v]format=rgba,fade=t=in:st=0.35:d=0.45:alpha=1[o];[bg][o]overlay=0:0:eof_action=pass,"
         f"fade=t=out:st={dur - 0.35}:d=0.35[v]",
         "-map", "[v]", "-map", "2:a", "-t", str(dur), *enc, str(out)])
    return out


def intro_image(title, w, h, path):
    img = brand.neon_background(w, h, seed=7).convert("RGBA")
    shade = Image.new("RGBA", (w, h), (0, 0, 0, 110))
    img.alpha_composite(shade)
    wm = brand.wordmark(int(h * 0.13))
    img.alpha_composite(wm, ((w - wm.width) // 2, int(h * 0.30)))
    f, lines = brand.fit_lines(title.upper(), brand.HEADLINE_FONT, int(w * 0.85), int(h * 0.06), 30)
    d = ImageDraw.Draw(img)
    y = int(h * 0.30) + wm.height + int(h * 0.04)
    for ln in lines:
        d.text(((w - f.getlength(ln)) / 2, y), ln, font=f, fill=brand.WHITE, stroke_width=4, stroke_fill=brand.NIGHT)
        y += int(f.size * 1.15)
    img.convert("RGB").save(path)
    return path


def outro_image(text, w, h, path):
    img = brand.neon_background(w, h, seed=11).convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 120)))
    d = ImageDraw.Draw(img)
    f = brand.font(brand.HEADLINE_FONT, int(h * 0.13))
    label = "SUBSCRIBE"
    tw = f.getlength(label)
    x, y = (w - tw) / 2, h * 0.33
    d.rounded_rectangle([x - 50, y - 10, x + tw + 50, y + f.size * 1.2], radius=24, fill=brand.PINK)
    d.text((x, y), label, font=f, fill=brand.WHITE)
    f2, lines = brand.fit_lines(text.upper(), brand.HEADLINE_FONT, int(w * 0.8), int(h * 0.055), 28)
    y2 = y + f.size * 1.5
    for ln in lines:
        d.text(((w - f2.getlength(ln)) / 2, y2), ln, font=f2, fill=brand.CYAN, stroke_width=3, stroke_fill=brand.NIGHT)
        y2 += f2.size * 1.2
    wm = brand.wordmark(int(h * 0.06))
    img.alpha_composite(wm, ((w - wm.width) // 2, int(h * 0.08)))
    img.convert("RGB").save(path)
    return path


# Dec 24 (es-sound review): each card's audio is encoded in whole AAC frames, so the joined file's sound is 5-30 ms
# longer per card than its picture, and every mix so far passed those overlaps on: read back to back, the voice of a
# 9-card Short ended 0.26 s behind its captions; read by its timestamps, loudnorm left a hole of up to 0.1 s about 3 s
# before the end (38 of 85 local renders: 60 ms or more, 31 of them inside a narration line); and the mix with music
# could stop up to 0.1 s early, on the last word (gta6-black-bear-where es: 0.03 s). PIN_VOICE puts the narration on its
# own timestamps (only the silence each card starts with is trimmed), the mix runs to the end of the picture, and
# PIN_OUT numbers the final samples without a jump. Only for "recipe_version" >= 2, so every render approved before
# comes out byte for byte the same.
PIN_VOICE = "aresample=async=1:min_hard_comp=0.001:first_pts=0,apad=pad_dur=0.5,"
PIN_OUT = ",asetpts=N/SR/TB"


def loudness_filter(pin=False):
    """The final loudness pass; `pin` (recipe_version >= 2) numbers its samples without a jump, see PIN_OUT."""
    return "loudnorm=I=-14:TP=-1.5:LRA=11" + (PIN_OUT if pin else "")


def mix_audio(video, music, sfx, out, enc_audio, music_level=0.16, duck_ratio=6, voice_gain_db=None, music_offset=0.0,
              pin=False):
    """Voice + music bed that ducks under the voice (sidechain) + sound effects.
    Nov 24 (owner: "I don't hear any music"): the default bed sits ~18 dB under the voice, inaudible on a phone; an
    episode can set "music_level" (e.g. 0.45) and "music_duck" (sidechain ratio, e.g. 2.5) to make the music heard.
    Dec 23 ("sound": 2 only): `voice_gain_db` brings the narration to VOICE_REF_LUFS before the bed and the sidechain
    key, so English and Spanish get the same bed-to-voice ratio (music_level / music_duck then act on the normalised
    voice); `music_offset` starts the looped bed that many seconds in (atrim on the looped stream: ffmpeg's input -ss
    with -stream_loop restarted the first loop at the wrong place in a Dec 23 test). Both None/0 = today's exact graph.
    `pin` (Dec 24, "recipe_version" >= 2 only): the narration stays on the picture's timeline, see PIN_VOICE."""
    total = duration(video)
    ins = ["-i", str(video)]
    fc = "[0:a]asplit=2[v][key];" if voice_gain_db is None else f"[0:a]volume={voice_gain_db:.2f}dB,asplit=2[v][key];"
    mixin = "[v]"
    n = 1
    if music:
        ins += ["-stream_loop", "-1", "-i", str(music)]
        start = f"atrim=start={music_offset:.4f},asetpts=PTS-STARTPTS," if music_offset else ""
        fc += (f"[{n}:a]{start}volume={music_level},afade=t=in:d=0.8,afade=t=out:st={max(0, total - 2.5)}:d=2.5,"
               f"atrim=0:{total},aformat=sample_rates=48000:channel_layouts=stereo[mraw];"
               f"[mraw][key]sidechaincompress=threshold=0.03:ratio={duck_ratio}:attack=15:release=350[m];")
        mixin += "[m]"
        n += 1
    else:
        fc += "[key]anullsink;"
    if sfx:
        ins += ["-i", str(sfx)]
        fc += f"[{n}:a]volume=0.55,aformat=sample_rates=48000:channel_layouts=stereo[s];"
        mixin += "[s]"
        n += 1
    fc += f"{mixin}amix=inputs={n}:duration=first:normalize=0" + (f",atrim=0:{total}[a]" if pin else "[a]")
    if pin:
        fc = fc.replace("[0:a]", f"[0:a]{PIN_VOICE}", 1)
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", *enc_audio, str(out)])


def fmt_ts(t):
    t = int(t)
    return f"{t // 60}:{t % 60:02d}"


def chapter_ts(t, pad=0.45):
    """A chapter's whole-second time. Every segment ends with a silent "pad" (default 0.45 s), so the first whole
    second at or after (cut - pad) lands in that silence or just after the cut, never on the previous section's last
    words. Dec 8 review: flooring put two chapters ~1 s early (81.99999 s -> 1:21, 96.85 s -> 1:36)."""
    import math
    return fmt_ts(max(0, math.ceil(round(t - pad, 3))))


def youtube_chapters(chapters):
    """YouTube chapters need: first at 0:00, at least 3, each >= 10 s. Returns (kept, dropped)."""
    kept, dropped = [], []
    for s, n in chapters:
        if not kept:
            kept.append((0.0, n))
        elif s - kept[-1][0] >= 10:
            kept.append((s, n))
        else:
            dropped.append((s, n))
    return kept, dropped


def build(ep, base, slug, segments, vertical, preview, enc, w, h, voice, rate, name):
    """Render one video (main or a Short) and return (final_path, chapters, used_footage)."""
    out_dir = ROOT / "output" / slug
    work = out_dir / (f"work_{name}" if vertical else "work")
    work.mkdir(parents=True, exist_ok=True)
    # Footage library: every file in media/ (official screenshots, trailer clips, your gameplay).
    # Segments without their own "media" rotate through it; "media": "none" keeps the neon background.
    library = sorted(p for p in (ROOT / "media").rglob("*")
                     if p.suffix.lower() in VIDEO_EXT | IMAGE_EXT and "raw" not in p.parts
                     and p.parent.name != "art")  # Dec 24: our own backgrounds (media/art) are picked by name only
    # The owner's own gameplay is the best stock footage: Shorts use it for every segment whenever highlights
    # exist (newest first), unless a segment sets "keep_media": true or the episode sets "use_gameplay": false.
    gameplay = sorted((p for p in (ROOT / "media" / "gameplay").glob("*") if p.suffix.lower() in VIDEO_EXT),
                      key=lambda p: p.stat().st_mtime, reverse=True) if (ROOT / "media" / "gameplay").exists() else []
    # YouTube limits ads on graphic violence in a video's first 7 seconds, so the opening segment only uses calm
    # gameplay (Drive folders "Scenery & cars", "Funny & fails", "Glitches"); otherwise it keeps its own picture.
    calm = set()
    done_file = ROOT / "media" / "gameplay" / "processed.json"
    if done_file.exists():
        for hs in json.loads(done_file.read_text()).values():
            for h in hs:
                if h.get("category") in ("Scenery & cars", "Funny & fails", "Glitches"):
                    calm.add(Path(h["file"]).name)
    calm_clips = [p for p in gameplay if p.name in calm]
    if ep.get("lane"):  # Dec 24 (decision brand-lanes-dec24): nothing of Rockstar's in a video that isn't about GTA 6
        library, gameplay, calm_clips = [], [], []
        for s in segments:
            s["_card_photos"] = False
    if vertical and gameplay and ep.get("use_gameplay", True):
        g = 0
        for idx, s in enumerate(segments):
            if s.get("keep_media") or s.get("media") == "none":
                continue
            if idx == 0:
                if calm_clips:
                    s["media"], s["media_start"] = str(calm_clips[0]), None
                continue
            s["media"] = str(gameplay[g % len(gameplay)])
            s["media_start"] = None
            g += 1
        print(f"  using {min(g, len(gameplay))} of the owner's gameplay clips as Short backgrounds (opening kept calm)")
    elif gameplay:
        library = [p for p in gameplay if p not in calm_clips] + [p for p in library if p not in gameplay]
        if segments and not segments[0].get("media") and calm_clips:
            segments[0]["media"] = str(calm_clips[0])
    k = 0
    for s in segments:
        s["_base"] = str(base)
        if s.get("media") == "none":
            s["media"] = None
        elif s.get("media"):
            s["media"] = str((base / s["media"]).resolve()) if not Path(s["media"]).is_absolute() else s["media"]
        elif library:
            s["media"] = str(library[(k + len(slug)) % len(library)])
            k += 1
    used_footage = any(s.get("media") for s in segments)
    if vertical and segments and ep.get("follow_cta", True):
        # Nov 25: trust the render's own language tag. The old guess ("any line reads the same in both languages")
        # put the Spanish badge on an English quiz Short whose answers ("Vice City FM.", "Dolores.") are the same in both.
        langs = {s.get("_lang") for s in segments if s.get("_lang")}
        es = ("es" in langs) if langs else (any(s.get("text_es") for s in segments) and
                                            all(s.get("text") == s.get("text_es") for s in segments if s.get("text_es")))
        # Nov 24 (subscribers): an episode can promise the next one instead, e.g. "cta_es": "PARTE 2 MAÑANA: SÍGUENOS"
        segments[-1]["cta"] = ((ep.get("cta_es") if es else ep.get("cta")) or
                               (lanes.badge("es" if es else "en") if ep.get("lane") else
                                "SÍGUENOS: GTA 6 A DIARIO" if es else "FOLLOW FOR DAILY GTA 6"))

    parts, chapters, t = [], [], 0.0
    cuts, impacts, timings = [], [0.0], []  # sound effects: impact on the hook, whoosh on every cut
    pops = []  # soft pops where a lettering card lands a word or number (studio/vicecards.py)
    if not vertical and ep.get("intro", True):  # Dec 8: "intro": false = first word within 1 s (long-form review 4)
        intro = render_intro(ep["title"], work, enc, w, h)
        parts.append(intro)
        t += duration(intro)
    from . import cardphotos
    try:  # Dec 23 night: episodes written for the Dec 23 rules skip the people/vehicle scenery shots (cardphotos)
        _recipe2 = int(ep.get("recipe_version") or 0) >= 2
    except (TypeError, ValueError):
        _recipe2 = False
    # photo cards: no picture twice in one video; a "where is it" Short never shows a vehicle its line doesn't name
    cardphotos.reset(safe_scenery=_recipe2,
                     no_cars=_recipe2 and any((s.get("chart") or {}).get("type") == "map" for s in segments))
    from . import charts as _charts
    sound2, look2 = sound_plan(ep), look_plan(ep)
    typed = []  # sound 2: [time, kind] reveal hits (studio/sound.py TYPED)
    payoff = bool(vertical and len(segments) > 1 and ep.get("payoff_hook", True) and segments[0].get("payoff", True) and
                  (segments[0].get("chart") or {}).get("type") == "kinetic" and
                  (segments[1].get("chart") or {}).get("type") in _charts.PAYOFF_TYPES)
    if look2:  # Dec 23: only episodes with the key carry these markers, so other segments' cache keys are unchanged
        runs = photo_runs(segments, vertical, payoff)
        for idx, s in enumerate(segments):
            s["_look"] = LOOK_PLAN
            if idx in runs:
                s["_photo_rot"] = runs[idx]
    if sound2:
        for s in segments:
            s["_sound"] = SOUND_PLAN
    if payoff:
        nxt = segments[1]
        if "bg" not in nxt["chart"] and nxt["chart"]["type"] != "map" and nxt.get("_card_photos", True) \
                and cardphotos.enabled():  # pick the next card's photo now, so the hook shows the same picture
            words = " ".join(str(nxt.get(k, "")) for k in ("headline", "text")) + " " + " ".join(chart_words(nxt["chart"]))
            if look2:
                ph = cardphotos.pick(words, 1, used=nxt.get("_photos_used", ()), rotate=nxt.get("_photo_rot"))
            else:
                ph = cardphotos.pick(words, 1, used=nxt.get("_photos_used", ()))
            if ph:
                for key in ("chart", "chart_es"):
                    if nxt.get(key):
                        nxt[key] = dict(nxt[key], bg=f"photo:{ph}")
        if nxt["chart"]["type"] == "map":  # the hook already showed the pinned map: no zoom back out to the state
            for key in ("chart", "chart_es"):
                if nxt.get(key):
                    nxt[key] = dict(nxt[key], z0=min(1.0, float(nxt[key].get("to", 0.28)) * 1.6))
        segments[0]["_payoff"] = nxt
    for i, seg in enumerate(segments):
        print(f"[{i + 1}/{len(segments)}] {seg.get('headline') or seg['text'][:40]}")
        # a ready-made voice file (e.g. an Everygen voiceover) wins over TTS: "audio" (English) / "audio_es"
        vo_file = seg.get("audio_es") if seg.get("_lang") == "es" else seg.get("audio")
        key = segment_key(i, seg, w, h, vertical, enc, voice, rate, vo_file)
        cached = resume_hit(work, i, key)
        if cached:  # Nov 25: a restart (container reclaimed mid-render) resumes instead of redoing every card
            clip, d, hits = cached["clip"], cached["d"], cached.get("hits")
            cardphotos.mark_used(cached.get("photos", ()))
            print("  (resumed: this card was already rendered with the same inputs)")
        else:
            photos_before = cardphotos.used()
            if vo_file and (ROOT / vo_file).exists():
                audio = work / f"vo_{i:02d}{Path(vo_file).suffix}"
                shutil.copy(ROOT / vo_file, audio)
            else:
                # Phase 4: narration may differ from the captions ("say" / "say_es": what the voice reads, e.g. a
                # pronunciation-friendly line); captions always show "text" / "text_es", spelled correctly
                say = seg.get("say_es") if seg.get("_lang") == "es" else seg.get("say")
                audio = tts(say or seg["text"], voice, rate, work / f"vo_{i:02d}")
            clip, d = render_segment(i, seg, audio, w, h, vertical, work, enc)
            hits_file = work / f"chart_{i}.hits.json"
            hits = None
            if seg.get("chart") and hits_file.exists():
                hits = json.loads(hits_file.read_text())
                hits_file.unlink()
            resume_save(work, i, key, clip, d, hits, sorted(cardphotos.used() - photos_before))
        if hits and sound2:  # Dec 23 (P8): typed reveal hits ([time, kind]) next to the pops (plain times)
            pops += [t + x for x in hits if not isinstance(x, list) and x < d - 0.1]
            typed += [[round(t + x[0], 3), x[1]] for x in hits if isinstance(x, list) and x[0] < d - 0.1]
        elif hits:
            pops += [t + x for x in hits if x < d - 0.1]
        # long card videos (Nov 23) mark only section starts with "chapter"; then headlines don't make chapters
        only_marked = any(x.get("chapter") for x in segments) and len(segments) > 12
        # "chapter": false = this segment continues the previous chapter (Dec 8: merge sections under 10 s)
        if seg.get("chapter") is not False and (seg.get("chapter") or (seg.get("headline") and not only_marked)):
            chapters.append((0.0 if i == 0 and vertical else t, seg.get("chapter") or seg["headline"]))
        if t > 0:
            cuts.append(t)
        timings.append({"start": round(t + 0.2, 2), "end": round(t + d - 0.25, 2), "text": seg["text"],
                        "text_es": seg.get("text_es", "")})
        parts.append(clip)
        t += duration(clip)
    if not vertical:
        cuts.append(t)
        outro = render_card("outro", outro_image(ep.get("outro_card", "New videos every week" if ep.get("lane") else
                                                        "New GTA 6 videos every week"), w, h,
                                                 work / "outro.png"), 4.0, work, enc, w, h)
        parts.append(outro)

    lst = work / "concat.txt"
    raw = join_clips(lst, parts, work / "joined.mp4")
    # Nov 24: one stream-copy join came out with a 120 fps time base (QC blocks it). Rare, so only then re-time to 30.
    rate = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate",
                           "-of", "csv=p=0", str(raw)], capture_output=True, text=True).stdout.strip()
    if rate not in (f"{FPS}/1", "30000/1001"):
        print(f"  joined video reports {rate} fps: re-timing to {FPS}")
        fixed = work / "joined-cfr.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-vf", f"fps={FPS}", "-c:v", "libx264", "-preset",
             "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(fixed)])
        raw = fixed
    final = out_dir / f"{name}{'-preview' if preview else ''}.mp4"
    # Music: the episode's "music" file, else the first track in assets/music/, else the original theme
    # (generated on first use). "music": "none" turns it off; "sfx": false turns sound effects off.
    from . import sound
    music = ep.get("music")
    if music == "none":
        music = None
    elif music:
        music = base / music
    else:
        # Nov 22 (owner: "better audio that connects"): a track per mood instead of one song on every video.
        # "mood" on the episode, else by format; our own generated synthwave, so no Content ID risk.
        mood = ep.get("mood") or {"news": "hype", "comparison": "tension", "ranking": "tension", "quiz": "bright",
                                  "details": "bright"}.get(ep.get("format"), "night")
        lib_dir = ROOT / "assets" / "music"
        if mood == "latino":  # Nov 24: our own dembow/reggaeton beat for the Spanish channel's Miami Latino Shorts
            music = lib_dir / "vr-latino.wav"
            if not music.exists():
                music = sound.dembow(music)
        elif mood == "night" or mood not in sound.MOODS:
            music = lib_dir / "vice-replay-theme.wav"
            if not music.exists():
                music = sound.theme(music)
        else:
            music = next((p for p in (lib_dir / f"vr-{mood}.m4a", lib_dir / f"vr-{mood}.wav") if p.exists()), None) \
                or sound.theme(lib_dir / f"vr-{mood}.wav", loops=3, seed=11, mood=mood)
        print(f"music: {Path(music).name} (mood {mood})")
    plan = {}
    if sound2:  # Dec 23 (P2 + P11): what this render's sound plan did, also saved in the render manifest
        bpm = mood_bpm(mood) if not ep.get("music") else None  # an episode's own music file: tempo unknown, bar 1
        plan = {"voice_lufs": voice_lufs(raw), "bed_offset_s": bed_offset(slug, bpm) if music else 0.0,
                "reveal_hits": [x for x in typed if x[0] >= sound.REVEAL_MIN_T] if ep.get("sfx", True) else []}
        plan["voice_gain_db"] = voice_gain(plan["voice_lufs"])
        print(f"sound plan 2: voice {plan['voice_lufs']} LUFS -> {VOICE_REF_LUFS} ({plan['voice_gain_db']:+.2f} dB), "
              f"bed from {plan['bed_offset_s']} s, {len(plan['reveal_hits'])} reveal hits")
    LAST_RENDER.clear()
    LAST_RENDER.update({"sound_plan": plan} if plan else {})
    sfx = None
    if ep.get("sfx", True):
        if sound2:
            sfx = sound.sfx_track(work / "sfx.wav", duration(raw), cuts, impacts, pops, typed=plan["reveal_hits"])
        else:
            sfx = sound.sfx_track(work / "sfx.wav", duration(raw), cuts, impacts, pops)
    mixed = work / "mixed.mp4"
    if sound2:
        mix_audio(raw, music if music and Path(music).exists() else None, sfx, mixed, ["-c:a", "aac", "-b:a", "192k"],
                  music_level=float(ep.get("music_level", 0.16)), duck_ratio=float(ep.get("music_duck", 6)),
                  voice_gain_db=plan["voice_gain_db"], music_offset=plan["bed_offset_s"], pin=_recipe2)
    else:
        mix_audio(raw, music if music and Path(music).exists() else None, sfx, mixed, ["-c:a", "aac", "-b:a", "192k"],
                  music_level=float(ep.get("music_level", 0.16)), duck_ratio=float(ep.get("music_duck", 6)), pin=_recipe2)
    # YouTube plays back at about -14 LUFS; normalize so the voice isn't quiet next to other videos
    run(["ffmpeg", "-y", "-v", "error", "-i", str(mixed), "-af", loudness_filter(_recipe2),
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", str(final)])  # index at the front: phones and in-app previews open it at once
    # segment timings, so subtitles in other languages can be lined up with the narration
    (out_dir / f"{name}.timings.json").write_text(json.dumps(timings, indent=2))
    return final, chapters, used_footage


def affiliate_block(ep):
    """Amazon links + disclosure, only when the Associates account is confirmed and the link set matches what the
    video is about (studio/affiliate.py; owner Nov 26 Phase 6 #6)."""
    from . import affiliate
    return affiliate.block(ep)


def spot_for(ep, lang="en"):
    """The series number this language's render shows: English `spot`, Spanish `spot_es` (owner Phase 10 #4: Spanish
    Shorts never borrow the English number; no `spot_es` = no badge)."""
    return ep.get("spot_es") if lang == "es" else ep.get("spot")


def with_spot(seg, n, pin=False):
    """A segment whose map cards (English and Spanish) carry the series number (studio/mapseries.py). `pin`: the
    Short has a single pin, so the pin itself shows the spot number too (no "1" next to "MAP SPOT #5")."""
    seg = dict(seg)
    for key in ("chart", "chart_es"):
        if isinstance(seg.get(key), dict) and seg[key].get("type") == "map":
            seg[key] = dict(seg[key], spot=n, spot_lang="es" if key == "chart_es" else "en")
            if pin and seg[key].get("n", 1) in (1, "1"):
                seg[key]["n"] = n
    return seg


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--short", action="store_true", help="vertical 1080x1920 YouTube Short")
    ap.add_argument("--preview", action="store_true", help="fast low-res draft")
    ap.add_argument("--voice", help=f"edge-tts voice (default {DEFAULT_VOICE})")
    ap.add_argument("--es", action="store_true", help="Spanish-voiced Shorts (free Kokoro em_alex voice, text_es; files end in -es)")
    ap.add_argument("--meta-only", action="store_true", help="Shorts: rewrite only the title/description .txt "
                    "(studio/renderdeps.py: a package change doesn't need a new render)")
    a = ap.parse_args()

    ep_path = Path(a.episode).resolve()
    ep = json.loads(ep_path.read_text())
    if ep.get("renderer") == "promo":  # Nov 29: website promos film the real site; the card renderer must never redo them
        sys.exit(f"{ep_path.name} is a website promo: render it with python -m studio.promo render {a.episode}")
    if ep.get("renderer") == "walkthrough":  # Nov 29: 16:9 site tutorials (studio/walkthrough.py), never card renders
        sys.exit(f"{ep_path.name} is a website walkthrough: render it with python -m studio.walkthrough render {a.episode}")
    if ep.get("renderer") == "nightwalk":  # Dec 24: long videos on the game's clock, drawn by studio/nightwalk.py
        sys.exit(f"{ep_path.name} is a night video: render it with python -m studio.nightwalk render {a.episode}")
    ep_disk = json.loads(ep_path.read_text())  # renderdeps fingerprints the episode as loaded (rendering adds _payoff etc.)
    base = ep_path.parent
    slug = ep.get("slug") or re.sub(r"[^a-z0-9]+", "-", ep["title"].lower()).strip("-")
    vertical = a.short
    w, h = (1080, 1920) if vertical else (1920, 1080)
    if a.preview:
        w, h = w // 2, h // 2
    enc = ENC + (["-preset", "veryfast", "-crf", "28"] if a.preview else [])
    # Channel voice (config/channel.json "voice", owner Nov 22: "use the best voice rated" = Kokoro af_heart, grade A)
    # wins over the episode's own "voice" (39 old episodes say am_michael, grade C+) unless it sets "voice_override".
    voice = a.voice or ep.get("voice_override") or channel_setting("voice") or ep.get("voice", DEFAULT_VOICE)
    rate = ep.get("rate", "+8%")

    out_dir = ROOT / "output" / slug
    if vertical:
        # "shorts": list of {"id", "title", "description", "segments"}; the legacy "short" is the main-cut Short
        shorts = ([{"id": "", "title": ep.get("short_title", ""), "description": ep.get("short_description", ""),
                    "segments": ep["short"]}] if ep.get("short") else []) + ep.get("shorts", [])
        if not shorts:
            sys.exit("No 'short' or 'shorts' in this episode.")
        if ep.get("series_id") in brand.SERIES:  # Phase 5: the recurring series badge on every card of the Short
            shorts = [dict(sh, segments=[dict(x, _series=ep["series_id"]) for x in sh["segments"]]) for sh in shorts]
        spot_n = spot_for(ep, "es" if a.es else "en")  # each channel's own series number (owner Phase 10 #4)
        if spot_n and ep.get("short"):  # numbered map series (studio/mapseries.py): badge on its map cards
            one = sum((x.get("chart") or {}).get("type") == "map" for x in shorts[0]["segments"]) == 1
            shorts[0] = dict(shorts[0], segments=[with_spot(x, spot_n, one) for x in shorts[0]["segments"]])
        if a.es:
            voice = a.voice or ep.get("voice_es") or channel_setting("voice_es") or "em_alex"
            rate = ep.get("rate_es", rate)  # Phase 4: the Spanish voice's own pace (Kokoro em_alex runs fast)
            es_shorts = []
            for k, sh in enumerate(shorts):
                es = sh.get("es") or (ep.get("short_es") if k == 0 and not sh.get("id") else None) or {}
                if not all(x.get("text_es") for x in sh["segments"]):
                    print(f"skip Spanish {sh.get('id') or 'short'}: a segment has no text_es")
                    continue
                segs = [dict(x, text=x["text_es"], headline=x.get("headline_es") or x.get("headline"), _lang="es",
                             media=x.get("media_es") or x.get("media"),  # Phase 3: Spanish-first visuals (es site demo)
                             media_start=x.get("media_start_es", x.get("media_start")))
                        for x in sh["segments"]]
                es_shorts.append(dict(sh, segments=segs, title=es.get("title") or sh.get("title"),
                                      description=es.get("description") or sh.get("description"), lang_suffix="-es"))
            shorts = es_shorts
        from . import renderdeps
        for sh in shorts:
            name = f"{slug}-short" + (f"-{sh['id']}" if sh.get("id") else "") + sh.get("lang_suffix", "")
            item_key, lang = sh.get("id") or "short", "es" if a.es else "en"
            print(f"== Short: {name}")
            if a.meta_only:
                final = out_dir / f"{name}.mp4"
                if not final.exists():
                    print(f"skip {name}: not rendered yet (meta-only needs the video)")
                    continue
                mp = renderdeps.manifest_path(final)
                used = json.loads(mp.read_text()).get("used_footage", True) if mp.exists() else True
            else:
                final, _, used = build(ep, base, slug, sh["segments"], True, a.preview, enc, w, h, voice, rate, name)
            tags = " ".join("#" + t for t in sh.get("hashtags", lanes.hashtags(ep_disk, lang) if ep_disk.get("lane") else
                                                    ["GTA6", "GTAVI", "Shorts"]))
            lines = ["TITLE", sh.get("title") or ep["title"], "", "DESCRIPTION", sh.get("description", ""), ""]
            if item_key == "short":  # Phase 5: a measurable link per Short (studio/sitelinks.py, /v/<slug>/)
                from . import sitelinks
                ln = sitelinks.line(ep_disk, lang)
                if ln and ln.split(": ", 1)[-1] not in (sh.get("description") or ""):
                    lines[4:5] = [sh.get("description", ""), "", ln]
            if used and not ep_disk.get("lane"):  # a lane video never holds Rockstar footage (lanes.problems)
                lines += ["Imágenes de GTA VI: Rockstar Games, usadas para noticias y comentario." if a.es else
                          "GTA VI footage/screenshots: Rockstar Games, used for news and commentary.", ""]
            # cross-promotion (Nov 22): every English Short points Spanish speakers to the sister channel
            lines += ["🇺🇸 Vice Replay in English: https://www.youtube.com/@ViceReplayTV-q8s" if a.es else
                      "🇪🇸 Vice Replay en Español: https://www.youtube.com/channel/UCWPnqYqYu9_CLsJ8Bk1MPgQ", ""]
            body = (sh.get("description") or "").lower()
            if not ("no afiliado" in body if a.es else "not affiliated" in body):  # Dec 20: never say it twice
                lines += [lanes.fan_line(ep_disk, lang) if ep_disk.get("lane") else
                          "Vice Replay es un canal de fans, no afiliado con Rockstar Games." if a.es else
                          "Vice Replay is a fan channel, not affiliated with Rockstar Games.", ""]
            if ep_disk.get("lane"):  # its own subscribe line (youtube_upload.with_subscribe adds "daily GTA 6" otherwise)
                lines += [lanes.subscribe_line(lang), ""]
            lines += [tags]
            (out_dir / f"{name}.txt").write_text("\n".join(lines))
            if a.meta_only:
                renderdeps.write_package(final, ep_disk, item_key, lang)
                print(f"Done (title/description only): {out_dir / (name + '.txt')}")
                continue
            fix_timestamps(final)
            if not a.preview:  # Dec 23: + the renderer's code hash and the sound/look keys it rendered with
                renderdeps.write(final, ep_disk, item_key, lang, used_footage=used,
                                 engine={"code": code_hash(), "sound": ep_disk.get("sound"),
                                         "look": ep_disk.get("look"), **LAST_RENDER})
            print(f"Done: {final}  ({fmt_ts(duration(final))})")
        return
    final, chapters, used_footage = build(ep, base, slug, ep["segments"], False, a.preview, enc, w, h, voice,
                                          rate, slug)
    out_dir = ROOT / "output" / slug
    if not vertical:
        # Thumbnails A/B/C for YouTube Studio's "Test & Compare" (studio/thumbs.py; `thumbnail.variants` test ideas)
        from . import thumbs
        thumbs.render(ep, base, out_dir)
        ch, dropped = youtube_chapters(chapters)
        for s, n in dropped:  # Dec 8: a silently dropped chapter hid the guide's key topic
            print(f"  WARNING: chapter '{n}' at {chapter_ts(s)} dropped (under 10 s after the previous one); "
                  "merge it: give the earlier segment a combined label and set \"chapter\": false here")
        desc = [ep.get("description", ep["title"]), ""]
        if len(ch) >= 3:
            desc += ["CHAPTERS"] + [f"{chapter_ts(s)} {n}" for s, n in ch] + [""]
        if used_footage and not ep.get("lane"):
            desc += ["Grand Theft Auto VI footage and screenshots: Rockstar Games, used for news and commentary.", ""]
        if ep.get("sources"):
            desc += ["SOURCES"] + ep["sources"] + [""]
        desc += affiliate_block(ep)
        if ep.get("lane"):
            desc += [lanes.subscribe_line(), "", lanes.fan_line(ep), "",
                     " ".join("#" + tg.replace(" ", "") for tg in ep.get("hashtags") or lanes.hashtags(ep))]
        else:
            desc += ["Subscribe to Vice Replay for GTA's wildest moments. On replay.", "",
                     "Vice Replay is a fan channel and is not affiliated with Rockstar Games or Take-Two Interactive.", "",
                     " ".join("#" + tg.replace(" ", "") for tg in ep.get("hashtags", ["GTA6", "GTAVI", "ViceCity"]))]
        (out_dir / "description.txt").write_text("\n".join(desc))
        (out_dir / "tags.txt").write_text(", ".join(ep.get("tags", [])))
    print(f"\nDone: {final}  ({fmt_ts(duration(final))})")


if __name__ == "__main__":
    main()
