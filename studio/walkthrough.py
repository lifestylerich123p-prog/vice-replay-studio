"""Longer 16:9 website tutorials filmed from the real site (owner Nov 29, "Website traffic, audience conversion and
revenue" #5: "one original, low-cost longer tutorial as an experiment... 2-5 minutes... original narration, screen
recordings and useful demonstrations... separate English and Spanish versions... do not disrupt the Shorts schedule").

    python -m studio.walkthrough render episodes/gta6-map-walkthrough.json [--lang en|es]
    python -m studio.walkthrough qa episodes/gta6-map-walkthrough.json [--lang en|es]
    python -m studio.walkthrough publish episodes/<slug>.json --lang en --at "2026-11-30 07:00"   # ET; owner-approved only

Why a long video at all: Shorts description links can't be clicked; a long video's description links can, so this is
the measured test of "YouTube -> website" (campaign paths /v/map-yt-en/, /v/map-yt-es/; the end card's spoken
short path vicereplay.com/map is counted on its own, see studio.sitelinks.TYPED). Free local voices only (Kokoro
English, Piper Spanish, cached in media/voice-local); no Everygen, no paid generation. Posting is the owner's (manual);
nothing here books a slot or uploads.
"""
import argparse
import json
import re
import subprocess
from pathlib import Path

from . import promo

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
VIEWPORT, DPR, FPS = (1024, 576), 1.875, 30          # 1920 x 1080 native
# no "official": here it truthfully names Rockstar's own map; completion / endorsement claims stay forbidden
FORBIDDEN = re.compile(r"(\b100 ?%|\bcomplete the game\b|\bcompleta(r)? el juego\b|\bendorsed\b|\bcertified\b|"
                       r"\bcertificad[oa]\b|(?<!not )\baffiliated with rockstar|(?<!sin relación con )(?<!no )\bafiliad[oa] a rockstar)", re.I)

MAP = "#vrmap"
LEG = ".vrlegend"
WALKS = {
    "map": {
        "about": "Interactive map walkthrough: zoom, search, sources, mark found, save, layers, chapter, next unfound, "
                 "today's spot, progress page, end card.",
        "page": {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"},
        "progress": {"en": "/progress/", "es": "/es/progreso/"},
        "search": {"en": "shoe", "es": "zapatos"},
        "seed": ["egg-tower", "dexters-apartment", "cool-dog-on-a-jet-ski", "rideout-customs", "euroform-automotive",
                 "capri-classic", "paul-walkers-car", "alligators", "giant-crab"],
        "counter": f"{LEG} .vrprog .vrcount",
        "beats": [
            {"id": "intro", "min": 6, "camera": {"target": "#interactive-map", "offset": 10},
             "actions": [{"at": 0.6, "type": "click", "selector": ".leaflet-control-zoom-in"}]},
            {"id": "zoom", "min": 6, "camera": {"target": "#interactive-map", "offset": 10},
             "actions": [{"at": 0.5, "type": "click", "selector": ".leaflet-control-zoom-in"},
                         {"at": 1.6, "type": "click", "selector": ".leaflet-control-zoom-in"}]},
            {"id": "search", "min": 7, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.6, "type": "type", "selector": f"{LEG} .vrsearch", "text": "{search}", "cps": 6}],
             "probe": {"at": -0.2, "counter": f"{LEG} .vrprog .vrcount"}},
            {"id": "popup", "min": 5, "camera": {"target": MAP, "offset": 40}, "highlight": ".leaflet-popup-content-wrapper",
             "actions": []},
            # Save first: Mark found closes the popup (site/assets/vr-map.js)
            {"id": "save", "min": 6, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.7, "type": "click", "selector": ".leaflet-popup-content .vrfav"}]},
            {"id": "found", "min": 6, "camera": {"target": MAP, "offset": 40}, "highlight": f"{LEG} .vrprog",
             "actions": [{"at": 0.7, "type": "click", "selector": ".leaflet-popup-content [data-found]"}],
             "probe": {"at": -0.2, "counter": f"{LEG} .vrprog .vrcount"}},
            {"id": "hide", "min": 5, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.7, "type": "click", "selector": f"{LEG} input[data-hide]"}]},
            {"id": "next", "min": 5, "camera": {"target": MAP, "offset": 40},
             # the search box still holds the earlier query, which hides every other pin: empty it first
             "actions": [{"at": 0.2, "type": "clear", "selector": f"{LEG} .vrsearch"},
                         {"at": 0.9, "type": "click", "selector": f"{LEG} [data-next]"}]},
            {"id": "share", "min": 5, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.8, "type": "click", "selector": ".leaflet-popup-content [data-copy]"}]},
            {"id": "today", "min": 5, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.6, "type": "click", "selector": f"{LEG} .vrtoday"}]},
            {"id": "layers", "min": 7, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.5 + 0.4 * i, "type": "click", "selector": f'{LEG} input[data-cat="{c}"]'}
                         for i, c in enumerate(("places", "eggs", "cars", "mods", "shops"))]},
            {"id": "chapter", "min": 6, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.7, "type": "select", "selector": f"{LEG} select[data-chap]", "value": "1"}]},
            {"id": "progress", "min": 7, "camera": {"target": "{progress_link}", "offset": 220},
             "highlight": "{progress_link}", "actions": []},
        ],
    },
}


