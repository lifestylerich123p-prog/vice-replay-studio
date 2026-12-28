"""Website promo videos filmed from the REAL site (owner Nov 29: "Tracker promotion and website growth upgrade").

One reusable system instead of one-off screen recordings:
  - a TEMPLATE (beats: what the camera frames, what gets tapped, what is highlighted) per site feature,
  - per-language words in the episode (narration lines, captions, stamps, end card),
  - tools/promo_render.js films the page in Chromium at DPR 3 (native 1080x1920, no upscaling), frame by frame, with a
    deterministic camera (zoom/pan per beat), tap ripples, checkmark stamps, an animated counter + progress bar read
    from the page itself, highlight rings, transitions and an animated end card,
  - free local voices (Kokoro English, Piper Spanish: config/channel.json), our synthwave theme + SFX, two-pass
    loudness to -15 LUFS / -1.5 dBTP,
  - automated QA (format, length, loudness, true peak, black/frozen frames, motion in the first half-second, narration
    vs script by Whisper, brand heard, no "100%/official" claims, language of every on-screen word, destination,
    safe zone, text size), and
  - output in the publishing gate's own layout (output/<slug>/<slug>-short[-es].mp4 + .txt + .timings.json + render
    manifest), so `python -m studio.approvals evaluate` judges it like every other Short.

    python -m studio.promo render episodes/gta6-tracker-promo.json [--lang en|es]
    python -m studio.promo qa episodes/gta6-tracker-promo.json [--lang en|es]
    python -m studio.promo formats

Cost: $0 (local Chromium, ffmpeg, Kokoro/Piper, Whisper). No paid generator is used to animate a working website.
"""
import argparse
import contextlib
import functools
import http.server
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
RENDERER = ROOT / "tools" / "promo_render.js"
APP_RENDERER = ROOT / "tools" / "app_render.js"   # templates with "engine": "app"
MUSIC = next((p for p in (ROOT / "assets" / "music" / f"vr-bright.{e}" for e in ("m4a", "wav")) if p.exists()),
             ROOT / "assets" / "music" / "vr-bright.m4a")          # our own theme; not in git, some machines hold the .wav
FPS, VIEWPORT, DPR = 30, (360, 640), 3            # 360 x 640 CSS px at DPR 3 = native 1080 x 1920
# Shorts safe zone in CSS px (x3 = pixels): the channel's rule y 288-1248 (studio/brand.py), side margins, and the
# right-hand button rail (like/comment/share) from y 900 px down
SAFE = {"top": 96, "bottom": 416, "left": 18, "right": 342, "rail_x": 306, "rail_y": 300}
LUFS, TRUE_PEAK = -15.0, -1.5                      # loudnorm targets; QA ceiling is -1.0 dBTP
DOMAIN = "vicereplay.com"

