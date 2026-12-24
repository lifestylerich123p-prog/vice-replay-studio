"""Is every line of the known narration really in the finished mix, whole and at its caption's time?

    python -m studio.stemcheck output/<slug>/<slug>-short-es.mp4             # the measurement only (a few seconds)
    python -m studio.stemcheck output/<slug>/<slug>-short-es.mp4 --director  # + the audio director's signal and Whisper
                                                                             #   rules, each cut finding confirmed or cleared
    ... --json                                                               # the whole report

Why (Dec 24): the audio director's `abrupt_cut` rule compares when Whisper hears the FIRST word of each line with its
caption. Whisper sometimes starts that word in the pause before the line, 0.2-0.4 s early, and one such line reads as
"0.3 s of narration missing". On gta6-jewelry-store-rob-how (es) it did so on the narration track ALONE (no music, no
effects, nothing cut), and a 0.5 dB level change was enough to switch the finding on or off. We made the narration, so
there is no need to guess: this check takes the render's own voice files, finds every 0.1 s of every line in the mix by
cross-correlation, and says what is missing, what moved and by how much. A finding is cleared only by that evidence; a
real cut is reported even when Whisper heard nothing wrong. Sync findings are never cleared. Planted in four real finished mixes (English and Spanish,
Dec 24): 84 of 84 cuts of 0.06-0.6 s and 71 of 72 lines moved by 0.08-0.3 s were caught (the miss: 0.08 s; the
word-timing rule starts at 0.2 s); a dropout, the voice silenced with nothing moved, was caught 36 of 36 times from 0.2 s
up, about half the time at 0.1-0.15 s. No threshold of the audio director changed (config/audio-director.json and
studio/audiodirector.py are untouched).

The voice files come from the render's work folder (output/<slug>/work_<name>/vo_NN.*); when that was tidied away the
lines are voiced again with the render's own voice (Kokoro and Piper give the same samples for the same line), into a
temporary folder. When the voicing changed since the render, the lengths differ and the result is NOT MEASURED, never a
fault and never a pass. No usable voice files, or a line that can't be found = nothing is cleared.

Report-only, like the audio director: it holds, uploads and approves nothing. An automated measurement, not a human
listen, and it says nothing about pronunciation: it proves the voice's own reading is there, not that it reads well.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
BAND = (200.0, 3400.0)  # speech band: the bed's bass and the hats stay out of the comparison
WIN, HOP = 0.1, 0.025   # comparison windows (s)
SEARCH = 1.0            # how far from its caption a line may be found (s)
ACTIVE_DB = (-12.0, -20.0)  # windows within -12 dB of the line's loudest one set its level; down to -20 dB they are
QUIET_OVER_BED = 6.0    # ... checked too, unless the music or an effect can drown them (dB, voice over the line's music,
                        # and an effect over the voice in that window)
GAIN = (0.6, 1.6)       # a window's voice level against its line's; Dec 24, 6 real mixes, 3,600 windows: 0.84-1.22
FOUND_R = 0.5           # normalised correlation that places a whole line
MOVED_R, MOVED_WIN = 0.7, 0.25  # ... and a displaced piece of one (a longer piece: 0.1 s of a vowel fits many places)
PIECE = 0.8             # ... and the piece that places a line which was cut in two (s)
GONE_S = 0.05           # this much narration gone in one place = a cut
STEP_S = 0.06           # the voice jumping this much against its captions = a cut (earlier) or an insertion (later)
SYNC_S = 0.2            # median distance from the captions that is a sync fault: later than this ...
EARLY_S = 0.1           # ... or earlier than this (the audio director's band is 0.2 s around a centre of +0.1 s, so it
                        # already fails a voice 0.1 s ahead of its captions; this check is never looser than that)
SAME_S = 0.02           # a line voiced again must be as long as the render's own (18 renders, Dec 24: within 0.006 s)
HOLE_S = 0.03           # a jump in the audio packets' timestamps = silence in players that follow them
CLEARABLE = ("abrupt_cut",)  # the word-timing finding this measurement can disprove. A sync_offset finding always
                             # stands: Dec 24 review, a mix moved 0.25 s early had been cleared on a looser limit


# ---------------------------------------------------------------- the measurement (numpy only)

def band(x, sr=SR):
    """Speech band only (zero phase, so nothing moves in time)."""
    import numpy as np
    f = np.fft.rfftfreq(len(x), 1 / sr)
    g = 1 / (1 + (BAND[0] / np.maximum(f, 1e-3)) ** 8) / (1 + (f / BAND[1]) ** 8)
    return np.fft.irfft(np.fft.rfft(np.asarray(x, dtype=np.float64)) * g, len(x))


def _cut(x, a, n):
    """x[a:a+n], with silence where it runs past either end (a line cut off by the end is still placed right)."""
    import numpy as np
    s = x[max(0, a):max(0, a + n)]
    left = min(n, max(0, -a))
    return np.pad(s, (left, n - left - len(s)))


def _place(mix, piece, at, rad=SEARCH):
    """(sample position, normalised correlation) of `piece` in `mix` within `rad` s of sample `at`."""
    import numpy as np
    a = int(at - rad * SR)
    want = int(2 * rad * SR) + len(piece)
    hay = _cut(mix, a, want)
    n = 1 << int(np.ceil(np.log2(want + len(piece))))
    c = np.fft.irfft(np.fft.rfft(hay, n) * np.conj(np.fft.rfft(piece, n)), n)[:want - len(piece) + 1]
    cs = np.r_[0.0, np.cumsum(hay ** 2)]
    energy = np.maximum(cs[len(piece):] - cs[:-len(piece)], 1e-12)
    r = c / np.sqrt(energy * ((piece ** 2).sum() + 1e-12))
    k = int(np.argmax(r))
    return a + k, float(r[k])


def line(mix, voice, caption):
    """One narration line (`voice`) against the mix, both band-passed at 48 kHz; `caption` = its start in seconds.
    lag = where the voice is minus where the caption is (a joined render runs up to ~0.03 s later per card)."""
    import numpy as np
    n, hop, cap = int(WIN * SR), int(HOP * SR), int(round(caption * SR))
    if len(voice) < n:
        voice = np.pad(voice, (0, n - len(voice)))
    pos, r = _place(mix, voice, cap)
    if r < FOUND_R:  # cut in two, a line matches nowhere as a whole: place it by its best piece, then look at the rest
        m = max(int(PIECE * SR), n)
        for k in range(0, max(1, len(voice) - m + 1), m // 2):
            p, rr = _place(mix, voice[k:k + m], cap + k)
            if rr >= MOVED_R and rr > r:
                pos, r = p - k, rr
    seg = _cut(mix, pos, len(voice))
    starts = np.arange(0, len(voice) - n + 1, hop)
    ev = np.array([(voice[k:k + n] ** 2).sum() for k in starts])
    floor = max(ev.max(), 1e-9)
    act = starts[ev > floor * 10 ** (ACTIVE_DB[0] / 10)]
    out = {"caption": round(float(caption), 3), "found": bool(r >= FOUND_R and len(act)), "r": round(r, 3),
           "windows": int(len(act)), "in_place": 0, "gone": [], "steps": [], "lag_first": None, "lag_last": None,
           "over_bed_db": None}
    if not out["found"]:
        return out
    # the voice's level in a window = its projection on the mix: music under it doesn't correlate, so it drops out
    def project(ks):
        e = np.array([(voice[k:k + n] ** 2).sum() for k in ks])
        return e, np.array([(seg[k:k + n] * voice[k:k + n]).sum() for k in ks]) / e

    e, g = project(act)
    if not (g > 0).any():
        return dict(out, found=False)
    level = float(np.median(g[g > 0]))
    near = (g >= GAIN[0] * level) & (g <= GAIN[1] * level)
    rest = [((seg[k:k + n] - gg * voice[k:k + n]) ** 2).sum() for k, gg in zip(act[near], g[near])]
    if rest:  # quieter speech counts too, where the line's own music can't blur the projection
        bed = float(np.percentile(rest, 90))
        loud = ev > floor * 10 ** (ACTIVE_DB[0] / 10)
        quiet = (ev > floor * 10 ** (ACTIVE_DB[1] / 10)) & (level ** 2 * ev > bed * 10 ** (QUIET_OVER_BED / 10))
        for j in np.flatnonzero(quiet & ~loud):  # a card's whoosh over a fading word: can't be judged there. A voice that
            k = starts[j]                        # is really gone leaves a remainder no louder than itself, so it counts
            if ((seg[k:k + n] - level * voice[k:k + n]) ** 2).sum() > level ** 2 * ev[j] * 10 ** (QUIET_OVER_BED / 10):
                quiet[j] = False
        act = starts[loud | quiet]
        e, g = project(act)
        out["windows"] = int(len(act))
    ok = (g >= GAIN[0] * level) & (g <= GAIN[1] * level)
    out["in_place"] = int(ok.sum())
    lags = []  # (window, lag in samples or None = not found anywhere near)
    m = int(MOVED_WIN * SR)
    for k, good in zip(act, ok):
        lag = pos - cap if good else None
        if not good:  # not where the rest of the line is: did it move, or is it gone?
            a = min(max(0, k - (m - n) // 2), max(0, len(voice) - m))
            p, rr = _place(mix, voice[a:a + m], pos + a)
            if rr >= MOVED_R:
                lag = p - a - cap
        lags.append([int(k), lag])
    runs = []  # stretches of the line that sit at one lag; under 3 windows (0.05 s) is noise, not a stretch
    for k, lag in lags:
        if runs and (lag is None) == (runs[-1][2] is None) and (lag is None or abs(lag - runs[-1][2]) < 0.012 * SR):
            runs[-1][1] = k
            runs[-1][3] += 1
        else:
            runs.append([k, k, lag, 1])
    solid = [x for x in runs if x[2] is not None and x[3] >= 3]
    for (a0, b0, l0, _), (a1, b1, l1, _) in zip(solid, solid[1:]):
        if abs(l1 - l0) >= STEP_S * SR:
            out["steps"].append({"t": round(float(cap + a1 + l1) / SR, 2), "s": round(float(l1 - l0) / SR, 3)})
    lost = [k for k, lag in lags if lag is None or not any(a <= k <= b for a, b, _, _ in solid)]
    spans = []
    for k in lost:
        if spans and k - spans[-1][1] <= 2 * hop:
            spans[-1][1] = k
        else:
            spans.append([k, k])
    out["gone"] = [{"t": round((pos + a) / SR, 2), "s": round((b - a) / SR + HOP, 3)} for a, b in spans]
    if solid:
        out["lag_first"], out["lag_last"] = round(solid[0][2] / SR, 3), round(solid[-1][2] / SR, 3)
    if ok.any():
        own = (g[ok] ** 2 * e[ok]).sum()
        rest = sum(((seg[k:k + n] - gg * voice[k:k + n]) ** 2).sum() for k, gg in zip(act[ok], g[ok]))
        out["over_bed_db"] = round(float(10 * np.log10(own / max(rest, 1e-12))), 1)
    return out


def tail(voice, at, total):
    """Seconds between the voice's last audible sound (30 dB under its speech) and the end of the file; negative = the
    file stops first. `voice`: the last line's samples, `at`: where it starts in the mix (s), `total`: the file (s)."""
    import numpy as np
    n = int(0.01 * SR)
    e = np.sqrt((voice[:len(voice) // n * n].reshape(-1, n).astype(np.float64) ** 2).mean(axis=1))
    speech = np.sort(e)[-max(1, len(e) // 4):].mean()
    last = np.flatnonzero(e > speech * 10 ** (-30 / 20))
    return None if not len(last) or speech <= 0 else round(total - at - (last[-1] + 1) * n / SR, 3)


def measure(mix, voices, captions):
    """All lines: `mix` (48 kHz mono samples as decoded), `voices` [samples per line], `captions` [start s per line]."""
    import numpy as np
    m = band(mix)
    lines = [dict(line(m, band(v), c), i=i) for i, (v, c) in enumerate(zip(voices, captions))]
    faults, last = [], None
    for ln in lines:
        at = f"line {ln['i'] + 1} ({ln['caption']:.1f} s)"
        if not ln["found"]:
            faults.append({"type": "missing_line", "t": ln["caption"], "s": None,
                           "evidence": f"{at}: its narration isn't in the mix within {SEARCH:.0f} s of its caption "
                                       f"(best match {ln['r']})"})
            continue
        for x in ln["gone"]:
            if x["s"] >= GONE_S:
                faults.append({"type": "abrupt_cut", "t": x["t"], "s": x["s"],
                               "evidence": f"{at}: about {x['s']:.2f} s of its narration is gone near {x['t']:.2f} s"})
        steps = list(ln["steps"])
        if last is not None and ln["lag_first"] is not None and abs(ln["lag_first"] - last) >= STEP_S:
            steps.insert(0, {"t": round(ln["caption"] + ln["lag_first"], 2), "s": round(ln["lag_first"] - last, 3)})
        for x in steps:
            what = "removed before" if x["s"] < 0 else "added before"
            faults.append({"type": "abrupt_cut" if x["s"] < 0 else "inserted_gap", "t": x["t"], "s": abs(x["s"]),
                           "evidence": f"{at}: {abs(x['s']):.2f} s {what} {x['t']:.2f} s (the voice after it sits "
                                       f"{x['s']:+.2f} s from where it was against its captions)"})
        last = ln["lag_last"] if ln["lag_last"] is not None else last
    lags = [x for ln in lines for x in (ln["lag_first"], ln["lag_last"]) if x is not None]
    mid = float(np.median(lags)) if lags else None
    if mid is not None and not -EARLY_S < mid < SYNC_S:
        faults.append({"type": "sync_offset", "t": 0.0, "s": round(abs(mid), 3),
                       "evidence": f"the narration sits {mid:+.2f} s from its captions (median of all lines)"})
    end = None
    if lines and lines[-1]["lag_last"] is not None:
        end = tail(voices[-1], lines[-1]["caption"] + lines[-1]["lag_last"], len(mix) / SR)
        if end is not None and end <= -GONE_S and not any(x["t"] >= len(mix) / SR - 0.5 for x in faults):
            faults.append({"type": "truncated_ending", "t": round(len(mix) / SR, 2), "s": -end,
                           "evidence": f"the file ends {-end:.2f} s before the last word does"})
    win, okw = sum(x["windows"] for x in lines), sum(x["in_place"] for x in lines)
    return {"intact": bool(lines) and not faults, "windows": win, "in_place": okw, "faults": faults,
            "lag_median": None if mid is None else round(mid, 3), "lag_max": max(lags, key=abs) if lags else None,
            "end_margin": None if end is None else float(end),
            "over_bed_db": min((x["over_bed_db"] for x in lines if x["over_bed_db"] is not None), default=None),
            "lines": lines}


# ---------------------------------------------------------------- the render's own voice files

def _audio(path):
    from . import audiodirector
    return audiodirector.decode(path)


def voice_files(mp4, count, work=None):
    """The narration files this render was built from (its work folder), one per line, or None."""
    mp4 = Path(mp4)
    work = Path(work) if work else mp4.parent / f"work_{mp4.stem}"
    out = []
    for i in range(count):
        hit = [p for p in sorted(work.glob(f"vo_{i:02d}.*")) if p.suffix.lower() in (".wav", ".mp3", ".m4a", ".ogg")]
        if len(hit) != 1:
            return None
        out.append(hit[0])
    return out if not list(work.glob(f"vo_{count:02d}.*")) else None  # more voices than lines: another render's folder


def segments_of(ep, item, lang):
    """The episode segments behind one Short (item "short" or a `shorts` id): [(line, own voice file or None, pad)]."""
    if item in (None, "", "short"):
        segs = ep.get("short")
    else:
        segs = next((x.get("segments") for x in ep.get("shorts", []) if x.get("id") == item), None)
    out = []
    for s in segs or []:
        say, own = (s.get("say_es") or s.get("text_es"), s.get("audio_es")) if lang == "es" else \
            (s.get("say") or s.get("text"), s.get("audio"))
        out.append((say, own, float(s.get("pad", 0.2))))  # 0.2 = a Short's default pad (make_video)
    return out


def same_reading(seconds, timings, pads):
    """Were these voice files the ones the render used? A card lasts its voice + its pad, and the render wrote each line's
    start and end down (0.2 s in, 0.25 s before the card's end), so every length must match to the rounding (0.01 s)."""
    return len(seconds) == len(timings) == len(pads) and all(
        abs(v + p - 0.45 - (t["end"] - t["start"])) <= SAME_S for v, t, p in zip(seconds, timings, pads))


def voice_again(mp4, timings, into):
    """The same lines voiced again (free local voices, same text, voice and speed = same samples), or None when it isn't
    sure what was read: the episode, the voice or the voicing code changed since the render (then the lengths differ:
    gta6-snap-gun-how-to es of Dec 20 has lines up to 0.05 s off)."""
    from . import make_video
    mp4 = Path(mp4)
    try:
        man = json.loads(mp4.with_suffix(".inputs.json").read_text())
        ep = json.loads((ROOT / "episodes" / f"{mp4.parent.name}.json").read_text())
    except (OSError, ValueError):
        return None
    lang, voice = man.get("lang") or "en", man.get("voice") or ""
    lines = segments_of(ep, man.get("item"), lang)
    shown = [t.get("text_es") if lang == "es" and t.get("text_es") else t.get("text") for t in timings]
    want = [s.get("text_es") if lang == "es" else s.get("text") for s in (ep.get("short") or [])] \
        if man.get("item") in (None, "", "short") else shown
    if len(lines) != len(timings) or want != shown or not all(x for x, _, _ in lines):
        return None  # the episode was edited since this render
    if not (voice.startswith("piper:") or re.fullmatch(r"[a-z]{2}_[a-z]+", voice)):
        return None  # a recorded or paid voice is never voiced again
    rate = ep.get("rate", "+8%")
    rate = ep.get("rate_es", rate) if lang == "es" else rate
    out = []
    for i, (text, own, _) in enumerate(lines):
        if own and (ROOT / own).exists():
            out.append(ROOT / own)
        else:
            out.append(make_video.tts(text, voice, rate, Path(into) / f"vo_{i:02d}"))
    return out if same_reading([len(_audio(p)) / SR for p in out], timings, [p for _, _, p in lines]) else None


def timestamp_holes(mp4):
    """[(time, seconds)] where the audio packets' own timestamps jump: a player that follows them plays silence there.
    The samples themselves are all present (the measurement above reads them back to back)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                        "packet=pts_time,duration_time", "-of", "csv=p=0", str(mp4)], capture_output=True, text=True)
    rows = []
    for ln in r.stdout.splitlines():
        try:
            rows.append(tuple(float(x) for x in ln.split(",")[:2]))
        except ValueError:
            continue
    out = []
    for (t0, d0), (t1, _) in zip(rows, rows[1:]):
        d0 = min(d0, 1024 / SR) if d0 else 1024 / SR  # the packet before a jump reports the jump as its duration
        if t1 - t0 - d0 >= HOLE_S:
            out.append((round(t0 + d0, 2), round(t1 - t0 - d0, 3)))
    return out


def check(mp4, work=None, again=True):
    """The whole measurement on one finished Short. {"available": False, "why": ...} when there's nothing to compare
    with: that is never a pass and never clears anything."""
    mp4 = Path(mp4)
    out = {"file": str(mp4), "available": False, "intact": False, "faults": [], "notes": []}
    try:
        timings = json.loads(mp4.with_suffix(".timings.json").read_text())
    except (OSError, ValueError):
        return dict(out, why="no .timings.json next to the video")
    if not isinstance(timings, list) or not timings:
        return dict(out, why="this render's timings have no narration lines")
    mix = _audio(mp4)
    with tempfile.TemporaryDirectory() as td:
        files, source = voice_files(mp4, len(timings), work), "render work folder"
        if files is None and again:
            files, source = voice_again(mp4, timings, td), "voiced again (same text, voice and speed)"
        if files is None:
            return dict(out, why="no voice files: the work folder is gone and the lines can't be voiced again for sure")
        out.update(measure(mix, [_audio(p) for p in files], [t["start"] for t in timings]), available=True,
                   voice_files=source)
    if out["end_margin"] is not None and -GONE_S < out["end_margin"] < 0:
        out["notes"].append(f"the file ends {-out['end_margin'] * 1000:.0f} ms before the last word fades out")
    for t, s in timestamp_holes(mp4):
        inside = any(x["start"] <= t <= x["end"] for x in timings)
        out["notes"].append(f"audio timestamps jump {s * 1000:.0f} ms at {t:.2f} s" +
                            (" inside a narration line" if inside else "") + ": silence there in players that follow them")
    return out


# ---------------------------------------------------------------- against the audio director's findings

def reconcile(findings, rep, tail_missing=None):
    """(findings that stand, findings cleared with the reason). A word-timing cut finding is cleared only when
    the voice files were found whole and in place; a "truncated ending" only when, on top of that, Whisper heard every
    last word (`tail_missing` 0) and the file outlasts the voice. What the measurement found itself is added as
    critical. Every other finding stands."""
    keep, cleared = [], []
    whole = bool(rep.get("available") and rep.get("intact"))
    for f in findings:
        if whole and f["type"] == "truncated_ending" and tail_missing == 0 and (rep.get("end_margin") or -1) >= 0:
            cleared.append(dict(f, cleared=f"voice files: the last word is whole and ends {rep['end_margin']:.2f} s before "
                                           "the file does (what is still sounding at the end is not a cut word)"))
        elif whole and f["type"] in CLEARABLE:
            cleared.append(dict(f, cleared=f"voice files: {rep['in_place']} of {rep['windows']} narration windows are in "
                                           f"place, no jump of {STEP_S:.2f} s or more between lines (largest distance "
                                           f"from the captions {rep['lag_max']:+.2f} s): Whisper's word timing, not a cut"))
        else:
            keep.append(f)
    for x in rep.get("faults", []) if rep.get("available") else []:
        end = x["t"] + (x["s"] or 0)
        keep.append({"type": x["type"], "start": x["t"], "end": round(end, 2), "severity": "critical",
                     "evidence": "voice files: " + x["evidence"]})
    return keep, cleared


def director(mp4, rep):
    """The audio director's own rules on this one file (its signal measures, Whisper words and frozen thresholds; the
    speaker and Audiobox checks need its separate environment and are reported as not run), then reconcile()."""
    from faster_whisper import WhisperModel
    from . import audiodirector as ad
    mp4 = Path(mp4)
    lang = "es" if mp4.stem.endswith("-es") else "en"
    segs = ad.script_segments(json.loads(mp4.with_suffix(".timings.json").read_text()), lang)
    x = ad.decode(mp4)
    model = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
    r = {"lang": lang, "expected_voice": ad.render_voice(mp4, lang), "reference_voice_id": ad.VOICE[lang],
         "signal": ad.signal_measures(x, segs), "speech": ad.speech_measures(x, segs, lang, model),
         "speaker": {"lines": []}, "aesthetics": {}}
    verdict, found = ad.decide(r, ad.config()["thresholds"])
    keep, cleared = reconcile(found, rep, r["speech"]["tail_missing"])
    after = "FAIL" if any(f["severity"] == "critical" for f in keep) else "HOLD" if keep else "PASS"
    return {"verdict_by_words": verdict, "verdict": after, "findings": keep, "cleared": cleared,
            "not_run": ["speaker check (Resemblyzer)", "Audiobox quality score"],
            "note": "automated assessment, not a human listen"}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.stemcheck", description=__doc__.split("\n\n")[0])
    ap.add_argument("video")
    ap.add_argument("--work", help="folder with the render's vo_NN voice files (default: its work folder)")
    ap.add_argument("--director", action="store_true", help="also run the audio director's rules (Whisper, ~30 s)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.video).exists():
        sys.exit(f"no such file: {a.video}")
    rep = check(a.video, a.work)
    if a.director:
        rep["director"] = director(a.video, rep)
    if a.json:
        print(json.dumps(rep, ensure_ascii=False, indent=1))
        return rep
    if not rep["available"]:
        print(f"NOT MEASURED: {rep['why']}")
    else:
        print(f"{'WHOLE' if rep['intact'] else 'FAULT'}: {rep['in_place']}/{rep['windows']} narration windows in place in "
              f"{len(rep['lines'])} lines, voice {rep['lag_median']:+.2f} s from the captions (largest {rep['lag_max']}), "
              f"at least {rep['over_bed_db']} dB over the music; voice files: {rep['voice_files']}")
        for x in rep["faults"]:
            print(f"  FAULT {x['type']} at {x['t']:.2f} s: {x['evidence']}")
        for x in rep["notes"]:
            print(f"  note: {x}")
    d = rep.get("director")
    if d:
        print(f"audio director: {d['verdict_by_words']} by its word timing -> {d['verdict']} with the voice files")
        for f in d["findings"]:
            print(f"  {f['severity']} {f['type']} at {f['start']:.2f} s: {f['evidence']}")
        for f in d["cleared"]:
            print(f"  cleared {f['type']} at {f['start']:.2f} s: {f['cleared']}")
    return rep


if __name__ == "__main__":
    main()