PHONE = {"viewport": [1536, 864], "dpr": 1.25, "w": 390, "h": 800, "left": 250}   # 1920 x 1080 native
SEED = ["egg-tower", "dexters-apartment", "cool-dog-on-a-jet-ski", "rideout-customs", "euroform-automotive",
        "capri-classic", "paul-walkers-car", "alligators", "giant-crab"]
WALKS["progress"] = {
    "about": "Progress tutorial (owner Nov 29): map on desktop (search, save, mark found, hide found, nearest unfound, "
             "route, chapter), the progress page (categories + what's left, vehicles, backup), then the same on a phone.",
    "search": {"en": "shoe", "es": "zapatos"},
    "progress": {"en": "/progress/", "es": "/es/progreso/"},
    "segments": [
        {"id": "map", "device": "desktop", "page": {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"},
         "seed": SEED, "beats": [
            {"id": "intro", "min": 6, "camera": {"target": "#interactive-map", "offset": 10},
             "actions": [{"at": 0.6, "type": "click", "selector": ".leaflet-control-zoom-in"}]},
            {"id": "search", "min": 7, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.5, "type": "type", "selector": f"{LEG} .vrsearch", "text": "{search}", "cps": 6}],
             "probe": {"at": -0.2, "counter": f"{LEG} .vrprog .vrcount"}},
            {"id": "popup", "min": 7, "camera": {"target": MAP, "offset": 40}, "highlight": ".leaflet-popup-content-wrapper", "actions": []},
            {"id": "save", "min": 5, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.6, "type": "click", "selector": ".leaflet-popup-content .vrfav"}]},
            {"id": "found", "min": 6, "camera": {"target": MAP, "offset": 40}, "highlight": f"{LEG} .vrprog .vrcount",
             "actions": [{"at": 0.6, "type": "click", "selector": ".leaflet-popup-content [data-found]"}],
             "probe": {"at": -0.2, "counter": f"{LEG} .vrprog .vrcount"}},
            {"id": "hide", "min": 6, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.6, "type": "click", "selector": f"{LEG} input[data-hide]"}]},
            {"id": "nearest", "min": 6, "camera": {"target": MAP, "offset": 40},
             "actions": [{"at": 0.2, "type": "clear", "selector": f"{LEG} .vrsearch"},
                         {"at": 0.9, "type": "click", "selector": f"{LEG} [data-nearest]"}]},
            {"id": "route", "min": 7, "camera": {"target": MAP, "offset": 40}, "highlight": f"{LEG} .vrroute",
             "actions": [{"at": 0.6, "type": "click", "selector": f"{LEG} [data-route]"}]},
            {"id": "chapter", "min": 7, "camera": {"target": f"{LEG} select[data-chap]", "offset": 300},
             "actions": [{"at": 0.3, "type": "reveal", "selector": f"{LEG} select[data-chap]"},
                         {"at": 0.9, "type": "select", "selector": f"{LEG} select[data-chap]", "value": "1"}]},
        ]},
        {"id": "tracker", "device": "desktop", "page": {"en": "/progress/", "es": "/es/progreso/"},
         "seed": SEED + ["flip-flop-house-shoe-store"], "beats": [
            {"id": "page", "min": 6, "camera": {"target": "h1", "offset": 80}, "highlight": ".vrme-score", "actions": []},
            {"id": "cats", "min": 8, "camera": {"target": "#vrme-cats", "offset": 120},
             "actions": [{"at": 0.8, "type": "click", "selector": "#vrme-cats details summary"}]},
            {"id": "vehicles", "min": 6, "camera": {"target": ".vrme-own", "offset": 260},
             "actions": [{"at": 0.7, "type": "click", "selector": ".vrme-own"}]},
            {"id": "backup", "min": 6, "camera": {"target": "#vrme-export", "offset": 300}, "highlight": "#vrme-export", "actions": []},
        ]},
        {"id": "phone", "device": "phone", "page": {"en": "/progress/", "es": "/es/progreso/"},
         "seed": SEED + ["flip-flop-house-shoe-store"], "beats": [
            {"id": "phone", "min": 7, "camera": {"target": ".vrme-how", "offset": 60}, "highlight": ".vrme-how", "actions": []},
            {"id": "phonemark", "min": 7, "camera": {"target": "#vrme-next", "offset": 140},
             "actions": [{"at": 0.8, "type": "click", "selector": "#vrme-next .vrme-mark"}]},
            {"id": "awake", "min": 7, "camera": {"target": "#vrme-awake", "offset": 300}, "highlight": "#vrme-awake", "actions": []},
            {"id": "privacy", "min": 6, "camera": {"target": "h1", "offset": 20}, "highlight": ".lede", "actions": []},
        ]},
    ],
}