# ---------------------------------------------------------------------------------------------- templates
# A beat's actions run at beat-relative times; "counter" names the page element whose "n / total" the overlay animates.
TEMPLATES = {
    "tracker": {
        "about": "Progress tracker tour: mark spots found, chapter filter (spoiler-free), vehicles, privacy, end card.",
        "page": {"en": "/progress/", "es": "/es/progreso/"},
        "seed": {"found": 11, "vehicles": 1, "max_ch": 3},
        "counter": {"start": {"kind": "found", "selector": "#vrme-count"}},
        "beats": [
            # list tops never move when an item is marked (the tapped item leaves the list): stable camera targets
            {"id": "hook", "min": 2.2, "camera": {"target": "#vrme-today", "zoom": 1.0, "anchor_y": 0, "align": "top", "push": 0.03},
             "actions": [
                {"at": 0.35, "selector": "#vrme-today .vrme-mark", "counter": {"kind": "found", "selector": "#vrme-count"},
                 "stamp": "found"}]},
            {"id": "locations", "min": 2.4, "camera": {"target": "#vrme-next", "zoom": 1.04, "anchor_y": 0, "align": "top", "push": 0.03},
             "actions": [
                {"at": 0.5, "selector": "#vrme-next .vrme-mark >> nth=0", "counter": {"kind": "found", "selector": "#vrme-count"},
                 "stamp": "found"},
                {"at": 1.3, "selector": "#vrme-next .vrme-mark >> nth=0", "counter": {"kind": "found", "selector": "#vrme-count"},
                 "stamp": "found"}]},
            {"id": "chapter", "min": 2.8, "counter": False, "camera": {"target": "#vrme-chap", "zoom": 1.1, "anchor_y": 250},
             "highlight": "#vrme-locked", "actions": [{"at": 0.5, "type": "select", "selector": "#vrme-chap", "value": "3"}]},
            {"id": "vehicles", "min": 2.7, "camera": {"target": ".vrme-own >> nth=0", "zoom": 1.06, "anchor_y": 296,
                                                       "keys": [{"at": 0.0, "target": ".vrme-own >> nth=0"},
                                                                {"at": 0.9, "target": ".vrme-own >> nth=1"}]},
             "actions": [
                {"at": 0.55, "selector": ".vrme-own >> nth=0", "counter": {"kind": "vehicles", "selector": "#vrme-tr-veh"},
                 "stamp": "owned"},
                {"at": 1.5, "selector": ".vrme-own >> nth=1", "counter": {"kind": "vehicles", "selector": "#vrme-tr-veh"},
                 "stamp": "owned"}]},
            {"id": "privacy", "min": 2.4, "camera": {"target": "privacy", "zoom": 1.05, "anchor_y": 274, "align": "top"},
             "highlight": "privacy", "counter": False, "actions": []},
        ],
        # page phrases located by text (the site's own wording, per language)
        "text_targets": {"privacy": {"en": "text:saved in this browser only", "es": "text:se guarda solo en este navegador"}},
    },
    # Dec 28 (owner: "Let try to post a how the app works video"): one spot followed through the whole site, several
    # pages, filmed by tools/app_render.js (real taps, typing and page loads in a phone-width frame).
    "app": {
        "about": "How the app works: search a spot, open it on the map, mark it found, see the city light up, hide later chapters.",
        "engine": "app", "steps": 5, "frame_top": 206,
        "page": {"en": "/", "es": "/es/"},
        "map": {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"},
        "progress": {"en": "/progress/", "es": "/es/progreso/"},
        "chip": {"en": "Map", "es": "Mapa"},
        "spot": "flip-flop-house-shoe-store",
        "query": {"en": "shoe store", "es": "zapatos"},
        "seed": {"every": 2},
        "min_actions": 6, "min_reads": 1,     # the tracker's count is read once and must be the seeded count + 1
        "beats": [
            {"id": "hook", "min": 2.1, "camera": [{"at": 0, "target": "main input[type=search]", "offset": 22}],
             "actions": [{"at": 0.15, "type": "type", "selector": "main input[type=search]", "text": "{query}", "cps": 7}]},
            {"id": "search", "step": 1, "min": 1.9, "camera": [],
             "actions": [{"at": 0.35, "selector": "main button >> text={chip}", "expect": {"pressed": "main button >> text={chip}"}}],
             "highlight": {"at": 0.8, "target": 'main a[href$="#{spot}"]'}},
            {"id": "map", "step": 2, "min": 2.6, "camera": [{"at": 0.3, "after_nav": True, "target": "#vrmap", "offset": 8}],
             "actions": [{"at": 0.3, "type": "nav", "selector": 'main a[href$="#{spot}"]', "wait": ".leaflet-popup-content [data-found]"}]},
            {"id": "found", "step": 3, "min": 2.4, "zoom": [1.08, 1.085], "camera": [],
             "actions": [{"at": 0.5, "selector": ".leaflet-popup-content [data-found]", "stamp": "found", "expect": {"saved": "{spot}"}}]},
            {"id": "city", "step": 4, "min": 3.2, "zoom": [1.09, 1.02], "read": "#vrme-count",
             "camera": [{"at": 0, "target": 'main p.meta a[href="{progress}"]', "offset": 200, "move": 0.32},
                        {"at": 0.3, "after_nav": True, "target": "figure.sky", "offset": 34}],
             "actions": [{"at": 0.36, "type": "nav", "selector": 'main p.meta a[href="{progress}"]', "wait": "#vrme-next .vrme-mark", "hold_back": "{spot}"}],
             "reveal": {"at": 1.3, "group": "shops"},
             "highlight": {"at": 1.31, "target": "window", "pad": 9}},
            {"id": "chapter", "step": 5, "min": 3.4, "camera": [{"at": 0, "target": "#vrme-chap", "offset": 60, "move": 0.5},
                                                          {"at": 1.45, "target": "#vrme-locked", "offset": 200, "move": 0.6}],
             "actions": [{"at": 0.75, "type": "select", "selector": "#vrme-chap", "value": "1", "expect": {"selector": "#vrme-locked", "number": True}}],
             "highlight": {"at": 1.8, "target": "#vrme-locked"}},
        ],
    },
}

# Reusable formats (owner: "Do not rely exclusively on one general website advertisement"). Each must stand alone as a
# useful video; the site is the natural next step, never the whole point. Status is what exists today.
FORMATS = [
    {"id": "tracker", "name": "Progress tracker tour", "template": "tracker", "status": "template + EN/ES rendered",
     "value": "shows how to keep track of found spots and vehicles without spoilers", "page": "/progress/"},
    {"id": "app", "name": "How the app works: search, map, found, city, chapter", "template": "app", "status": "template + EN",
     "value": "finds one place players ask for and shows every step", "page": "/"},
    {"id": "map-demo", "name": "Interactive map: find one spot", "template": "map (next)", "status": "backlog",
     "value": "answers one 'where is X' question on the map itself", "page": "/guides/gta-6-map-leonida-places/"},
    {"id": "location-tracking", "name": "Mark it found: one area, every spot", "template": "tracker (beats reordered)",
     "status": "backlog", "value": "a checklist for one area players are exploring", "page": "/progress/"},
    {"id": "vehicles", "name": "Vehicle collection: what you can own and where", "template": "tracker (vehicles beat)",
     "status": "backlog", "value": "where each sourced vehicle is and when it unlocks", "page": "/progress/"},
    {"id": "chapter-filter", "name": "Spoiler-free: pick your chapter", "template": "tracker (chapter beat)",
     "status": "backlog", "value": "explore without seeing later-chapter spots", "page": "/progress/"},
    {"id": "secrets", "name": "Secret / easter egg guide", "template": "map (next)", "status": "backlog",
     "value": "one verified secret, exactly where (2+ guides)", "page": "/guides/gta-6-easter-eggs/"},
    {"id": "feature-update", "name": "New on the site", "template": "any", "status": "backlog (only for real changes)",
     "value": "one new useful feature, shown working", "page": "varies"},
    {"id": "tutorial", "name": "Solve one player problem", "template": "guide page (next)", "status": "backlog",
     "value": "e.g. getting a car back from the impound (sources on the guide)", "page": "/guides/gta-6-stolen-cars-guide/"},
    {"id": "weekly", "name": "Weekly verified discoveries", "template": "map (next)", "status": "backlog",
     "value": "only spots that reached 2+ sources that week; none = no video", "page": "/guides/gta-6-map-leonida-places/"},

    # Owner Nov 29 ("Promotional performance and continuous learning" #3): show the feature solving a real player
    # problem, never "visit our website". Measured by its /v/<topic>-<platform>/ link + feature counts (/e/).
    {"id": "map-filters", "name": "Too many pins? Show one kind at a time", "template": "walkthrough beats (layers, chapter)",
     "status": "ready to cut from the map walkthrough", "value": "find only wildlife / only shops / only what opens in your chapter",
     "page": "/guides/gta-6-map-leonida-places/"},
    {"id": "vehicle-spots", "name": "Where the special vehicles are, and which you own", "template": "tracker (vehicles beat) + map cars layer",
     "status": "backlog", "value": "sourced vehicles (6) and where to get them, marked owned", "page": "/progress/"},
    {"id": "organize-progress", "name": "Keep your progress: saved spots + backup", "template": "tracker (saved + backup)",
     "status": "backlog", "value": "save spots for later, download a backup before changing phones", "page": "/progress/"},
    {"id": "never-miss", "name": "Next spot you haven't found", "template": "walkthrough beats (next unfound, today's spot)",
     "status": "backlog", "value": "one tap to the next verified spot left (only our verified list, never 'everything')",
     "page": "/guides/gta-6-map-leonida-places/"},
    {"id": "collectibles", "name": "Don't miss any collectible", "template": "-",
     "status": "BLOCKED: no verified collectibles list (the tracker says 'not tracked yet'); would overclaim", "value": "-",
     "page": "-"},
]

# words that must never appear in a promo (owner: verified tracking is NOT the official completion percentage)
FORBIDDEN = re.compile(r"(\b100 ?%|\bofficial\b|\boficial\b|\bcomplete the game\b|\bcompleta(r)? el juego\b|\bendorsed\b|"
                       r"\bcertified\b|\bcertificad[oa]\b|(?<!not )\baffiliated with rockstar|(?<!no )\bafiliad[oa] a rockstar)", re.I)


# ---------------------------------------------------------------------------------------------- timeline (pure)
def plan_timeline(beats, durations, lead=0.12, gap=0.28, end_tail=0.4):
    """beats: template beats + one narration duration per beat, plus the end card's narration duration last.
    A beat lasts its narration + a gap, but never less than its 'min' (time for the taps to land); Spanish and English
    get their own timing. Returns (beats with start/end and absolute action times, lines, end_start, total)."""
    if len(durations) != len(beats) + 1:
        raise ValueError(f"need {len(beats) + 1} narration durations (one per beat + the end card), got {len(durations)}")
    out, lines, t = [], [], 0.0
    for b, d in zip(beats, durations):
        length = max(d + lead + gap, b.get("min", 0))
        acts = [dict(a, t=round(t + a["at"], 3)) for a in b.get("actions", [])]
        if any(a["at"] >= length - 0.2 for a in b.get("actions", [])):
            raise ValueError(f"beat {b['id']}: an action lands after the beat ends ({length:.2f} s)")
        out.append(dict(b, start=round(t, 3), end=round(t + length, 3), actions=acts))
        lines.append({"start": round(t + lead, 3), "end": round(t + lead + d, 3)})
        t += length
    end_start = t
    lines.append({"start": round(t + lead, 3), "end": round(t + lead + durations[-1], 3)})
    total = round(t + lead + durations[-1] + end_tail, 2)
    return out, lines, round(end_start, 3), total


def safe_violations(boxes, safe=SAFE):
    """Overlay text boxes (CSS px) outside the Shorts safe zone or under the right-hand button rail."""
    bad = []
    for k, b in boxes.items():
        if b["y0"] < safe["top"] - 0.5 or b["y1"] > safe["bottom"] + 0.5 or b["x0"] < safe["left"] - 0.5 \
                or b["x1"] > safe["right"] + 0.5 or (b["y1"] > safe["rail_y"] and b["x1"] > safe["rail_x"]):
            bad.append(k)
    return bad


_EN = re.compile(r"\b(the|and|your|you|found|track|free|account|tap|mark|vehicles?|spots?|stop|losing|owned|start|english|spanish)\b", re.I)
_ES_ONLY = re.compile(r"[ñáéíóú¿¡]|\b(tus?|los|las|del|gratis|cuenta|lugares|vehículos|capítulo)\b", re.I)


def language_problems(texts, lang):
    """On-screen words in the wrong language (brand and game names are fine)."""
    probs = []
    for t in texts:
        clean = re.sub(r"(?i)vice ?replay(\.com)?|gta ?6|vicereplay\.com\S*|rockstar games?|take-two|spoilers?", "", t or "")
        if lang == "es" and _EN.search(clean):
            probs.append(f"English on the Spanish video: {t!r}")
        if lang == "en" and _ES_ONLY.search(clean):
            probs.append(f"Spanish on the English video: {t!r}")
    return probs


def wer(ref, hyp):
    r, h = ref.split(), hyp.split()
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(h)] / max(1, len(r))


