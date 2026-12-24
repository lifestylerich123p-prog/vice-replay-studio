"""Long guide videos that run on the game's own clock ("renderer": "nightwalk"; owner Dec 24: test nights).

    python -m studio.nightwalk plan   episodes/<slug>.json              # voice + timeline only: every line, its time and game time
    python -m studio.nightwalk shots  episodes/<slug>.json [--at 12,60] # stills to look at before a full render
    python -m studio.nightwalk render episodes/<slug>.json              # the video, thumbnail, description, timings

One game minute is six real seconds (two guides read directly; the episode's own claims carry the evidence), so a line
with "at": "1:30 AM" is spoken exactly when a viewer who pressed play at "start" sees 1:30 AM in their own game. Lines
that would still be talking when the next clock time comes stop the plan with an error: the clock is never bent.

Everything on screen is drawn by our own code (tools/night/*.js: canvas scenes, no game footage, no AI images) plus
Rockstar's official map and, when a line names one in "media", an official screenshot; both go through the rights gate
like any other episode ("media" on the segment). Voice: the channel's free Kokoro narrator. Music and sound effects:
our own generated tracks and numpy synthesis. $0, nothing here uploads or books anything; publishing goes through
studio.longform + studio.approvals like every long video.

Episode keys on top of the usual ones (title, sources, claims, segments[].text, thumbnail, description...):
  night: {"n": 1, "start": "12:00 AM", "steps": [{"time": "1:30", "at": "1:30 AM", "name": "The boat", "do": "..."}],
          "map": {"at": "Little Hardin Island", "dx": 0, "dy": 0, "w": 0.45}, "outro": 3.0}
  segments[]: text (captions + voice), say (voice only), at (game time) or gap (seconds after the last line, 0.7),
          scene, opts, cam [x, y, zoom], move (camera glides from the last shot), band, sub, step, list, inset, note, big,
          chapter, amb (sea|wind|city|room|under|fog|engine|none), music (tension|night|bright|none), fx [[name, offset s]],
          ambAt (when the ambience changes, if not with the line). A cue in fx, opts or ambAt can be "@word": when it is said,
          media (official picture shown by a "photo" scene), hold (extra seconds after the line), credit
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools" / "night"
SCENES = ("scenes.js", "beach.js", "road.js")                         # the drawings; tools/night/scene.html loads the same files
FPS, SEC, SR, PARTS = 30, 6.0, 48000, 4          # SEC: real seconds per game minute
MAP_FILE = "media/official/leonida-map-poster.jpg"
AMBS = ("sea", "wind", "city", "room", "under", "fog", "engine", "none")
CREDIT = {"map": "Map: Rockstar Games' official map of Leonida", "photo": "Official screenshot: Rockstar Games"}


def minutes(clock):
    """'1:30 AM' -> minutes since midnight."""
    m = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*([AP]M)\s*", str(clock), re.I)
    if not m or not 1 <= int(m.group(1)) <= 12 or int(m.group(2)) > 59:
        raise ValueError(f"not a clock time: {clock!r} (write it like '1:30 AM')")
    return int(m.group(1)) % 12 * 60 + int(m.group(2)) + (720 if m.group(3).upper() == "PM" else 0)


def after(clock, start):
    """Minutes since midnight of `clock`, on the night that began at `start` (minutes): 12:10 AM after 10 PM = 1450."""
    m = minutes(clock)
    return m + 1440 if m < start else m


def clock_text(m):
    m = int(m) % 1440
    return f"{m // 60 % 12 or 12}:{m % 60:02d} {'AM' if m < 720 else 'PM'}"


def problems(ep):
    """What would make the episode unusable, before any voice or frame is made."""
    out, n = [], ep.get("night") or {}
    scenes = set(re.findall(r"^S\.(\w+) =", "".join((TOOLS / f).read_text() for f in SCENES), re.M))
    if ep.get("renderer") != "nightwalk":
        out.append('"renderer" is not "nightwalk"')
    if not n.get("steps") or not n.get("start"):
        out.append('"night" needs "start" and "steps"')
    segs = ep.get("segments") or []
    if not any(s.get("at") for s in segs):
        out.append("no segment has an \"at\" clock time")
    for i, s in enumerate(segs):
        where = f"segment {i + 1}"
        if not (s.get("text") or "").strip():
            out.append(f"{where}: no text")
        if s.get("scene") not in scenes:
            out.append(f"{where}: unknown scene {s.get('scene')!r} (have {', '.join(sorted(scenes))})")
        if s.get("amb", "none") not in AMBS:
            out.append(f"{where}: unknown amb {s.get('amb')!r}")
        media = str(s.get("media") or "")
        if s.get("scene") == "photo" and "media/official/" not in media:
            out.append(f"{where}: a photo scene names its official picture in \"media\"")
        if (s.get("scene") == "map" or s.get("inset")) and MAP_FILE not in media and s.get("scene") != "photo":
            out.append(f"{where}: shows the official map, so \"media\" must be ../{MAP_FILE} (rights gate)")
        for f in s.get("fx") or []:
            if f[0] not in FX:
                out.append(f"{where}: unknown fx {f[0]!r} (have {', '.join(FX)})")
        if s.get("at"):
            try:
                minutes(s["at"])
            except ValueError as e:
                out.append(f"{where}: {e}")
    return out


def script_check(ep):
    """(blockers, advice) before any frame is drawn: the claims ledger and the script checks the long-form gate will
    run later (studio.preflight only looks at Shorts)."""
    from . import sources
    from .vice import factcheck, viewcheck
    if len(ep.get("sources") or []) < 2 or not ep.get("claims"):
        return ["needs 2+ sources and a claims ledger"], []
    sv = sources.evaluate(ep)
    vb, vw = viewcheck.check(ep)
    # Dec 24: "your engine dies" + a missing claim_status only stopped at studio.vice publish, after the whole render
    fb = [f"{x['where']}: {x['text'][:90]} ({x['fix'][:90]})" for x in factcheck.check_episode(ep) if x["level"] == "fail"]
    return (["claims: " + b for b in sv["blockers"]] + ["QA: " + b for b in vb] + ["facts: " + b for b in fb],
            ["claims: " + a for a in sv["advice"][:8]] + vw)


# ---------- voice + timeline ----------

def misread(say):
    """Letters spelled with spaces around an A ("G T A", "four A M"): the voice reads that lone A as the article "uh"
    (Dec 24, night 1). Joined ("GTA", "4 AM") it is spelled out correctly."""
    return re.findall(r"\b(?:[A-Z] )+A\b|\bA(?: [A-Z]\b)+", say)


def voice(ep, work, draft=False):
    """[(wav, seconds, word times)] per segment: the channel's narrator, cached by its exact words. `draft`: a line that
    was never spoken gets an estimated length instead (about 7 s of computing per new line), to time a script quickly."""
    bad = [f"line {i + 1} says '{m}': write it without spaces, the voice reads the lone A as 'uh'"
           for i, s in enumerate(ep["segments"]) for m in misread(s.get("say") or s["text"])]
    if bad:
        raise ValueError("; ".join(bad))
    import soundfile as sf
    from . import make_video as mv
    d = work / "voice"
    d.mkdir(parents=True, exist_ok=True)
    name, speed, out = mv.channel_setting("voice", "af_heart"), float((ep.get("night") or {}).get("speed", 0.97)), []
    for s in ep["segments"]:
        say = s.get("say") or s["text"]
        key = hashlib.sha256(f"{name}|{speed}|{say}".encode()).hexdigest()[:20]
        wav, side = d / f"{key}.wav", d / f"{key}-{hashlib.sha256(s['text'].encode()).hexdigest()[:8]}.json"
        if draft and not wav.exists():
            # fitted on 208 recorded lines of the first three nights (Dec 24; the first guess ran 30% long, so clock
            # times set from it left silences of 13-22 s)
            out.append((None, max(0.4, -0.18 + 0.0563 * len(say) + 0.0924 * len(re.findall(r"[.!?,]", say))), None))
            continue
        if not wav.exists():
            mv.kokoro_tts(say, name, speed, wav)
        if not side.exists():
            side.write_text(json.dumps(mv.word_times(s["text"], wav, "en")))
        x = sf.info(str(wav))
        out.append((wav, x.frames / x.samplerate, json.loads(side.read_text())))
    return out


def timeline(ep, durs):
    """The whole video's times from the voice lengths. Returns {segs, clock, steps, total}; raises ValueError when a
    line would still be talking at a later line's clock time."""
    n, segs = ep["night"], ep["segments"]
    m0 = minutes(n["start"])
    first = next(i for i, s in enumerate(segs) if s.get("at"))
    if after(segs[first]["at"], m0) != m0:
        raise ValueError(f"the first clock line must be at the start time {n['start']}")
    t, t_clock, rows, bad = float(n.get("lead", 0.5)), None, [], []
    for i, (s, d) in enumerate(zip(segs, durs)):
        v0 = t + (0 if i == 0 else float(s.get("gap", 0.7)))
        if s.get("at"):
            if t_clock is None:
                t_clock = v0
            else:
                want = t_clock + (after(s["at"], m0) - m0) * SEC
                if want < v0 - 1e-6:
                    bad.append(f"line {i + 1} is due at {s['at']} but the lines before it end {v0 - want:.1f} s too late")
                v0 = max(want, v0)
        rows.append({"v0": v0, "v1": v0 + d})
        t = v0 + d + float(s.get("hold", 0))
    if bad:
        raise ValueError("; ".join(bad))
    total = t + float(n.get("outro", 3.0))
    for i, r in enumerate(rows):
        r["t0"] = 0.0 if i == 0 else round(r["v0"] - (0.05 if segs[i].get("at") else 0.35), 3)
        r["t1"] = total
        if i:
            rows[i - 1]["t1"] = r["t0"]
    steps = [dict(x, m=after(x["at"], m0) if x.get("at") else None) for x in n["steps"]]
    return {"segs": rows, "clock": {"t0": t_clock, "m0": m0, "sec": SEC}, "steps": steps, "total": round(total, 3)}