def _fill(x, subs):
    if isinstance(x, str):
        for k, v in subs.items():
            x = x.replace("{" + k + "}", v)
        return x
    if isinstance(x, list):
        return [_fill(v, subs) for v in x]
    if isinstance(x, dict):
        return {k: _fill(v, subs) for k, v in x.items()}
    return x


def segments_of(tpl):
    """A template is either one page ("page" + "beats") or several ("segments"), each filmed on its own."""
    if "segments" in tpl:
        return tpl["segments"]
    return [{"id": "main", "device": "desktop", "page": tpl["page"], "seed": tpl["seed"], "beats": tpl["beats"]}]


def build_plan(ep, lang, base_url, durations, work, out_video):
    """One timeline for the whole video (narration sets it), split into one render plan per segment."""
    w = ep["walkthrough"][lang]
    tpl = WALKS[ep["walkthrough"]["template"]]
    subs = {"search": tpl["search"][lang], "progress_link": f'a[href="{tpl["progress"][lang]}"]'}
    segs = [dict(sg, beats=_fill(sg["beats"], subs)) for sg in segments_of(tpl)]
    beats_t = [b for sg in segs for b in sg["beats"]]
    beats, lines, end_start, total = promo.plan_timeline(beats_t, durations, lead=0.3, gap=1.1, end_tail=2.2)
    for b, raw in zip(beats, beats_t):
        b["caption"] = w["captions"][b["id"]].replace("GTA 6", "GTA\u00a06")
        b["chapter"] = w["chapters"][b["id"]]
        if raw.get("probe"):
            b["probe"] = dict(raw["probe"], at=(b["end"] - b["start"]) + raw["probe"]["at"])
    end = {"start": end_start, "url": w["end"]["url"], "url2": w["end"]["url2"], "free": w["end"]["free"], "legal": w["end"]["legal"]}
    plans, i = [], 0
    for k, sg in enumerate(segs):
        mine = beats[i:i + len(sg["beats"])]
        i += len(sg["beats"])
        t0 = mine[0]["start"]
        last = k == len(segs) - 1
        t1 = total if last else mine[-1]["end"]
        shifted = [dict(b, start=round(b["start"] - t0, 3), end=round(b["end"] - t0, 3),
                        actions=[dict(a, t=round(a["t"] - t0, 3)) for a in b["actions"]]) for b in mine]
        phone = sg["device"] == "phone"
        plans.append({
            "segment": sg["id"], "offset": round(t0, 3), "url": base_url + sg["page"][lang], "lang": lang,
            "viewport": PHONE["viewport"] if phone else list(VIEWPORT), "dpr": PHONE["dpr"] if phone else DPR, "fps": FPS,
            "phone": {"w": PHONE["w"], "h": PHONE["h"], "left": PHONE["left"]} if phone else None,
            "duration": round(t1 - t0, 3), "clock": "2026-11-30T12:00:00", "seed": {"found": sg["seed"]},
            "beats": shifted, "watermark": "vicereplay.com",
            "end": dict(end, start=round(end_start - t0, 3)) if last else dict(end, start=1e9),
            "out": str(work / f"seg-{k}-{sg['id']}.mp4"), "report": str(work / f"seg-{k}-report.json")})
    return {"segments": plans, "beats": beats, "lines": lines, "end": end, "duration": total,
            "out": str(out_video), "report": str(work / "render-report.json")}