def norm(t):
    """Words for comparing what Whisper heard with the script."""
    t = (t or "").lower().replace("vicereplay", "vice replay")
    t = t.replace("punto com", " com").replace("dot com", " com").replace(".com", " com")
    t = re.sub(r"\bgta\s*(6|vi|six|seis)\b", "gta 6", t)
    t = re.sub(r"[^a-z0-9áéíóúñü ]+", " ", t)
    return " ".join(t.split())


# ---------------------------------------------------------------------------------------------- helpers
@contextlib.contextmanager
def serve_site(root=SITE):
    """The site build on a local port (deterministic: no network, no cache, the exact files that will go live)."""
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    handler.log_message = lambda *a, **k: None
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}"
    finally:
        srv.shutdown()


def _dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 0)


def _cfg():
    return json.loads((ROOT / "config" / "channel.json").read_text())


def voice_for(lang, words):
    c = _cfg()
    v = words.get("voice") or (c.get("voice_es") if lang == "es" else c.get("voice")) or "af_heart"
    return v, words.get("rate") or ("+6%" if lang == "es" else "+8%")


def tts_lines(texts, lang, words, work, slug="promo", takes=3):
    """One voice file per line, cached by (text, voice, rate) in media/voice-local/<slug>/<lang>/ so a re-render reuses the
    exact same audio (reproducible). Piper adds random noise per synthesis, so a new line gets up to `takes` takes and
    Whisper picks the clearest (lowest word error, brand name recognised); the scores are kept in takes.json."""
    import hashlib
    import shutil
    from .make_video import tts
    voice, rate = voice_for(lang, words)
    say = words.get("say") or {}  # spoken-only respellings (captions keep the real spelling)
    cache = ROOT / "media" / "voice-local" / slug / lang  # free local voices (Kokoro / Piper), NOT media/voice
    # (media/voice/* is Everygen's paid voice in rights/registry.json; rights: kokoro-voice / piper-voice)
    cache.mkdir(parents=True, exist_ok=True)
    log_f = cache / "takes.json"
    log = json.loads(log_f.read_text()) if log_f.exists() else {}
    brand = re.compile(r"v[iy][cs]e ?r+[eiy]?pl[ae]y")
    model, out = None, []
    for i, t in enumerate(texts):
        spoken = t
        for k, v in say.items():
            spoken = spoken.replace(k, v)
        key = hashlib.sha1(f"{spoken}|{voice}|{rate}".encode()).hexdigest()[:12]
        dest = cache / f"line{i + 1}-{key}.wav"
        if not dest.exists():
            n = takes if voice.startswith("piper:") else 1
            best = None
            for k in range(n):
                p = Path(tts(spoken, voice, rate, work / f"n{i}-take{k}"))
                if n == 1:
                    best = (0.0, p, "")
                    break
                if model is None:
                    import soundfile as sf
                    from faster_whisper import WhisperModel
                    model = WhisperModel("small", device="cpu", compute_type="int8")
                wav16 = p.with_name(p.stem + ".16k.wav")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(p), "-ar", "16000", "-ac", "1", str(wav16)], check=True)
                import soundfile as sf
                a, _ = sf.read(str(wav16), dtype="float32")
                segs, _ = model.transcribe(a, language=lang)
                heard = " ".join(x.text.strip() for x in segs)
                score = wer(norm(t), norm(heard)) + (0.5 if "Vice Replay" in t and not brand.search(heard.lower().replace(" ", "")) else 0)
                if best is None or score < best[0]:
                    best = (score, p, heard)
                if score == 0:
                    break
            shutil.copy(best[1], dest)
            log[dest.name] = {"text": t, "spoken": spoken, "voice": voice, "rate": rate, "score": round(best[0], 3), "heard": best[2]}
            log_f.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
        w = work / f"n{i}.wav"
        shutil.copy(dest, w)
        out.append((w, _dur(w)))
    return out, voice, rate


def loudness(path):
    """(integrated LUFS, true peak dBTP) of a file's audio."""
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
    return (float(i[-1]) if i else None), (float(p[-1]) if p and p[-1] != "-inf" else None)


