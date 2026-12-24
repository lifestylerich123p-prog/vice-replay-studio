"""Watchability check of a finished render (Dec 23 fun-to-watch review, P7): REPORT-ONLY, it never blocks anything.

    python -m studio.rendercheck output/<slug>/<slug>-short.mp4                 # prints the numbers + warnings
    python -m studio.rendercheck output/<slug>/<slug>-short-es.mp4 --json       # the whole report as JSON
    python -m studio.rendercheck <mp4> --episode episodes/<slug>.json           # episode keys from that file
    python -m studio.rendercheck <mp4> --out <dir>                              # write the report elsewhere
    python -m studio.rendercheck <mp4> --no-save                                # print only

studio.ship runs it on every render it makes (English and Spanish) and saves <video stem>.watch.json next to the video.
What it measures (ffmpeg, nice -n 10, all local, $0):
- motion per card: median frame difference (tblend + signalstats at 270x480) inside each card's time window, from the
  render's <video>.timings.json when present;
- still opening: freezedetect n=-40dB d=1.5 in the first 8 s (QC's -60 dB freeze check in studio/vice/qc.py stays
  exactly as it is; it misses these near-still map openers). Target: no still stretch of 1.5 s+ starting in the
  first ~4 s;
- visible cuts: a card cut counts when a scene change (scene > 0.25) lands within 0.35 s of it;
- dead air: share of digitally silent 50 ms frames (< -50 dBFS) and the longest silent run;
- bed audibility: voice over the floor in dB (p90 minus p10 of the 50 ms frame levels; English music-on mixes measured
  ~15-17 dB, Spanish ~22 dB on Dec 23: its bed sits further under the voice);
- the longest stretch without a visible picture change;
- the renderer code hash and the "sound"/"look" keys the render was made with (from the render's .inputs.json
  "engine" record when present; a render made before that record existed (any render before Dec 23) reports the engine
  as UNKNOWN, code None, with today's code hash only as "current_code" for diagnosis), so experiment readouts can drop
  or flag pairs that straddle an engine change and never count a pre-change render as a new-engine one.

The numbers are proxies validated on a handful of renders (Dec 23: jewelry-store 3/6 visible cuts; music-off renders
~15-16.5% silent frames, music-on 0.3-1.1%). They are printed as information: no gate, QC rule or upload reads them,
and any blocking use needs the owner.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NICE = ["nice", "-n", "10"]
SCENE = 0.25          # scene score that counts as a visible picture change
CUT_WINDOW = 0.35     # seconds around a card cut in which that change must land
CARD_LEAD = 0.2       # a card starts this long before its narration (make_video timings)
FREEZE_DB, FREEZE_D = "-40dB", 1.5
OPENING = 8.0         # seconds scanned for a still opening
OPENING_WARN = 4.0    # a still stretch starting before this is a still opening
SILENT_DBFS = -50.0
FRAME = 0.05          # 50 ms audio frames
# warning thresholds (information only)
WARN_SILENT_PCT = 5.0       # music-on renders measured 0.3-1.1 %, music-off 15-16.5 %
WARN_VISIBLE = 0.75         # share of card cuts that read as a change (good renders 7/7, weak ones 2/5-4/6)
WARN_FLOOR_DB = 20.0        # voice over floor (p90-p10): English music-on ~15-17 dB, Spanish ~22 dB (bed barely shows)
WARN_SAME_PICTURE = 6.0     # seconds without a visible picture change
TIMEOUT = 900


def _run(args, binary=False):
    r = subprocess.run(NICE + args, capture_output=True, timeout=TIMEOUT, **({} if binary else {"text": True}))
    return r


def probe(path):
    r = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
              "-of", "json", str(path)])
    d = json.loads(r.stdout or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    num, _, den = str(v.get("r_frame_rate", "30/1")).partition("/")
    try:
        fps = float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        fps = 30.0
    return {"duration": float(d.get("format", {}).get("duration") or 0), "width": v.get("width"),
            "height": v.get("height"), "fps": round(fps, 3),
            "audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def parse_frames(text):
    """[(pts_time, scene_score, yavg)] from ffmpeg metadata=print lines (one decode gives both values per frame)."""
    rows, cur = {}, None
    for line in text.splitlines():
        m = re.search(r"pts_time:\s*(-?[\d.]+)", line)
        if m:
            cur = round(float(m.group(1)), 4)
            rows.setdefault(cur, [None, None])
            continue
        if cur is None:
            continue
        m = re.search(r"lavfi\.scene_score=([\d.]+)", line)
        if m:
            rows[cur][0] = float(m.group(1))
        m = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", line)
        if m:
            rows[cur][1] = float(m.group(1))
    return [(t, s, y) for t, (s, y) in sorted(rows.items())]


def video_frames(path):
    vf = ("scale=270:480,format=yuv420p,select='gte(scene\\,0)',metadata=print:key=lavfi.scene_score,"
          "format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG")
    r = _run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "info", "-i", str(path), "-an", "-vf", vf, "-f", "null", "-"])
    return parse_frames(r.stderr)


def parse_freezes(text, window=OPENING):
    starts = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", text)]
    ends = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", text)]
    return [(round(a, 2), round(ends[i] if i < len(ends) else window, 2)) for i, a in enumerate(starts)]


def opening_freezes(path):
    r = _run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "info", "-t", str(OPENING), "-i", str(path), "-an",
              "-vf", f"freezedetect=n={FREEZE_DB}:d={FREEZE_D}", "-f", "null", "-"])
    return parse_freezes(r.stderr)


def audio_samples(path, sr=16000):
    import numpy as np
    r = _run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le",
              "-"], binary=True)
    return np.frombuffer(r.stdout, dtype=np.float32), sr


def _db(x):
    import numpy as np
    return float(20 * np.log10(np.sqrt(np.mean(np.square(x))) + 1e-9)) if len(x) else None


def audio_report(x, sr, timings=None):
    """Dead air + bed audibility from 50 ms frames. voiced_minus_floor_db = p90 minus p10 of the frame levels (voice
    peaks over the floor between lines; Dec 23: English music-on mixes ~15-17 dB, Spanish ~22 dB, music-off ~50 dB
    because the floor is digital silence). The timings windows (median level while a line plays vs the short pauses
    between lines) are kept as diagnostics only: the pauses are often under 0.1 s and catch the cut's swell."""
    import numpy as np
    n = int(sr * FRAME)
    if len(x) < n:
        return {"silent_pct": None, "longest_dead_air_s": None, "voiced_minus_floor_db": None, "floor_dbfs": None}
    fr = x[: len(x) // n * n].reshape(-1, n)
    e = 20 * np.log10(np.sqrt(np.mean(np.square(fr), axis=1)) + 1e-9)
    silent = e < SILENT_DBFS
    run = best = 0
    for s in silent:
        run = run + 1 if s else 0
        best = max(best, run)
    p10, p90 = (float(v) for v in np.percentile(e, [10, 90]))
    out = {"silent_pct": round(100 * float(silent.mean()), 1), "longest_dead_air_s": round(best * FRAME, 2),
           "voiced_minus_floor_db": round(p90 - p10, 1), "floor_dbfs": round(p10, 1), "voice_peak_dbfs": round(p90, 1)}
    voice, gaps = [], []
    for a, b in zip(timings or [], (timings or [])[1:] + [None]):
        voice.append(_db(x[int(a["start"] * sr):int(a["end"] * sr)]))
        if b is not None:  # the pause after a line, before the next card's cut (clear of the swell on the cut)
            s, t = a["end"] + 0.12, b["start"] - 0.25
            if t - s > 0.05:
                gaps.append(_db(x[int(s * sr):int(t * sr)]))
    voice, gaps = [v for v in voice if v is not None], [g for g in gaps if g is not None]
    if voice:
        out["line_window_dbfs"] = round(statistics.median(voice), 1)
    if gaps:
        out["pause_window_dbfs"] = round(statistics.median(gaps), 1)
    return out


def cut_times(timings):
    return [round(t["start"] - CARD_LEAD, 2) for t in (timings or [])[1:]]


def visible_cuts(cuts, scenes, window=CUT_WINDOW):
    return [c for c in cuts if any(abs(c - s) < window for s in scenes)]


def segment_motion(frames, timings):
    out = []
    for t in timings or []:
        ys = [y for ts, _, y in frames if y is not None and t["start"] - CARD_LEAD <= ts < t["end"]]
        out.append(round(statistics.median(ys), 2) if ys else None)
    return out


def longest_same_picture(scenes, duration):
    marks = [0.0] + sorted(scenes) + [duration]
    return round(max(b - a for a, b in zip(marks, marks[1:])), 2) if duration else None


def _load(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return None


def _episode_for(video, episode=None):
    if episode:
        return _load(episode)
    slug = Path(video).resolve().parent.name
    return _load(ROOT / "episodes" / f"{slug}.json")


def engine_record(video, ep=None):
    """The renderer code hash + sound/look the render was made with: the .inputs.json 'engine' record (written by
    make_video since Dec 23). Without it the engine is unknown (code None, code_source 'unknown'; Dec 24 review: the
    current code would make a pre-change render look like a new-engine one); today's hash is kept as 'current_code'
    and sound/look are the episode's keys now, not necessarily the render's."""
    man = _load(Path(video).with_suffix(".inputs.json")) or {}
    eng = man.get("engine") if isinstance(man.get("engine"), dict) else None
    if eng and eng.get("code"):
        return {"code": eng["code"], "code_source": "manifest", "sound": eng.get("sound"), "look": eng.get("look")}
    try:
        from . import make_video
        code = make_video.code_hash()
    except Exception as e:  # noqa: BLE001 - report-only: a missing renderer never stops the check
        code = f"unavailable ({type(e).__name__})"
    return {"code": None, "code_source": "unknown", "current_code": code, "sound": (ep or {}).get("sound"),
            "look": (ep or {}).get("look")}


def warnings(r):
    w = []
    st = r["static_opening"]
    if st.get("first_still"):
        a, b = st["first_still"]
        w.append(f"still opening: near-still from {a:.1f} s to {b:.1f} s (target: no still stretch >= {FREEZE_D} s at "
                 f"{FREEZE_DB} in the first ~{OPENING_WARN:.0f} s; move the opener or open on the payoff picture)")
    c = r["cuts"]
    if c["n"] and c["visible"] / c["n"] < WARN_VISIBLE:
        w.append(f"weak cuts: only {c['visible']}/{c['n']} card cuts read as a visible picture change")
    a = r["audio"]
    if a.get("silent_pct") is not None and a["silent_pct"] > WARN_SILENT_PCT:
        w.append(f"dead air: {a['silent_pct']}% of 50 ms frames are digitally silent (longest {a['longest_dead_air_s']} s;"
                 f" music-on renders measure ~0.3-1.1%)")
    if a.get("voiced_minus_floor_db") is not None and a["voiced_minus_floor_db"] > WARN_FLOOR_DB \
            and (a.get("floor_dbfs") or 0) > SILENT_DBFS:
        w.append(f"quiet bed: voice {a['voiced_minus_floor_db']} dB over the floor (English music-on mixes ~15-17 dB)")
    if r.get("longest_same_picture_s") and r["longest_same_picture_s"] >= WARN_SAME_PICTURE:
        w.append(f"same picture for {r['longest_same_picture_s']} s without a visible change")
    if not r.get("has_audio"):
        w.append("no audio stream")
    return w


def check(video, episode=None, save=True, out_dir=None):
    """Measure one render; returns the report dict (and writes <stem>.watch.json unless save=False)."""
    video = Path(video)
    info = probe(video)
    timings = _load(video.with_suffix(".timings.json"))
    timings = timings if isinstance(timings, list) and all(isinstance(t, dict) and "start" in t for t in timings) \
        else None
    frames = video_frames(video)
    scenes = [round(t, 2) for t, s, _ in frames if s is not None and s > SCENE and t > 0.05]
    ys = [y for _, _, y in frames if y is not None]
    cuts = cut_times(timings)
    vis = visible_cuts(cuts, scenes)
    motion = segment_motion(frames, timings)
    still = opening_freezes(video)
    first = next(([a, b] for a, b in still if a < OPENING_WARN and b - a >= FREEZE_D), None)
    ep = _episode_for(video, episode)
    rep = {
        "file": video.name, "checked": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "tool": "studio.rendercheck 1 (report-only)",
        "duration": round(info["duration"], 2), "size": f"{info['width']}x{info['height']}", "fps": info["fps"],
        "has_audio": info["audio"],
        "engine": engine_record(video, ep),
        "episode": {k: (ep or {}).get(k) for k in ("sound", "look", "music", "sfx", "mood", "structure", "device",
                                                    "recipe")} if ep else None,
        "timings": bool(timings),
        "motion": {"median": round(statistics.median(ys), 3) if ys else None, "per_card": motion,
                   "hook": motion[0] if motion else None,
                   "rest_median": (round(statistics.median([m for m in motion[1:] if m is not None]), 2)
                                   if len([m for m in motion[1:] if m is not None]) else None)},
        "static_opening": {"stretches": [list(s) for s in still], "first_still": first},
        "cuts": {"n": len(cuts), "visible": len(vis), "at": cuts, "visible_at": vis, "scene_changes": scenes},
        "longest_same_picture_s": longest_same_picture(scenes, info["duration"]),
        "thresholds": {"scene": SCENE, "cut_window_s": CUT_WINDOW, "freeze": f"{FREEZE_DB} d={FREEZE_D}",
                       "silent_dbfs": SILENT_DBFS},
    }
    if info["audio"]:
        x, sr = audio_samples(video)
        rep["audio"] = audio_report(x, sr, timings)
    else:
        rep["audio"] = {}
    rep["warnings"] = warnings(rep)
    if save:
        dest = Path(out_dir) / f"{video.stem}.watch.json" if out_dir else video.with_suffix(".watch.json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
        rep["_saved"] = str(dest)
    return rep


def summary(rep):
    c, a, m, e = rep["cuts"], rep.get("audio") or {}, rep["motion"], rep["engine"]
    lines = [f"{rep['file']}  {rep['duration']:.1f} s {rep['size']}  (report-only)",
             f"  cuts visible {c['visible']}/{c['n']}" + ("" if rep["timings"] else " (no timings.json: cuts unknown)")
             + f"; longest same picture {rep['longest_same_picture_s']} s; motion median {m['median']}, hook "
             f"{m['hook']} vs rest {m['rest_median']}",
             f"  still opening: {rep['static_opening']['first_still'] or 'none'} (all {FREEZE_DB} stretches in "
             f"{OPENING:.0f} s: {rep['static_opening']['stretches'] or 'none'})",
             f"  audio: {a.get('silent_pct')}% silent frames, longest {a.get('longest_dead_air_s')} s; voice over floor "
             f"{a.get('voiced_minus_floor_db')} dB (p90-p10; floor {a.get('floor_dbfs')} dBFS)",
             (f"  engine {str(e['code'])[:12]} ({e['code_source']}), sound {e.get('sound')}, look {e.get('look')}"
              if e.get("code") else
              f"  engine unknown (render predates the engine record); episode keys now: sound {e.get('sound')}, "
              f"look {e.get('look')}")]
    lines += [f"  ! {w}" for w in rep["warnings"]] or ["  no warnings"]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.rendercheck", description=__doc__.split("\n\n")[0])
    ap.add_argument("video")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--episode")
    ap.add_argument("--out", help="write <stem>.watch.json into this folder instead of next to the video")
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.video).exists():
        print(f"not found: {a.video}", file=sys.stderr)
        return 2
    rep = check(a.video, a.episode, save=not a.no_save, out_dir=a.out)
    print(json.dumps(rep, indent=1, ensure_ascii=False) if a.json else summary(rep))
    return 0


if __name__ == "__main__":
    sys.exit(main())