def chapters(plan, ep, lang):
    """YouTube chapters from the real beat times (first at 0:00, each 10 s or longer: short beats merge forward)."""
    marks, last = [], None
    for b in plan["beats"]:
        label = ep["walkthrough"][lang]["chapter_titles"].get(b["id"])
        if not label:
            continue
        if last is not None and b["start"] - last < 10:
            continue
        marks.append((0.0 if not marks else b["start"], label))
        last = b["start"] if marks[-1][0] else 0.0
    if plan["end"]["start"] - (last or 0) >= 10:
        marks.append((plan["end"]["start"], ep["walkthrough"][lang]["chapter_titles"]["end"]))
    return "\n".join(f"{int(t // 60)}:{int(t % 60):02d} {lab}" for t, lab in marks)


def render(ep_path, lang):
    ep = json.loads(Path(ep_path).read_text())
    slug = ep["slug"]
    work = OUT / slug / f"work-{lang}"
    work.mkdir(parents=True, exist_ok=True)
    w = ep["walkthrough"][lang]
    narr, voice, rate = promo.tts_lines(w["lines"], lang, w, work, slug=slug)
    durations = [d for _p, d in narr]
    video = OUT / slug / f"{slug}-{lang}.mp4"
    silent = work / "video.mp4"
    with promo.serve_site() as base:
        plan = build_plan(ep, lang, base, durations, work, silent)
        (work / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False))
        for k, sp in enumerate(plan["segments"]):
            f = work / f"seg-{k}-plan.json"
            f.write_text(json.dumps(sp, indent=1, ensure_ascii=False))
            key = work / f"seg-{k}-plan.key"          # same plan (port aside) + files present = reuse the segment
            sig = json.dumps(sp, sort_keys=True, ensure_ascii=False).replace(base, "BASE")
            sig += Path(ROOT / "tools" / "walk_render.js").read_text()
            page = promo.SITE / sp["url"].replace(base, "").split("?")[0].lstrip("/") / "index.html"
            for sf in [page, *sorted((promo.SITE / "js").glob("*.js"))]:     # the filmed site, not just the plan
                sig += sf.read_text(errors="ignore") if sf.exists() else str(sf)
            sig = __import__("hashlib").sha256(sig.encode()).hexdigest()
            if key.exists() and key.read_text() == sig and Path(sp["out"]).exists() and Path(sp["report"]).exists():
                print(f"segment {k}: unchanged, reused")
                continue
            subprocess.run(["node", str(ROOT / "tools" / "walk_render.js"), str(f)], check=True)
            key.write_text(sig)
    lst = work / "segments.txt"
    lst.write_text("".join(f"file '{sp['out']}'\n" for sp in plan["segments"]))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(silent)], check=True)
    rep = {"actions": [], "missing": [], "counter": [], "end_frames": 0, "tiles_waits": 0}
    for sp in plan["segments"]:
        r = json.loads(Path(sp["report"]).read_text())
        off = sp["offset"]
        rep["actions"] += [dict(a, t=round(a["t"] + off, 2), segment=sp["segment"]) for a in r["actions"]]
        rep["missing"] += [dict(a, t=round(a["t"] + off, 2), segment=sp["segment"]) for a in r["missing"]]
        rep["counter"] += [dict(c, t=round(c["t"] + off, 2), segment=sp["segment"]) for c in r["counter"]]
        rep["end_frames"] += r["end_frames"]
        rep["tiles_waits"] += r["tiles_waits"]
    (work / "render-report.json").write_text(json.dumps(rep, indent=1))
    taps = [a["t"] for a in rep["actions"]]
    audio = promo.mix_audio(narr, plan["lines"], taps, plan["beats"], plan["end"]["start"], plan["duration"], work,
                            music_level=0.10)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(silent), "-i", str(audio), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart",
                    str(video)], check=True)
    write_package(ep, lang, plan, video)
    return video, plan