def mix_audio(narr, lines, taps, beats, end_start, total, work, music_level=0.15):
    """Narration at its line times, our theme underneath, SFX on taps / beat changes / the end card, then a two-pass
    loudnorm to -15 LUFS with a -1.5 dBTP ceiling."""
    from . import sound
    sfx = work / "sfx.wav"
    sound.sfx_track(str(sfx), total, whooshes=[b["start"] for b in beats[1:]] + [end_start],
                    impacts=[0.05, end_start + 0.15], pops=taps)
    inputs = ["-stream_loop", "-1", "-i", str(MUSIC), "-i", str(sfx)]
    af, mix = [], []
    for i, ((p, _d), ln) in enumerate(zip(narr, lines)):
        inputs += ["-i", str(p)]
        ms = int(ln["start"] * 1000)
        af.append(f"[{2 + i}:a]aresample=48000,adelay={ms}|{ms},volume=1.7[n{i}]")
        mix.append(f"[n{i}]")
    af.append(f"[0:a]aresample=48000,atrim=0:{total},volume={music_level},afade=t=out:st={total - 1.1:.2f}:d=1.1[m]")
    af.append("[1:a]aresample=48000,volume=0.5[fx]")
    # the voice ducks the music (sidechain): every word, the brand name above all, stays clear over the theme
    af.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=longest,apad=whole_dur={total},asplit=2[v][vk]")
    af.append("[m][vk]sidechaincompress=threshold=0.015:ratio=8:attack=15:release=350:makeup=1[md]")
    af.append(f"[v][md][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:{total}[a]")
    raw = work / "mix.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(af), "-map", "[a]",
                    "-ac", "2", str(raw)], check=True)
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(raw), "-af", f"loudnorm=I={LUFS}:TP={TRUE_PEAK}:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(r.stderr[r.stderr.rfind("{"):r.stderr.rfind("}") + 1])
    out = work / "mix-norm.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
                    f"loudnorm=I={LUFS}:TP={TRUE_PEAK}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                    f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
                    "-ar", "48000", str(out)], check=True)
    return out


# ---------------------------------------------------------------------------------------------- render
# Platform variants (owner Nov 29): "Link in bio" only where our profile link is ACTIVE. Checked Nov 29: Instagram's
# website field = vicereplay.com/links (Graph API); TikTok's bio has no website (Windsor bio_description; TikTok needs
# 1,000 followers or a business account for one); YouTube Shorts have no bio link. TikTok uses the YouTube file.
PLATFORMS = {"youtube": {"suffix": "", "bio": False}, "instagram": {"suffix": "-ig", "bio": True}}


def variant_name(slug, lang, platform="youtube"):
    return f"{slug}-short" + ("-es" if lang == "es" else "") + PLATFORMS[platform]["suffix"]


def _end_card(words, end_start, platform, app=False):
    """The end card's words and line positions ('Link in bio' only where our profile link is active)."""
    end = words["end"]
    bio = end.get("bio") if PLATFORMS[platform]["bio"] else None
    ys = ({"wm": 108, "tag": 162, "url": 202, "bio": 262, "free": 306, "legal": 352} if bio else
          {"wm": 112, "tag": 170, "url": 214, "free": 290, "legal": 346})
    if app and bio:                                    # its address box is taller: the badge stands clear below it
        ys = {"wm": 108, "tag": 160, "url": 194, "bio": 268, "free": 314, "legal": 362}
    return {"start": end_start, "url_text": end["url"], "tagline": end["tagline"], "free_text": end["free"],
            "legal": end["legal"], "bio": bio, "y": ys}


def build_app_plan(ep, lang, base_url, durations, work, out_video, platform="youtube"):
    """Plan for tools/app_render.js: one spot followed across several pages of the site."""
    pr, tpl = ep["promo"], TEMPLATES[ep["promo"]["template"]]
    words = pr[lang]
    raw = json.dumps(tpl["beats"])
    for k, v in {"query": tpl["query"][lang], "chip": tpl["chip"][lang], "spot": tpl["spot"], "progress": tpl["progress"][lang]}.items():
        raw = raw.replace("{" + k + "}", v)
    beats, lines, end_start, total = plan_timeline(json.loads(raw), durations)
    for b in beats:
        b["caption"] = words["captions"][b["id"]].replace("GTA 6", "GTA\u00a06")
        for a in b["actions"]:
            if a.get("stamp"):
                a["stamp"] = words["stamps"][a["stamp"]]
    for ln, text in zip(lines, words["lines"]):
        ln["text"] = text.replace("GTA 6", "GTA\u00a06")
    return {"url": base_url + tpl["page"][lang], "lang": lang, "viewport": list(VIEWPORT), "dpr": DPR, "fps": FPS,
            "duration": total, "safe": SAFE, "clock": "2026-12-28T12:00:00", "platform": platform, "watermark": DOMAIN,
            "frame_top": tpl["frame_top"], "stamp_y": 330, "steps": tpl["steps"],
            "seed": dict(tpl["seed"], skip=tpl["spot"], data_page=tpl["progress"][lang]),
            "beats": beats, "lines": lines[:-1] + [dict(lines[-1], text="")], "end": _end_card(words, end_start, platform, app=True),
            "out": str(out_video), "report": str(work / "render-report.json")}


def build_plan(ep, lang, base_url, durations, work, out_video, platform="youtube"):
    pr = ep["promo"]
    tpl = TEMPLATES[pr["template"]]
    if tpl.get("engine") == "app":
        return build_app_plan(ep, lang, base_url, durations, work, out_video, platform)
    words = pr[lang]
    beats = []
    for b in tpl["beats"]:
        b = json.loads(json.dumps(b))
        cam_t = b["camera"]["target"]
        b["camera"]["target"] = tpl.get("text_targets", {}).get(cam_t, {}).get(lang, cam_t)
        if b.get("highlight"):
            b["highlight"] = tpl.get("text_targets", {}).get(b["highlight"], {}).get(lang, b["highlight"])
        for a in b.get("actions", []):
            if a.get("stamp"):
                a["stamp"] = words["stamps"][a["stamp"]]
        b["caption"] = words["captions"][b["id"]].replace("GTA 6", "GTA\u00a06")  # never "GTA / 6" across lines
        var = pr.get("variant") or {}
        b["camera"]["zoom"] = round(b["camera"]["zoom"] * float(var.get("zoom", 1.0)), 3)
        beats.append(b)
    beats, lines, end_start, total = plan_timeline(beats, durations)
    for ln, text in zip(lines, words["lines"]):
        ln["text"] = text.replace("GTA 6", "GTA\u00a06")
    return {
        "url": base_url + tpl["page"][lang], "lang": lang, "viewport": list(VIEWPORT), "dpr": DPR, "fps": FPS,
        "duration": total, "safe": SAFE, "clock": "2026-11-30T12:00:00", "seed": tpl["seed"], "platform": platform,
        "watermark": DOMAIN,
        "beats": beats, "lines": lines[:-1] + [dict(lines[-1], text="")],  # the end card carries its own words
        "counter": {"labels": words["counter"], "y": 351, "start_kind": "found", "start_selector": "#vrme-count"},
        "end": _end_card(words, end_start, platform),
        "out": str(out_video), "report": str(work / "render-report.json"),
    }