def game_time(tl, t):
    c = tl["clock"]
    return clock_text(c["m0"] + (t - c["t0"]) / c["sec"]) if t >= c["t0"] - 1e-6 else "before the clock"


ABBR = ("St.", "Mt.", "Dr.", "Mr.", "Mrs.", "Ms.", "vs.")


def groups(text, times, start, end, most=7):
    """Caption groups [{a, b, w: [[word, time], ...]}]: up to `most` words, split at punctuation."""
    words = text.split()
    if not times or len(times) != len(words):
        w = [len(x) + 2 for x in words]
        times, acc = [], 0.0
        for x in w:
            times.append((acc, acc + (end - start) * x / sum(w)))
            acc = times[-1][1]
    out, cur = [], []
    for i, (w, (a, b)) in enumerate(zip(words, times)):
        cur.append((w, start + a, start + b))
        nxt = (words[i + 1:] or [""])[0]
        if w == "Mount" or re.match(r"(AM|PM)\b", nxt):      # "Mount Gordo" and "10 PM" stay on one caption
            continue
        if len(cur) < most + 2 and (re.match(r"[A-Z][a-z]+$", w) and re.match(r"[A-Z][a-z]", nxt)
                                    or w == "and" and re.match(r"\d", nxt) and re.search(r"\d$", cur[-2][0] if len(cur) > 1 else "")
                                    or re.search(r"\d$", w) and nxt == "and" and re.match(r"\d", (words[i + 2:] or [""])[0])):
            continue                                        # so do a two-word name ("Florida Man") and "between 10 and 2"
        if len(cur) >= most or (re.search(r"[.!?;:]$", w) and w not in ABBR) or (re.search(r",$", w) and len(cur) >= 4):
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    for i in range(len(out) - 1, 0, -1):                     # no lone last word ("until | 4."): it joins the group before it
        if len(out[i]) == 1 and not re.search(r"[.!?;:]$", out[i - 1][-1][0]):
            out[i - 1] += out.pop(i)
    res = [{"a": round(g[0][1] - .05, 3), "b": round(g[-1][2] + .35, 3), "w": [[w, round(a, 3)] for w, a, _ in g]} for g in out]
    for x, y in zip(res, res[1:]):
        x["b"] = min(x["b"], y["a"])
    return res