def write_package(ep, lang, plan, video):
    w = ep["walkthrough"][lang]
    desc = w["description"].replace("{CHAPTERS}", chapters(plan, ep, lang))
    pkg = video.with_suffix(".txt")
    thumb = video.parent / f"thumb-{lang}.jpg"
    extra = ""
    if thumb.exists():
        extra += f"\nTHUMBNAIL\n{thumb.name} (1280x720; Studio -> Details -> Thumbnail -> Upload file)\n"
    if w.get("title_options"):
        extra += "\nOTHER TITLES (A/B or later)\n" + "\n".join(w["title_options"][1:]) + "\n"
    short = (ep.get("related_video_for") or {}).get("youtube-es" if lang == "es" else "youtube-en")
    if short:
        extra += related_steps(short, lang)
    pkg.write_text(f"TITLE\n{w['title']}\n\nDESCRIPTION\n{desc}\n\nPINNED COMMENT\n{w['pinned_comment']}\n\n"
                   f"TAGS\n{', '.join(ep.get('tags', []))}\n{extra}")
    return pkg


def related_steps(short_id, lang):
    """Manual YouTube Studio steps: the API has no field for a Short's 'Related video', so the owner sets it."""
    ch = "Vice Replay en Español" if lang == "es" else "Vice Replay"
    return (f"\nRELATED VIDEO (manual: the YouTube API can't set it)\n"
            f"After this video is public on {ch}:\n"
            f"  1. YouTube Studio -> Content -> Shorts -> open the tracker promo Short ({short_id}).\n"
            f"  2. Details -> 'Related video' -> pick this tutorial -> Save.\n"
            f"  3. Tell the main chat the tutorial's video id, so the related-video list and the link tracking include it.\n"
            f"Viewers of the Short then see a link to this tutorial, whose description links are clickable.\n")