def render(ep_path, lang, platform="youtube"):
    ep_path = Path(ep_path)
    ep = json.loads(ep_path.read_text())
    slug = ep["slug"]
    out_dir = ROOT / "output" / slug
    sfx = PLATFORMS[platform]["suffix"]
    work = out_dir / f"work-{lang}{sfx}"
    work.mkdir(parents=True, exist_ok=True)
    words = ep["promo"][lang]
    t0 = time.time()
    narr, voice, rate = tts_lines(words["lines"], lang, words, work, slug)
    with serve_site() as base:
        plan = build_plan(ep, lang, base, [d for _, d in narr], work, work / "video.mp4", platform)
        (work / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
        js = APP_RENDERER if TEMPLATES[ep["promo"]["template"]].get("engine") == "app" else RENDERER
        r = subprocess.run(["node", str(js), str(work / "plan.json")], capture_output=True, text=True, timeout=1800)
        if r.returncode:
            raise RuntimeError("renderer failed: " + (r.stderr or r.stdout)[-800:])
    taps = [a["t"] for b in plan["beats"] for a in b.get("actions", [])]
    audio = mix_audio(narr, plan["lines"], taps, plan["beats"], plan["end"]["start"], plan["duration"], work,
                      float((ep["promo"].get("variant") or {}).get("music", 0.15)))
    final = out_dir / f"{variant_name(slug, lang, platform)}.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(work / "video.mp4"), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    str(final)], check=True)
    # the gate's layout: timings (one per beat + end card), title/description, render manifest
    timings = [{"start": b["start"], "end": b["end"]} for b in plan["beats"]] + \
              [{"start": plan["end"]["start"], "end": plan["duration"]}]
    final.with_suffix(".timings.json").write_text(json.dumps(timings, indent=1))
    write_package(ep, lang, final, platform)
    if platform == "youtube":  # the gate's render manifest belongs to the YouTube file only
        from . import renderdeps
        renderdeps.write(final, ep, "short", lang)
    seconds = round(time.time() - t0, 1)
    meta = {"lang": lang, "platform": platform, "voice": voice, "rate": rate, "render_seconds": seconds, "cost_usd": 0,
            "plan": str((work / "plan.json").relative_to(ROOT)), "report": str((work / "render-report.json").relative_to(ROOT))}
    (out_dir / f"promo-render-{lang}{sfx}.json").write_text(json.dumps(meta, indent=1))
    return final, plan, meta


def write_package(ep, lang, video, platform="youtube"):
    if platform != "youtube":  # Instagram / TikTok: the caption the owner pastes (links there aren't clickable)
        cap = ((ep.get("social") or {}).get(lang) or {}).get(platform, "")
        video.with_suffix(".txt").write_text("CAPTION\n" + cap + "\n")
        return
    if lang == "es":
        es = ep.get("short_es") or {}
        title, desc = es.get("title"), es.get("description", "")
        tail = ["Vice Replay es un canal de fans, no afiliado con Rockstar Games.",
                "🇺🇸 Vice Replay in English: https://www.youtube.com/@ViceReplayTV-q8s"]
    else:
        title, desc = ep.get("short_title"), ep.get("short_description", "")
        tail = ["Vice Replay is a fan channel, not affiliated with Rockstar Games.",
                "🇪🇸 Vice Replay en Español: https://www.youtube.com/@vicereplayes"]   # the spelling final_description looks for
    tags = " ".join("#" + t for t in (ep.get("hashtags") or ["GTA6"]))
    from . import sitelinks  # the counted link to the page the video shows (/v/<slug>/, typed or copied)
    link = sitelinks.line(ep, lang)
    if link and link.split(": ", 1)[-1] in (desc or ""):
        link = None
    video.with_suffix(".txt").write_text("\n".join(["TITLE", title or "", "", "DESCRIPTION", desc, "", *([link, ""] if link else []),
                                                     *tail, "", tags]))


# ---------------------------------------------------------------------------------------------- QA
def _filters(video):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0.1:pix_th=0.06,freezedetect=n=0.002:d=0.8",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    black = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    fe = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    return black, list(zip(fs, fe + [None] * (len(fs) - len(fe))))


def _motion(video, a=0.0, b=0.5):
    """Mean absolute pixel difference between two frames (0-255)."""
    import numpy as np
    def grab(t):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(video), "-frames:v", "1", "-vf", "scale=270:480,format=gray",
                            "-f", "rawvideo", "-"], capture_output=True)
        return np.frombuffer(r.stdout, dtype=np.uint8).astype(float)
    x, y = grab(a), grab(b)
    return float(np.mean(np.abs(x - y))) if x.size and x.size == y.size else 0.0


def _transcribe(video, lang):
    try:
        import soundfile as sf
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    wav = Path(video).with_name(Path(video).stem + f".qa-{lang}.16k.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-ar", "16000", "-ac", "1", str(wav)], check=True)
    a, _ = sf.read(str(wav), dtype="float32")
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(a, language=lang)
    wav.unlink(missing_ok=True)
    return " ".join(s.text.strip() for s in segs)