def map_crop(n, work):
    """(jpg, pin) a sharp crop of Rockstar's official map around the night's place; pin = its 0-1 position in the crop."""
    from . import mappins
    m = n["map"]
    out = work / "map.jpg"
    x, y = mappins.where(m["at"])
    x, y = x + float(m.get("dx", 0)), y + float(m.get("dy", 0))
    key = work / "map.key"
    sig = json.dumps([m, mappins.map_identity()], sort_keys=True)
    im = mappins.map_image()
    w = im.width * float(m.get("w", 0.6))
    h = w * 9 / 16
    left = min(max(0, x * im.width - w / 2), im.width - w)
    top = min(max(0, y * im.height - h / 2), im.height - h)
    if not (out.exists() and key.exists() and key.read_text() == sig):
        im.crop((round(left), round(top), round(left + w), round(top + h))).resize((3200, 1800)).save(out, quality=92)
        key.write_text(sig)

    def spot(px, py):
        """A point of the poster (0-1 of its width and height, as studio.mappins counts) -> 0-1 of this crop."""
        at = [round((px * im.width - left) / w, 4), round((py * im.height - top) / h, 4)]
        if not all(.02 <= v <= .98 for v in at):
            raise ValueError(f"map pin {px},{py} lies outside this night's map crop")
        return at
    return out, spot(x, y), spot


def spoken_at(text, times, words, length):
    """When each of `words` is said, in seconds from the line's start, in the order they come (a summary lights each item
    as the voice names it). Without word times the place in the text gives the estimate."""
    said, out, i = [re.sub(r"\W", "", w).lower() for w in text.split()], [], 0
    for w in words:
        w = re.sub(r"\W", "", w).lower()
        if w not in said[i:]:
            raise ValueError(f"'{w}' isn't said (in that order) in: {text[:60]}")
        i = said.index(w, i)
        out.append(round(times[i][0] if times and len(times) == len(said) else length * i / len(said), 2))
        i += 1
    return out


def anchors(segs, rows, vo, i, o0):
    """A cue can name the word it belongs to instead of a number: "@engine" (or "@engine+0.3") = when the line says it,
    "@+2:lights" = when the line two further on says it (one shot running over several lines).
    Dec 24: cues set by hand from an estimated voice put the boat's lights, hum and sputter 1-3 s apart. Returns
    (opts, fx, when the ambience changes, note) with every such cue in seconds."""
    s, r, times = segs[i], rows[i], vo[i][2]

    def when(v, base):
        m = re.fullmatch(r"@(?:\+(\d+):)?([^+-]+)([+-][\d.]+)?", v) if isinstance(v, str) else None
        if not m:
            return v
        j = i + int(m[1] or 0)
        return round(rows[j]["v0"] - base + spoken_at(segs[j]["text"], vo[j][2], [m[2]], rows[j]["v1"] - rows[j]["v0"])[0] + float(m[3] or 0), 2)
    opts = {k: when(v, o0) for k, v in (s.get("opts") or {}).items()}
    if opts.get("itemsAt") and isinstance(opts["itemsAt"][0], str):
        opts["itemsAt"] = [round(r["v0"] - o0 + x, 2) for x in spoken_at(s["text"], times, opts["itemsAt"], r["v1"] - r["v0"])]
    note = dict(s["note"]) if s.get("note") else None
    if note and note.get("ats"):
        note["ats"] = [round(r["v0"] - r["t0"] + x, 2) for x in spoken_at(s["text"], times, note["ats"], r["v1"] - r["v0"])]
    fx = [[f[0], when(f[1] if len(f) > 1 else 0, r["v0"])] for f in s.get("fx") or []]
    return opts, fx, round(r["v0"] + when(s["ambAt"], r["v0"]), 3) if s.get("ambAt") else r["t0"], note