def qa(ep_path, lang, live=False):
    ep = json.loads(Path(ep_path).read_text())
    slug, w = ep["slug"], ep["walkthrough"][lang]
    video = OUT / slug / f"{slug}-{lang}.mp4"
    work = OUT / slug / f"work-{lang}"
    plan = json.loads((work / "plan.json").read_text())
    rep = json.loads((work / "render-report.json").read_text())
    res = []

    def add(name, ok, detail, level="fail"):
        res.append({"check": name, "ok": bool(ok), "level": level, "detail": detail})

    pr = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
                         "-of", "json", str(video)], capture_output=True, text=True)
    info = json.loads(pr.stdout or "{}")
    v = next((s for s in info.get("streams", []) if s["codec_type"] == "video"), {})
    a = next((s for s in info.get("streams", []) if s["codec_type"] == "audio"), {})
    dur = float(info.get("format", {}).get("duration", 0))
    add("format 1920x1080 h264 30 fps", (v.get("width"), v.get("height"), v.get("codec_name"), v.get("r_frame_rate")) ==
        (1920, 1080, "h264", "30/1"), f"{v.get('width')}x{v.get('height')} {v.get('codec_name')} {v.get('r_frame_rate')}")
    add("audio present (aac)", a.get("codec_name") == "aac", a.get("codec_name"))
    add("length 2-5 min", 120 <= dur <= 300, f"{dur:.1f} s")
    lufs, peak = promo.loudness(video)
    add("loudness -15 LUFS ±1", lufs is not None and abs(lufs + 15) <= 1, f"{lufs} LUFS")
    add("true peak ≤ -1 dBTP", peak is not None and peak <= -1.0, f"{peak} dBFS")
    bd = subprocess.run(["ffmpeg", "-nostats", "-i", str(video), "-vf", "blackdetect=d=0.5:pix_th=0.08", "-an", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    add("no black frames", "black_start" not in bd, "none" if "black_start" not in bd else bd[bd.find("black_start"):][:80])
    add("every action found its control", not rep["missing"], rep["missing"][:3] or "all found")
    add("every tap on screen (not under the caption bar)", all(x["on_screen"] for x in rep["actions"]),
        [x["selector"] for x in rep["actions"] if not x["on_screen"]][:3] or "all on screen")
    pops = {p["beat"]: p for p in rep["counter"]}
    add("search opened the spot's popup", bool(pops.get("search", {}).get("popup")) and
        ("Flip Flop" in pops.get("search", {}).get("popup_text", "")), pops.get("search", {}).get("popup_text", "")[:60])
    c1, c2 = pops.get("search", {}).get("counter", ""), pops.get("found", {}).get("counter", "")
    n1, n2 = (re.findall(r"\d+", c1) or ["?"])[0], (re.findall(r"\d+", c2) or ["?"])[0]
    add("Mark found raised the page's own counter", n1.isdigit() and n2.isdigit() and int(n2) == int(n1) + 1, f"{c1!r} -> {c2!r}")
    add("end card on screen", rep["end_frames"] >= FPS * 2, f"{rep['end_frames']} frames")
    shown = list(w["captions"].values()) + list(w["chapters"].values()) + [w["end"]["free"], w["end"]["url2"]]
    add("captions in the video's language", not promo.language_problems(shown, lang), promo.language_problems(shown, lang) or "ok")
    text = " ".join(w["lines"] + shown + [w["title"], w["description"]])
    bad = FORBIDDEN.findall(text)
    add("no completion / endorsement claims", not bad, bad[:3] or "none")
    add("not-affiliated line (end card + description)", "rockstar" in w["end"]["legal"].lower() and
        ("not affiliated" in w["description"].lower() or "sin relación con rockstar" in w["description"].lower()), "present")
    add("no affiliate links in the description (YouTube isn't a listed Associates property)",
        "amazon." not in w["description"] and "tag=" not in w["description"], "none")
    add("description links are counted campaign paths", all(u in w["description"] for u in w["links"]), w["links"])
    heard = promo._transcribe(video, lang)
    say = w.get("say") or {}
    ref = " ".join(w["lines"])
    for k, sv in say.items():
        ref = ref.replace(k, k)            # spoken respellings are pronunciation only: the reference keeps the real words
    e = promo.wer(promo.norm(ref), promo.norm(heard))
    add("narration matches the script (WER ≤ 15%)", e <= 0.15, f"WER {e:.1%}")
    out = {"video": str(video), "lang": lang, "duration": round(dur, 1), "checks": res,
           "passed": all(r["ok"] for r in res if r["level"] == "fail")}
    (OUT / slug / f"qa-{lang}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return out


LONG_TAGS = {"en": ["GTA 6", "GTA VI", "Grand Theft Auto VI"],
             "es": ["GTA 6", "GTA 6 español", "GTA 6 en español", "GTA VI", "Grand Theft Auto VI"]}


def publish(ep_path, lang, at_et, now=None):
    """Upload a finished tutorial PRIVATE with a scheduled publish time (only when the owner asked for it in chat:
    long videos aren't part of the automatic Shorts gate). Refuses unless QA passed on this exact file, the time is
    20+ minutes ahead, the token belongs to the right channel, and the channel/registry don't already have it.
    Registers the id before anything else can fail, so a retry can never upload it twice."""
    import datetime as dt
    from . import postguard, youtube_es
    from .youtube_upload import (ET, channel_ids, clean_tags, register_upload, req, set_thumbnail, stop_check, token,
                                 token_for, upload)
    stop_check("tutorial upload")   # Dec 27: the emergency stop covers uploads by hand too
    ep = json.loads(Path(ep_path).read_text())
    slug, w = ep["slug"], ep["walkthrough"][lang]
    video, thumb = OUT / slug / f"{slug}-{lang}.mp4", OUT / slug / f"thumb-{lang}.jpg"
    qf = OUT / slug / f"qa-{lang}.json"
    if not (video.exists() and qf.exists()):
        raise SystemExit(f"{lang}: render + QA first ({video.name}, {qf.name})")
    q = json.loads(qf.read_text())
    if not q.get("passed") or qf.stat().st_mtime < video.stat().st_mtime:
        raise SystemExit(f"{lang}: QA must pass on this exact file (run: python -m studio.walkthrough qa {ep_path} --lang {lang})")
    when = dt.datetime.strptime(at_et, "%Y-%m-%d %H:%M").replace(tzinfo=ET)
    now = now or dt.datetime.now(dt.timezone.utc)
    if when <= now + dt.timedelta(minutes=20):
        raise SystemExit(f"{at_et} ET is not 20+ minutes ahead")
    publish_at = when.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if lang == "es":
        tok = token_for(channel_ids()["es"], youtube_es.ENV)
        youtube_es.check_channel(tok)
        reg_file = youtube_es.REGISTRY
    else:
        tok = token()
        reg_file = ROOT / "content" / "learn" / "uploads.json"
    reg = json.loads(reg_file.read_text()) if reg_file.exists() else {}
    if lang == "en":
        reg = {**postguard.registry_entries(), **reg}
    key = f"long-{lang}"
    dup = postguard.youtube_duplicate(slug, key, [w["title"]], reg, postguard.channel_titles(tok, req))
    if dup:
        raise SystemExit(f"{lang}: not uploaded: {dup}")
    plan = json.loads((OUT / slug / f"work-{lang}" / "plan.json").read_text())
    desc = w["description"].replace("{CHAPTERS}", chapters(plan, ep, lang))
    tags = clean_tags(ep.get("tags", []) + (["GTA 6 mapa", "GTA 6 progreso"] if lang == "es" else []), base=LONG_TAGS[lang])
    res = upload(tok, video, w["title"], desc, tags, publish_at=publish_at, lang=lang)
    vid = res["id"]
    if lang == "es":
        reg = json.loads(reg_file.read_text()) if reg_file.exists() else {}
        reg[vid] = {"slug": slug, "item": key, "title": w["title"], "kind": "long",
                    "uploaded": dt.datetime.now(dt.timezone.utc).isoformat()[:19], "publish_at": publish_at}
        reg_file.write_text(json.dumps(reg, indent=1, ensure_ascii=False))
    else:
        register_upload(slug, key, vid, w["title"])
    thumb_ok = None
    if thumb.exists():
        try:
            set_thumbnail(tok, vid, thumb)
            thumb_ok = True
        except SystemExit as e:                       # e.g. the channel can't use custom thumbnails yet
            thumb_ok = f"not set: {str(e)[:120]}"
    r, _ = req("GET", f"https://youtube.googleapis.com/youtube/v3/videos?part=status,snippet&id={vid}", tok)
    it = (r.get("items") or [{}])[0]
    return {"lang": lang, "id": vid, "url": f"https://youtu.be/{vid}", "channel": it.get("snippet", {}).get("channelTitle"),
            "title": it.get("snippet", {}).get("title"), "privacy": it.get("status", {}).get("privacyStatus"),
            "publish_at": it.get("status", {}).get("publishAt"), "thumbnail": thumb_ok}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["render", "qa", "publish"])
    ap.add_argument("episode")
    ap.add_argument("--lang", choices=["en", "es"], action="append")
    ap.add_argument("--at", help='publish: ET date and time, e.g. "2026-11-30 07:00"')
    a = ap.parse_args(argv)
    if a.cmd == "publish":
        if not a.at:
            ap.error("publish needs --at")
        for lang in a.lang or ["en", "es"]:
            print(json.dumps(publish(a.episode, lang, a.at), ensure_ascii=False))
        return 0
    for lang in a.lang or ["en", "es"]:
        if a.cmd == "render":
            video, plan = render(a.episode, lang)
            print(f"{lang}: {video} ({plan['duration']:.1f} s)")
        r = qa(a.episode, lang)
        for c in r["checks"]:
            print(f"  [{'PASS' if c['ok'] else 'FAIL' if c['level'] == 'fail' else 'WARN'}] {c['check']}: {c['detail']}")
        print(f"{lang}: {'QA PASSED' if r['passed'] else 'QA FAILED'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