def qa(ep_path, lang, plan=None, live=True, platform="youtube"):
    """Every promo check. Returns {"status": PASS|FAIL, "checks": [...]}; written next to the video."""
    ep = json.loads(Path(ep_path).read_text())
    slug, words = ep["slug"], ep["promo"][lang]
    sfx = PLATFORMS[platform]["suffix"]
    video = ROOT / "output" / slug / f"{variant_name(slug, lang, platform)}.mp4"
    work = video.parent / f"work-{lang}{sfx}"
    plan = plan or json.loads((work / "plan.json").read_text())
    rep = json.loads((work / "render-report.json").read_text())
    C = []

    def add(name, ok, detail, level="fail"):
        C.append({"check": name, "status": "pass" if ok else level, "detail": detail})

    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt"
                         ":format=duration", "-of", "json", str(video)], capture_output=True, text=True)
    j = json.loads(pr.stdout)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    dur = float(j["format"]["duration"])
    fps = eval(v["r_frame_rate"])
    add("format", (v["width"], v["height"], v["codec_name"], v["pix_fmt"]) == (1080, 1920, "h264", "yuv420p") and abs(fps - 30) < 0.01,
        f"{v['width']}x{v['height']} {v['codec_name']} {v['pix_fmt']} {fps:.0f} fps (native: page filmed at {VIEWPORT[0]}x{VIEWPORT[1]} CSS px x DPR {DPR})")
    add("audio stream", any(s["codec_type"] == "audio" for s in j["streams"]), "AAC 48 kHz stereo")
    tpl = TEMPLATES[ep["promo"]["template"]]
    lo, hi = (15.0, 21.0) if lang == "es" else (15.0, 20.0)
    if tpl.get("engine") == "app":
        hi = 25.0                                      # five steps, each shown working
    add("length", lo <= dur <= hi, f"{dur:.2f} s (target {lo:.0f}-{hi:.0f} s)", "fail" if not 12 <= dur <= (27 if tpl.get("engine") == "app" else 25) else "warn")
    i, tp = loudness(video)
    add("loudness", i is not None and abs(i - LUFS) <= 1.0, f"{i} LUFS integrated (target {LUFS} ±1)")
    add("true peak", tp is not None and tp <= -1.0, f"{tp} dBTP (ceiling -1.0)")
    black, freezes = _filters(video)
    add("black frames", not black, "none" if not black else f"{black}")
    end_start = plan["end"]["start"]
    bad_freeze = [(s, e) for s, e in freezes if not (s >= end_start - 0.1) and ((e or dur) - s) > 0.8]
    add("frozen picture", not bad_freeze, "the picture keeps moving" if not bad_freeze else f"frozen {bad_freeze}", "warn")
    end_len = dur - end_start
    add("end card length", end_len <= 3.4, f"{end_len:.2f} s (animated: URL pop + pulse, fades in)", "warn")
    first = min((a["t"] for b in plan["beats"] for a in b.get("actions", [])), default=99)
    mot = _motion(video, 0.0, 0.6)
    add("opening", first <= 0.6 and mot > 1.0, f"first real tap at {first:.2f} s; picture change 0-0.6 s = {mot:.1f}/255")
    add("safe zone", not rep["safe_violations"], "every caption, counter, stamp and end-card line inside y 288-1248 px, "
        "clear of the right-hand buttons" if not rep["safe_violations"] else json.dumps(rep["safe_violations"][:3]))
    add("text size", rep["min_overlay_px"] >= 36 and rep["min_site_px"] >= 42,
        f"smallest overlay text {rep['min_overlay_px']:.0f} px, smallest framed website text {rep['min_site_px']:.0f} px "
        f"(camera zoom {rep['zoom'][0]:.2f}-{rep['zoom'][1]:.2f})")
    reads = [a for a in rep["actions"] if a.get("reads")]
    taps = [a for a in rep["actions"] if a.get("type") != "read"]
    add("real interactions", len(taps) >= tpl.get("min_actions", 5) and len(reads) >= tpl.get("min_reads", 4),
        f"{len(taps)} real taps/selections on the site build; counters read from the page: "
        + ", ".join(f"{a['reads'][0]}/{a['reads'][1]}" for a in reads))
    if tpl.get("engine") == "app":                     # Dec 28 review: the stamp and the lit window must be the site's own
        got, win = [a["reads"][0] for a in reads], rep.get("window") or {}
        add("mark really counted", got == [rep["seeded"] + 1] and win.get("after") == win.get("before", 0) + 1,
            f"{rep['seeded']} spots found before the tap, {got} after; windows lit in the city {win.get('before')} -> {win.get('after')}")
        link = re.search(r"https://vicereplay\.com(/v/[\w-]+/)", ep.get("short_description" if lang == "en" else "") or
                         (ep.get("short_es") or {}).get("description", ""))
        there = bool(link) and (SITE / link.group(1).strip("/") / "index.html").exists()
        add("description link", there, f"{link.group(1) if link else 'no counted link'}: " + ("in the site build" if there else
            "missing (python -m studio.sitelinks build, then release the site before posting)"))
    shown = [b["caption"] for b in plan["beats"]] + [l["text"] for l in plan["lines"] if l.get("text")] + \
        list(words["stamps"].values()) + list((words.get("counter") or {}).values()) + \
        [plan["end"][k] for k in ("tagline", "free_text", "legal")] + ([plan["end"]["bio"]] if plan["end"].get("bio") else [])
    lp = language_problems(shown, lang)
    add("language (screen)", not lp, "every on-screen word is " + ("Spanish" if lang == "es" else "English") if not lp else "; ".join(lp[:3]))
    add("language (interface)", plan["url"].endswith(TEMPLATES[ep["promo"]["template"]]["page"][lang]),
        f"filmed {TEMPLATES[ep['promo']['template']]['page'][lang]} (the {'Spanish' if lang == 'es' else 'English'} page)")
    claims = [t for t in shown + words["lines"] if t != plan["end"]["legal"] and FORBIDDEN.search(t or "")]
    add("claims", not claims, "no '100%', 'official', 'complete the game' or endorsement wording" if not claims else f"{claims}")
    add("not affiliated", "rockstar" in plan["end"]["legal"].lower(), plan["end"]["legal"])
    hidden = [c for c in rep.get("controls", []) if c["hidden_by"]]
    add("controls visible", rep.get("controls") is not None and not hidden and len(rep.get("controls", [])) >= 5,
        f"{len(rep.get('controls', []))} tapped controls fully on screen, none under the caption band, counter, subtitle or "
        "watermark at the moment they're tapped" if not hidden else json.dumps(hidden[:3]))
    hh = [h for h in rep.get("highlights", []) if h["hidden_by"]]
    add("highlights visible", not hh, f"{len(rep.get('highlights', []))} highlighted page elements unobstructed" if not hh
        else json.dumps(hh[:3]))
    wm = rep.get("boxes", {}).get("wm")
    add("watermark", bool(wm), f"'{plan.get('watermark')}' on every frame inside the safe zone" if wm else "missing")
    bio_box = "end-bio" in rep.get("boxes", {})
    want_bio = PLATFORMS[platform]["bio"] and bool(words["end"].get("bio"))
    add("link-in-bio CTA", bio_box == want_bio,
        (f"'{words['end'].get('bio')}' on the end card ({platform}: profile link active)" if want_bio else
         f"no 'link in bio' ({platform}: no active profile link; the typed URL carries the CTA)") if bio_box == want_bio
        else f"bio CTA {'missing' if want_bio else 'shown where there is no bio link'}")
    url = plan["end"]["url_text"]
    path = "/" + url.split("/", 1)[1] if "/" in url else "/"
    want_es = lang == "es"
    local = (SITE / path.strip("/") / "index.html").exists() if path != "/" else (SITE / "index.html").exists()
    status = None
    if live:
        try:
            import urllib.request
            status = urllib.request.urlopen(urllib.request.Request("https://" + url.rstrip("/") + "/", method="HEAD"), timeout=15).status
        except Exception as e:  # noqa: BLE001
            status = f"unreachable ({type(e).__name__})"
    add("destination", local and (path.startswith("/es/") == want_es) and (status in (None, 200)),
        f"{url}: page exists in the site build, language {'es' if path.startswith('/es/') else 'en'}, live: {status}")
    heard = _transcribe(video, lang)
    if heard is None:
        add("narration", False, "faster-whisper not installed", "warn")
    else:
        e = wer(norm(" ".join(words["lines"])), norm(heard))
        add("narration", e <= 0.15, f"{round(100 * e)}% word error vs the script; heard: {heard!r}")
        # brand: "vise"/"vice" sound the same in English; Spanish may write a trilled "rr". Pronunciation is judged on the
        # voice track alone (hard check); in the final mix Whisper's spelling of a non-dictionary word drifts, so a miss
        # there is a warning that asks for a human listen, never a silent pass
        brand = re.compile(r"v[iy][cs]e ?r+[eiy]?pl[ae]y")
        stem = sorted(work.glob("n*.wav"))[-1:] if work.exists() else []
        stem_heard = _transcribe(stem[0], lang) if stem else None
        add("brand pronunciation", bool(stem_heard and brand.search(stem_heard.lower().replace(" ", ""))),
            f"voice track of the closing line heard as {stem_heard!r}")
        mix_ok = bool(brand.search(heard.lower().replace(" ", "")))
        add("brand in final mix", mix_ok, "recognised in the mixed audio" if mix_ok else
            f"Whisper spelled it {re.findall(r'v[a-z]*e[a-z]*\\.com|v[a-z]+\\.com', heard.lower())}: human listen recommended", "warn")
        if lang == "es":
            add("homophones", "cincuenta" not in heard.lower(), "no 'sin cuenta' → 'cincuenta' confusion")
    res = {"status": "FAIL" if any(c["status"] == "fail" for c in C) else "PASS", "lang": lang, "video": str(video.relative_to(ROOT)),
           "duration": round(dur, 2), "loudness": i, "true_peak": tp, "checks": C}
    (video.parent / f"promo-qa-{lang}{sfx}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


# ---------------------------------------------------------------------------------------------- tracking
TRACK = ROOT / "content" / "learn" / "promo-tracking.json"
CHECKPOINTS = (("24h", 24), ("72h", 72), ("7d", 168))
# Impl 002.3 (Dec 6): a reading more than half the checkpoint's age late (min 3 h) doesn't fill it: TikTok read at 7 d
# would otherwise also fill the never-read 72 h checkpoint with 7-day numbers.
MAX_LATE = 0.5


def _match(title, wants):
    n = lambda x: re.sub(r"[^a-z0-9áéíóúñ]+", " ", (x or "").lower()).strip()  # noqa: E731
    return any(w and n(w) in n(title) for w in wants)


def _youtube_posts(ep):
    """Our promo on each YouTube channel, found by title among the recent uploads (the owner posts by hand)."""
    from .youtube_upload import req, token
    from . import youtube_es as y
    found = {}
    for key, tok, titles in (
            ("youtube-en", lambda: token(), [ep.get("short_title"), (ep.get("posted_titles") or {}).get("youtube-en")]
             + (ep.get("short_title_options") or [])),
            ("youtube-es", lambda: y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV),
             [(ep.get("short_es") or {}).get("title"), (ep.get("posted_titles") or {}).get("youtube-es")]
             + ((ep.get("short_es") or {}).get("title_options") or []))):
        try:
            t = tok()
            ch, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true", t)
            up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
            r, _ = req("GET", "https://youtube.googleapis.com/youtube/v3/playlistItems?part=snippet&maxResults=25&playlistId=" + up, t)
            for it in r.get("items", []):
                if _match(it["snippet"]["title"], titles):
                    vid = it["snippet"]["resourceId"]["videoId"]
                    v, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status,statistics,snippet&id={vid}", t)
                    v = v["items"][0]
                    stats = {k: int(x) for k, x in v.get("statistics", {}).items() if k in ("viewCount", "likeCount", "commentCount")}
                    try:
                        from . import retention
                        rows = retention.report(t, metrics="views,engagedViews,averageViewDuration,averageViewPercentage,subscribersGained",
                                                dimensions="video", filters=f"video=={vid}")
                        stats.update({k: rows[0][k] for k in rows[0] if k != "video"} if rows else {})
                    except Exception as e:  # noqa: BLE001 - Analytics lags ~1-2 days; never report missing as zero
                        stats["analytics"] = f"unavailable ({type(e).__name__})"
                    found[key] = {"id": vid, "url": f"https://youtube.com/shorts/{vid}", "posted_at": v["snippet"]["publishedAt"],
                                  "public": v["status"]["privacyStatus"] == "public", "metrics": stats}
                    break
        except (Exception, SystemExit) as e:  # noqa: BLE001
            found.setdefault(key, {"error": f"{type(e).__name__}: {str(e)[:120]}"})
    return found