def build_plan(ep, base, vo, work):
    """Everything the page needs to draw any frame."""
    n, segs = ep["night"], ep["segments"]
    tl = timeline(ep, [d for _w, d, _t in vo])
    images, pin, spot = {}, None, None
    if n.get("map"):
        f, pin, spot = map_crop(n, work)
        images["map"] = f.resolve().as_uri()
    rows, caps, run = [], [], 0
    for i, (s, r, (_wav, _d, times)) in enumerate(zip(segs, tl["segs"], vo)):
        same = i and s["scene"] == segs[i - 1]["scene"] and not s.get("cut") and s.get("media") == segs[i - 1].get("media")
        run = run if same else i
        o0 = r["t0"]
        opts, fx, amb_t, note = anchors(segs, tl["segs"], vo, i, o0)
        if same and "opts" not in s:                      # the same shot goes on: its cues keep counting from where they began
            opts, o0 = rows[-1]["opts"], rows[-1]["o0"]
        if s["scene"] == "photo":
            images[s["media"]] = (base / s["media"]).resolve().as_uri()
            opts["img"] = s["media"]
        if s["scene"] == "map":
            opts.setdefault("pin", spot(*opts["pinPoster"]) if opts.get("pinPoster") else pin)
            opts["pins"] = [dict(q, at=spot(*q["poster"])) if q.get("poster") else q for q in opts["pins"]] if opts.get("pins") is not None else None   # [] = no pin at all
        x = dict(r, scene=s["scene"], opts=opts, o0=o0, run0=tl["segs"][run]["t0"], cam=s.get("cam"),
                 camFrom=(rows[-1]["cam"] or [960, 540, 1]) if same and s.get("move", True) and s.get("cam") else None,
                 band=s.get("band") if "band" in s else (rows[-1]["band"] if same else None), sub=s.get("sub"),
                 step=s.get("step", rows[-1]["step"] if i else 0), list=s.get("list") or False, note=note, fx=fx, ambT=amb_t,
                 big=s.get("big"), cut=bool(s.get("cut")), noclock=bool(s.get("noclock")),
                 credit=s.get("credit") or CREDIT.get(s["scene"]),
                 clock=s.get("clock") or (rows[-1]["clock"] if i else None))     # the clock box's label, kept until a line changes it
        if "band" not in s and same:
            x["sub"] = rows[-1]["sub"]
        x["bandT0"] = rows[-1]["bandT0"] if i and x["band"] == rows[-1]["band"] else r["t0"]
        x["map"] = dict(s["inset"] if isinstance(s.get("inset"), dict) else {}, pin=pin) if s.get("inset") else None
        rows.append(x)
        caps += groups(s["text"], times, r["v0"], r["v1"])
    for a, b in zip(caps, caps[1:]):
        a["b"] = min(a["b"], b["a"])
    end = {}
    for i in reversed(range(len(rows))):                 # when the shot that this line belongs to ends
        end[rows[i]["run0"]] = max(end.get(rows[i]["run0"], 0), rows[i]["t1"])
    for x in rows:
        x["run1"] = end[x["run0"]]
    c = tl["clock"]
    last = max((c["t0"] + (s["m"] - c["m0"]) * SEC for s in tl["steps"] if s["m"] is not None), default=0)
    th = ep.get("thumbnail") or {}
    ts = int(th.get("seg", 1)) - 1
    return {"fps": FPS, "night": n["n"], "clock": c, "steps": tl["steps"], "lastStepT": round(last, 3), "segs": rows,
            "caps": caps, "images": images, "total": tl["total"],
            "thumb": {"seg": ts, "t": round(rows[ts]["t0"] + float(th.get("t", 4)), 2), "line1": th.get("line1", ""),
                      "line2": th.get("line2", ""), "tag": th.get("tag", ""),
                      **{k: th[k] for k in ("scene", "opts", "cam") if k in th}}}


# ---------- sound (all of it generated here) ----------

def _np():
    import numpy as np
    return np


def _band(x, lo, hi):
    np = _np()
    f = np.fft.rfftfreq(len(x), 1 / SR)
    h = 1 / np.sqrt(1 + (f / hi) ** 8)
    if lo:
        h = h / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** 8)
    return np.fft.irfft(np.fft.rfft(x) * h, len(x))


