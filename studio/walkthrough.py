"""Longer 16:9 website tutorials filmed from the real site (owner Nov 29, "Website traffic, audience conversion and
revenue" #5: "one original, low-cost longer tutorial as an experiment... 2-5 minutes... original narration, screen
recordings and useful demonstrations... separate English and Spanish versions... do not disrupt the Shorts schedule").

    python -m studio.walkthrough render episodes/gta6-map-walkthrough.json [--lang en|es]
    python -m studio.walkthrough qa episodes/gta6-map-walkthrough.json [--lang en|es]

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


def build_plan(ep, lang, base_url, durations, work, out_video):
    w = ep["walkthrough"][lang]
    tpl = WALKS[ep["walkthrough"]["template"]]
    subs = {"search": tpl["search"][lang], "progress_link": f'a[href="{tpl["progress"][lang]}"]'}
    beats_t = _fill(tpl["beats"], subs)
    beats, lines, end_start, total = promo.plan_timeline(beats_t, durations, lead=0.3, gap=1.1, end_tail=2.2)
    for b, raw in zip(beats, beats_t):
        b["caption"] = w["captions"][b["id"]].replace("GTA 6", "GTA 6")
        b["chapter"] = w["chapters"][b["id"]]
        if raw.get("probe"):
            b["probe"] = dict(raw["probe"], at=(b["end"] - b["start"]) + raw["probe"]["at"])
    return {
        "url": base_url + tpl["page"][lang], "lang": lang, "viewport": list(VIEWPORT), "dpr": DPR, "fps": FPS,
        "duration": total, "clock": "2026-11-30T12:00:00", "seed": {"found": tpl["seed"]},
        "beats": beats, "lines": lines, "watermark": promo.DOMAIN if hasattr(promo, "DOMAIN") else "vicereplay.com",
        "end": {"start": end_start, "url": w["end"]["url"], "url2": w["end"]["url2"], "free": w["end"]["free"],
                "legal": w["end"]["legal"]},
        "out": str(out_video), "report": str(work / "render-report.json"),
    }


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
        subprocess.run(["node", str(ROOT / "tools" / "walk_render.js"), str(work / "plan.json")], check=True)
    rep = json.loads((work / "render-report.json").read_text())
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
    pkg.write_text(f"TITLE\n{w['title']}\n\nDESCRIPTION\n{desc}\n\nPINNED COMMENT\n{w['pinned_comment']}\n\n"
                   f"TAGS\n{', '.join(ep.get('tags', []))}\n")
    return pkg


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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["render", "qa"])
    ap.add_argument("episode")
    ap.add_argument("--lang", choices=["en", "es"], action="append")
    a = ap.parse_args(argv)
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