def _instagram_posts(ep):
    from .instagram_upload import call
    from . import ig_stats
    import os
    found = {}
    try:
        uid = os.environ.get("IG_USER_ID", "17841454790873754")
        r = call("GET", f"{uid}/media", {"fields": "id,caption,timestamp,permalink,media_type", "limit": "30"})
        for m in r.get("data", []):
            cap = m.get("caption") or ""
            for lang in ("en", "es"):
                hook = ep["promo"][lang]["captions"]["hook"]
                if f"instagram-{lang}" not in found and _match(cap, [hook]):
                    found[f"instagram-{lang}"] = {"id": m["id"], "url": m.get("permalink"), "posted_at": m.get("timestamp"),
                                                  "metrics": ig_stats.insights(m)}
    except (Exception, SystemExit) as e:  # noqa: BLE001
        found["instagram"] = {"error": f"{type(e).__name__}: {str(e)[:120]}"}
    return found


def site_visits():
    """Page views of the pages and counted links these videos point to, rolling 7 days (Cloudflare Web Analytics via
    studio.webstats, read-only). Unreadable = 'unavailable', never 0; includes the owner's own visits."""
    from . import webstats
    paths = ["/progress/", "/es/progreso/", "/links/", "/v/ig/", "/v/gta6-tracker-promo/", "/v/gta6-tracker-promo-es/"]
    d = webstats.safe_fetch(7)
    if d["status"] != "ok":
        return {"status": d["status"], "paths": paths}
    seen, full = d["pages"], not d["pages_truncated"]   # every viewed page listed: a missing path really had 0
    est = "" if d["exact"] else ", ESTIMATE (Cloudflare sampled)"
    return {"status": f"ok (rolling 7 d to {d['to_utc']}{est}; includes the owner's own visits)",
            "paths": {p: ({"page_views": seen[p][0], "visits": seen[p][1]} if p in seen else
                          {"page_views": 0, "visits": 0} if full else "unavailable (beyond the top pages read)")
                      for p in paths}}