def _loop(name, seconds=24):
    """A seamless ambience loop: the end is cross-faded into the start."""
    np = _np()
    n, f = int(seconds * SR), int(2 * SR)
    rng = np.random.default_rng(sum(map(ord, name)))
    t = np.arange(n + f) / SR
    white = rng.standard_normal(n + f)
    if name == "sea":
        x = _band(white, 0, 700) * (.62 + .38 * np.sin(2 * np.pi * t / 8)) * 1.6
    elif name == "wind":
        x = _band(white, 180, 900) * (.55 + .45 * np.sin(2 * np.pi * t / 6 + 1)) * 1.7
    elif name == "city":
        x = _band(white, 40, 420) * 1.5 + .10 * np.sin(2 * np.pi * 120 * t) + _band(rng.standard_normal(n + f), 900, 2200) * .12 * np.clip(np.sin(2 * np.pi * t / 12), 0, 1)
    elif name == "room":
        x = _band(white, 0, 160) * 1.6 + _band(rng.standard_normal(n + f), 2000, 5200) * .03
    elif name == "under":
        x = _band(white, 0, 210) * 2.2 * (.7 + .3 * np.sin(2 * np.pi * t / 6))
    elif name == "fog":
        x = .8 * np.sin(2 * np.pi * 46 * t) + .5 * np.sin(2 * np.pi * 69.5 * t + .8 * np.sin(2 * np.pi * t / 4)) + _band(white, 0, 500) * .7
    elif name == "engine":
        ph = 2 * np.pi * 58 * t
        x = _band((np.sign(np.sin(ph)) * .5 + np.sin(ph * .5)) * (.75 + .25 * np.sin(2 * np.pi * 14 * t)), 0, 260) * 1.4 + _band(white, 0, 600) * .8
    else:
        return np.zeros(n, np.float32)
    k = np.linspace(0, 1, f)
    x[:f] = x[:f] * k + x[n:] * (1 - k)
    x = x[:n]
    return (x / np.sqrt(np.mean(x ** 2)) * .10).astype(np.float32)


def _tone(freqs, dec, dur, amp=.13, step=0.0):
    np = _np()
    n = int((dur + step * len(freqs)) * SR)
    y = np.zeros(n)
    for i, f in enumerate(freqs):
        a = int(i * step * SR)
        q = np.arange(n - a) / SR
        y[a:] += amp * (np.sin(2 * np.pi * f * q) + .45 * np.sin(2 * np.pi * f * 2.01 * q) * np.exp(-q * 2)
                        + .2 * np.sin(2 * np.pi * f * 3.02 * q) * np.exp(-q * 5)) * np.exp(-q * dec) * np.clip(q / .004, 0, 1)
    return y


def _noise(dur, lo, hi, env, amp):
    np = _np()
    q = np.arange(int(dur * SR)) / SR
    x = _band(np.random.default_rng(int(lo + hi)).standard_normal(len(q)), lo, hi)
    return x / np.max(np.abs(x)) * amp * env(np, q)


def _carousel():
    """A few bars of our own slow fairground waltz on a music-box tone (written here, nobody else's tune)."""
    np = _np()
    beat, tune = .42, (0, 7, 7, 4, 9, 9, 5, 9, 9, 4, 7, 7, 2, 7, 7, 5, 8, 8, 4, 7, 7, 0, 7, 12)
    out = np.zeros(int(SR * (beat * len(tune) + 1.6)))
    for i, st in enumerate(tune):
        q = np.arange(int(SR * 1.5)) / SR
        f = 523.25 * 2 ** ((st - .18 * (i % 5 == 4)) / 12)
        v = sum(a * np.sin(2 * np.pi * f * h * q) * np.exp(-q * d) for h, a, d in ((1, 1, 3.2), (2, .35, 5), (4.02, .18, 9)))
        j = int(SR * beat * i)
        out[j:j + len(v)] += v * (.085 if i % 3 == 0 else .05)
    return out


def _wail():
    """A far-off crying voice through a car radio (generated): a falling, shaking tone in a narrow band, with hiss."""
    np = _np()
    n = int(3.4 * SR)
    q = np.arange(n) / SR
    y = np.zeros(n)
    for a, b, f0, f1 in ((0, 1.5, 560, 470), (1.6, 3.3, 620, 390)):
        m = (q >= a) & (q < b)
        u = (q[m] - a) / (b - a)
        f = f0 + (f1 - f0) * u ** 1.6 + 14 * np.sin(2 * np.pi * 5.6 * q[m]) * u
        ph = 2 * np.pi * np.cumsum(f) / SR
        y[m] += sum(k * np.sin(h * ph) for h, k in ((1, 1), (2, .5), (3, .28), (4, .12))) * np.sin(np.pi * u) ** .7
    hiss = _band(np.random.default_rng(7).standard_normal(n), 900, 3600)
    y = _band(y + .22 * hiss / np.max(np.abs(hiss)) * np.sin(np.pi * q / 3.4), 380, 3000)
    return y / np.max(np.abs(y)) * .16