def site_window(key, start, end, store):
    """Website numbers for one posted promo in [start, end) (owner Nov 29: funnel per checkpoint; arrivals and moves
    between our own pages kept apart, platforms' automatic link checks shown apart). Tracker interactions come from
    the aggregate /e/ counts once they exist; until then 'unavailable'."""
    from . import webquality, webstats
    lang = "es" if key.endswith("-es") else "en"
    tracker = "/es/progreso/" if lang == "es" else "/progress/"
    w = webstats.window(store, start, end)
    pg = w["pages"].get(tracker, {})
    out = {"window_utc": [w["from_utc"], w["to_utc"]], "complete": w["covered"],
           "tracker_page": {"path": tracker, "arrivals_raw": pg.get("arrivals", 0), "arrivals_likely_human": pg.get("arrivals_likely_human", 0),
                            "from_our_pages_raw": pg.get("internal", 0), "from_our_pages_likely_human": pg.get("internal_likely_human", 0),
                            "arrivals_by_source": pg.get("by_source", {}), "came_from": pg.get("from_pages", {})}}
    link = f"/v/gta6-tracker-promo{'-es' if lang == 'es' else ''}/"
    out["promo_link"] = dict(webquality.link_clicks(store, link, start, end), path=link)
    if key.startswith("instagram"):
        out["bio_link"] = dict(webquality.link_clicks(store, "/v/ig/", start, end), path="/v/ig/",
                               note="all Instagram bio taps in the window, not only this post's viewers")
    ev = {k: v for k, v in w["events"].items()}
    out["tracker_interactions"] = ev if ev else "unavailable (no event counts in this window)"
    return out


def track(ep_path, record=None):
    """Snapshot every posted promo; fill the 24 h / 72 h / 7 d checkpoint once each post reaches that age (the actual
    age is stored, so a late reading is visible). `record` = (key, {metric: value}) for numbers read elsewhere, e.g.
    TikTok through the read-only Windsor connector (owner posts TikTok by hand)."""
    import datetime as dt
    ep = json.loads(Path(ep_path).read_text())
    data = json.loads(TRACK.read_text()) if TRACK.exists() else {"slug": ep["slug"], "posts": {}}
    now = dt.datetime.now(dt.timezone.utc)
    seen = {**_youtube_posts(ep), **_instagram_posts(ep)}
    if record:
        key, metrics = record
        prev = data["posts"].get(key, {})
        seen[key] = {**prev, **{k: v for k, v in metrics.items() if k in ("url", "posted_at")},
                     "metrics": {k: v for k, v in metrics.items() if k not in ("url", "posted_at")}}
    web = site_visits()
    from . import webstats
    try:
        store, _ = webstats.update(3)
    except webstats.Unavailable:
        store = None
    lines = []
    for key, post in sorted(seen.items()):
        if "posted_at" not in post:
            data["posts"].setdefault(key, {}).update({k: v for k, v in post.items() if k == "error"})
            continue
        rec = data["posts"].setdefault(key, {"checkpoints": {}})
        rec.update({k: post[k] for k in ("id", "url", "posted_at", "public") if k in post})
        posted = dt.datetime.fromisoformat(post["posted_at"].replace("Z", "+00:00"))
        site_now = site_window(key, posted, now, store) if store else web
        rec["latest"] = {"at": now.isoformat(timespec="minutes"), "metrics": post.get("metrics", {}), "website": site_now}
        age = (now - posted).total_seconds() / 3600
        for name, hours in CHECKPOINTS:
            if age >= hours and name not in rec["checkpoints"]:
                if age - hours > max(3, hours * MAX_LATE):  # Impl 002.3: a much later reading is not that checkpoint
                    rec["checkpoints"][name] = {"age_h": round(age, 1), "late_h": round(age - hours, 1),
                                                "missed": f"first reading at {age:.0f} h: the {name} number is unavailable "
                                                          "(never back-filled from a later reading)"}
                    lines.append(f"{key} {name}: MISSED (first reading at {age:.0f} h)")
                    continue
                site_cp = site_window(key, posted, posted + dt.timedelta(hours=hours), store) if store else web
                rec["checkpoints"][name] = {"age_h": round(age, 1), "late_h": round(age - hours, 1), "metrics": post.get("metrics", {}),
                                            "website": site_cp}
                lines.append(f"{key} {name} (at {age:.0f} h): {json.dumps(post.get('metrics', {}), ensure_ascii=False)}")
    for key in ("youtube-en", "youtube-es", "instagram-en", "instagram-es", "tiktok-en", "tiktok-es"):
        if key not in data["posts"] or "posted_at" not in data["posts"][key]:
            lines.append(f"{key}: not posted yet (or not found by title/caption)")
    TRACK.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(lines) if lines else "no new checkpoint reached")
    print(f"website: {web['status']}")
    return data


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["render", "qa", "formats", "track"])
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--lang", choices=["en", "es"], action="append")
    ap.add_argument("--offline", action="store_true", help="QA without the live destination check")
    ap.add_argument("--platform", choices=list(PLATFORMS), action="append",
                    help="youtube (also TikTok: no bio link there) and/or instagram (adds 'Link in bio')")
    ap.add_argument("--record", nargs="+", metavar="KEY=VALUE",
                    help="track: numbers read elsewhere, e.g. --record tiktok-en posted_at=2026-11-30T15:00:00Z views=812 url=...")
    a = ap.parse_args(argv)
    if a.cmd == "track":
        rec = None
        if a.record:
            key, *kv = a.record
            rec = (key, {k: (int(v) if v.isdigit() else v) for k, v in (x.split("=", 1) for x in kv)})
        track(a.episode, rec)
        return 0
    if a.cmd == "formats":
        for f in FORMATS:
            print(f"{f['id']:18} {f['status']:28} {f['name']}: {f['value']} ({f['page']})")
        return 0
    langs = a.lang or ["en", "es"]
    worst = 0
    for platform in a.platform or ["youtube"]:
        for lang in langs:
            worst = max(worst, _run_one(a, lang, platform))
    return worst


def _run_one(a, lang, platform):
    plan, tag = None, f"{lang}/{platform}"
    if a.cmd == "render":
        video, plan, meta = render(a.episode, lang, platform)
        print(f"{tag}: rendered {video.relative_to(ROOT)} in {meta['render_seconds']} s (cost $0)")
    res = qa(a.episode, lang, plan, live=not a.offline, platform=platform)
    print(f"{tag}: QA {res['status']} ({res['duration']} s, {res['loudness']} LUFS, {res['true_peak']} dBTP)")
    for c in res["checks"]:
        if c["status"] != "pass":
            print(f"   {c['status'].upper()} {c['check']}: {c['detail']}")
    return int(res["status"] == "FAIL")


if __name__ == "__main__":
    sys.exit(main())