def _jolt():
    """The scare: a low hit with a short bright scrape on top (generated; kept well under the voice's peak level)."""
    np = _np()
    a = _tone((55, 58.3, 82.4), 2.4, 2.2, .20)
    b = _noise(.9, 700, 4200, lambda np, q: np.exp(-q * 5) * np.clip(q / .01, 0, 1) * (.6 + .4 * np.sin(2 * np.pi * 31 * q)), .20)
    a[:len(b)] += b
    return a


FX = {
    "chime": lambda: _tone((440, 659.3, 880), 2.2, 3.2, .12, .12),
    "bell": lambda: _tone((196, 293.7), 1.1, 4.0, .16),
    "tick": lambda: _tone((520,), 9, .6, .07),
    "reveal": lambda: _tone((329.6, 493.9, 659.3, 987.8), 1.2, 4.0, .08, .22),
    "ding": lambda: _tone((1046.5, 1318.5), 2.6, 2.2, .08, .22),
    "beep": lambda: _tone((1400,), 22, .25, .07),
    "error": lambda: _tone((220, 196), 8, .6, .12, .16),
    "thud": lambda: _tone((62, 48), 7, 1.2, .5),
    "creak": lambda: _noise(1.6, 320, 900, lambda np, q: (.4 + .6 * np.abs(np.sin(2 * np.pi * (3 + 4 * q) * q))) * np.sin(np.pi * q / 1.6), .16),
    "splash": lambda: _noise(1.8, 300, 5000, lambda np, q: np.exp(-q * 2.6) * np.clip(q / .02, 0, 1), .22),
    "whoosh": lambda: _noise(1.1, 200, 2600, lambda np, q: np.sin(np.pi * q / 1.1) ** 2, .14),
    "stall": lambda: _noise(1.6, 40, 240, lambda np, q: (np.sin(2 * np.pi * (9 - 4 * q) * q) > 0) * (1 - q / 1.6), .32),
    "horn": lambda: _tone((87.3, 130.8, 174.6), .7, 4.5, .12),
    "static": lambda: _noise(.35, 900, 3500, lambda np, q: np.exp(-q * 9), .06),
    "crack": lambda: _noise(1.5, 90, 1500, lambda np, q: np.exp(-q * 16) + .22 * np.exp(-q * 3.2), .26),   # one far-off crack with an echo
    "pop": lambda: _noise(.16, 500, 5200, lambda np, q: np.exp(-q * 55), .34),
    "hum": lambda: _noise(3.2, 90, 240, lambda np, q: np.sin(np.pi * q / 3.2) ** 2 * (.6 + .4 * np.sin(2 * np.pi * 7 * q)), .34),
    "carousel": lambda: _carousel(),
    "radio": lambda: _noise(2.2, 700, 4200, lambda np, q: np.sin(np.pi * q / 2.2) ** .5 * (.45 + .55 * (np.sin(2 * np.pi * 3.1 * q) * np.sin(2 * np.pi * 7.3 * q) > -.2)), .10),
    "wail": lambda: _wail(),
    "jolt": lambda: _jolt(),
}


def level(x, sr, target=-17.5, most=6.0):
    """One spoken line at the same loudness as the others (its loud 50 ms windows at `target` dB). Dec 24 review: lines set
    by their peak alone differed by up to 8 dB, so some were hard to hear. Peaks above .7 are rounded, never clipped."""
    np = _np()
    x = x / max(1e-6, np.max(np.abs(x))) * .8
    f = int(sr * .05)
    k = len(x) // f
    if k < 2:
        return x
    r = np.sqrt(np.mean(x[:k * f].reshape(k, f) ** 2, axis=1))
    loud = r[r > r.max() * 10 ** (-22 / 20)]
    if not len(loud):
        return x
    x = x * 10 ** (float(min(most, target - 20 * np.log10(np.sqrt(np.mean(loud ** 2))))) / 20)
    m = np.abs(x)
    return np.where(m > .7, np.sign(x) * (.7 + .25 * np.tanh((m - .7) / .25)), x)


def mix(ep, plan, vo, work):
    """One stereo wav: voice (light radio colour), our music and ambience pulled down under it, effects on their marks."""
    import soundfile as sf
    np = _np()
    n = int(plan["total"] * SR) + 1
    v, fx = np.zeros(n, np.float32), np.zeros(n, np.float32)

    def put(buf, y, at):
        i = max(0, int(at * SR))
        y = y[:max(0, n - i)]
        buf[i:i + len(y)] += y.astype(np.float32)

    for i, ((wav, _d, _t), r) in enumerate(zip(vo, plan["segs"])):
        x, sr = sf.read(str(wav), dtype="float64")
        x = x.mean(1) if x.ndim > 1 else x
        m = int(len(x) * SR / sr)
        x = np.interp(np.arange(m) * sr / SR, np.arange(len(x)), x)
        x = level(x, SR)
        y = _band(x, 260, 4200)
        y = np.tanh(2.0 * y / max(1e-6, np.max(np.abs(y)))) * .55
        put(v, .74 * x + .32 * y, r["v0"])
        if plan["segs"][i - 1]["v1"] < r["v0"] - 1.4 or not i:
            put(fx, FX["static"](), r["v0"] - .12)
        for f in r["fx"]:
            put(fx, FX[f[0]](), r["v0"] + float(f[1]))
    hop = SR // 100                                         # 10 ms control rate keeps a 15-minute mix light
    k = n // hop + 1
    lev = np.array([np.max(np.abs(v[j * hop:(j + 1) * hop]), initial=0) for j in range(k)])
    kern = np.ones(28) / 28
    duck = 1 - .60 * np.convolve(np.clip(np.convolve(lev, kern, "same") / .10, 0, 1), kern, "same")
    ct, at = np.arange(k) / 100, np.arange(n) / hop

    def curve(points):                                      # [(from s, level)] -> smooth 1.2 s moves
        c = np.zeros(k)
        for (a, val), nxt in zip(points, points[1:] + [(1e9, 0)]):
            c[(ct >= a) & (ct < nxt[0])] = val
        return np.convolve(np.pad(c, 60, "edge"), np.ones(120) / 120, "same")[60:60 + k]

    bed = np.zeros((n, 2), np.float32)

    def layer(loop, level, points):
        c = curve(points)
        if not c.any():
            return
        g = np.interp(at, np.arange(k), c * duck).astype(np.float32) * level
        reps = n // len(loop) + 1
        L = np.tile(loop, reps)[:n]
        R = np.roll(L, int(.011 * SR))
        bed[:, 0] += L * g
        bed[:, 1] += (.65 * L + .35 * R) * g

    amb, mus, last = {}, {}, ("none", "none")
    for i, (s, r) in enumerate(zip(ep["segments"], plan["segs"])):
        last = (s.get("amb", last[0]), s.get("music", last[1]))
        for d, name, when in ((amb, last[0], r["ambT"]), (mus, last[1], r["t0"])):
            for key in set(d) | {name}:
                d.setdefault(key, [(0.0, 0.0)]).append((when, 1.0 if key == name else 0.0))
    for name, pts in amb.items():
        if name != "none":
            layer(_loop(name), {"sea": .30, "wind": .32, "city": .34, "room": .30, "under": .55, "fog": .42, "engine": .30}[name], pts)
    tail = max(0.0, plan["total"] - 2.5)
    for name, pts in mus.items():
        if name == "none":
            continue
        f = ROOT / "assets" / "music" / ("vice-replay-theme.wav" if name == "night" else f"vr-{name}.wav")
        if not f.exists():
            from . import sound
            sound.theme(f) if name == "night" else sound.theme(f, loops=3, seed=11, mood=name)
        m, sr = sf.read(str(f), dtype="float32")
        m = m.mean(1) if m.ndim > 1 else m
        if sr != SR:
            m = np.interp(np.arange(int(len(m) * SR / sr)) * sr / SR, np.arange(len(m)), m).astype(np.float32)
        layer(m / np.sqrt(np.mean(m ** 2)) * .10, float((ep["night"].get("music_level")) or .62), [p for p in pts if p[0] < tail] + [(tail, 0.0)])
    x = v * .95 + fx
    st = np.stack([x, x], 1) + bed
    st /= max(1.0, float(np.max(np.abs(st))) / .95)
    raw = work / "raw.wav"
    sf.write(str(raw), st, SR)
    from . import make_video as mv
    out = work / "mix.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-af", mv.loudness_filter(True), "-ar", str(SR), str(out)], check=True)
    return out


# ---------- render + package ----------

def node(*args):
    r = subprocess.run(["node", str(TOOLS / "render.js"), *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"drawing failed: {(r.stderr or r.stdout)[-600:]}")


def picture(plan, work, parts=PARTS):
    """The silent video, drawn in parallel parts. A part is reused only when its inputs and the drawing code are the same."""
    total = int(round(plan["total"] * FPS))
    code = "".join((TOOLS / f).read_text() for f in (*SCENES, "hud.js", "scene.html", "render.js"))
    sig = hashlib.sha256((json.dumps(plan, sort_keys=True) + code).encode()).hexdigest()
    pf = work / "plan.json"
    cut = [round(total * i / parts) for i in range(parts + 1)]

    def one(i):
        out, key = work / f"part_{i}.mp4", work / f"part_{i}.key"
        if out.exists() and key.exists() and key.read_text() == sig:
            return out
        key.unlink(missing_ok=True)
        node(pf, "frames", cut[i], cut[i + 1], out)
        key.write_text(sig)
        return out

    with ThreadPoolExecutor(parts) as ex:
        files = list(ex.map(one, range(parts)))
    lst = work / "parts.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in files))
    out = work / "picture.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    return out


def chapters(ep, plan):
    from . import make_video as mv
    marks = [(0.0 if not i else r["v0"], s["chapter"]) for i, (s, r) in enumerate(zip(ep["segments"], plan["segs"])) if s.get("chapter")]
    kept, dropped = mv.youtube_chapters(marks)
    for t, name in dropped:
        print(f"  WARNING: chapter {name!r} at {mv.fmt_ts(t)} dropped (under 10 s after the previous one)")
    return [f"{mv.chapter_ts(t, 0.3)} {name}" for t, name in kept]


def description(ep, plan):
    from . import make_video as mv
    begin = next((r["t0"] for s, r in zip(ep["segments"], plan["segs"]) if s.get("at")), 0)      # when the game clock starts
    desc = [ep.get("description", ep["title"]).replace("{start}", mv.chapter_ts(begin, 0.3)), ""]
    ch = chapters(ep, plan)
    if len(ch) >= 3:
        desc += ["CHAPTERS"] + ch + [""]
    shots = any(s["scene"] == "photo" for s in ep["segments"])
    desc += ["The night scenes are our own drawings, not game footage. The map" + (" and screenshots are" if shots else " is")
             + " Rockstar Games' own, used for commentary.", ""]
    if ep.get("sources"):
        desc += ["SOURCES"] + ep["sources"] + [""]
    desc += ["Subscribe to Vice Replay for GTA's wildest moments. On replay.", "",
             "Vice Replay is a fan channel and is not affiliated with Rockstar Games or Take-Two Interactive.", "",
             " ".join("#" + t.replace(" ", "") for t in ep.get("hashtags", ["GTA6", "GTAVI"]))]
    return "\n".join(desc)


def prepare(ep_path, draft=False):
    ep_path = Path(ep_path).resolve()
    ep = json.loads(ep_path.read_text())
    bad = problems(ep)
    if bad:
        sys.exit("episode not ready:\n- " + "\n- ".join(bad))
    out = ROOT / "output" / ep["slug"]
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    vo = voice(ep, work, draft)
    try:
        plan = build_plan(ep, ep_path.parent, vo, work)
    except ValueError as e:
        sys.exit(f"timeline: {e}")
    (work / "plan.json").write_text(json.dumps(plan))
    return ep, out, work, vo, plan


def show(ep, plan):
    from . import make_video as mv
    talk = sum(r["v1"] - r["v0"] for r in plan["segs"])
    for i, (s, r) in enumerate(zip(ep["segments"], plan["segs"])):
        gap = r["v0"] - (plan["segs"][i - 1]["v1"] if i else 0)
        print(f"{i + 1:3d} {mv.fmt_ts(r['v0']):>6} {game_time(plan, r['v0']):>16} {'quiet %4.1f s' % gap if gap > 2.5 else '':13} {s['scene']:<11} {s['text'][:96]}")
    print(f"total {mv.fmt_ts(plan['total'])}, voice {100 * talk / plan['total']:.0f}% of it, "
          f"{sum(len(s['text'].split()) for s in ep['segments'])} words")


def render(ep_path):
    from . import make_video as mv
    block, advice = script_check(json.loads(Path(ep_path).read_text()))
    for a in advice:
        print("  advice:", a)
    if block:
        sys.exit("not rendered, fix the script first:\n- " + "\n- ".join(block))
    ep, out, work, vo, plan = prepare(ep_path)
    show(ep, plan)
    with ThreadPoolExecutor(2) as ex:
        a, p = ex.submit(mix, ep, plan, vo, work), ex.submit(picture, plan, work)
        audio, silent = a.result(), p.result()
    final = out / f"{ep['slug']}.mp4"
    tmp = work / "final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", "-movflags", "+faststart", str(tmp)], check=True)
    node(work / "plan.json", "thumb", out / "thumbnail-a.jpg")
    (out / "thumbnail.jpg").write_bytes((out / "thumbnail-a.jpg").read_bytes())
    (out / f"{ep['slug']}.timings.json").write_text(json.dumps(
        [{"start": round(r["v0"], 2), "end": round(r["v1"], 2), "text": s["text"], "text_es": ""} for s, r in zip(ep["segments"], plan["segs"])], indent=2))
    (out / "description.txt").write_text(description(ep, plan))
    (out / "tags.txt").write_text(", ".join(ep.get("tags", [])))
    tmp.replace(final)
    print(f"Done: {final} ({mv.fmt_ts(mv.duration(final))})")
    return final


def shots(ep_path, at=None, folder=None):
    ep, out, work, _vo, plan = prepare(ep_path)
    times = [float(x) for x in at.split(",")] if at else [round((r["t0"] + r["t1"]) / 2, 1) for r in plan["segs"]]
    folder = Path(folder) if folder else work / "shots"
    chunk = [times[i::PARTS] for i in range(PARTS)]
    with ThreadPoolExecutor(PARTS) as ex:
        list(ex.map(lambda c: node(work / "plan.json", "shots", ",".join(map(str, c)), folder) if c else None, chunk))
    print(f"{len(times)} stills in {folder}")
    return folder


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=["plan", "shots", "render"])
    p.add_argument("episode")
    p.add_argument("--at", help="shots: video times in seconds, comma separated")
    p.add_argument("--out", help="shots: folder")
    p.add_argument("--draft", action="store_true", help="plan: estimate lines that have no voice yet")
    a = p.parse_args(argv)
    if a.cmd == "plan":
        ep, _o, _w, _v, plan = prepare(a.episode, a.draft)
        show(ep, plan)
    elif a.cmd == "shots":
        shots(a.episode, a.at, a.out)
    else:
        render(a.episode)


if __name__ == "__main__":
    main()
