"""Gameplay footage intake (owner Nov 30, "ORIGINAL CONTENT AND BUSINESS GROWTH" follow-up): when the owner uploads
recordings, organize, transcribe, timestamp and categorize them, and lay out what each one can become.

    python -m studio.gameplay && python -m studio.footage_intake   # pull from Drive (+ highlight clips), then intake
    python -m studio.footage_intake                  # every new file in media/gameplay/raw/
    python -m studio.footage_intake --file PATH      # one file
    python -m studio.footage_intake --list           # what has been taken in, per test

Per recording (the original is never modified, re-encoded or renamed; Drive keeps the owner's copy too):
  1. SHA-256 (the same file twice is recognised and skipped) + ffprobe facts (duration, resolution, fps, audio).
  2. Category = the test id in the file name or folder (T1-T7, B1-B6, C1-C3 from rights/gameplay-test-session.md),
     else "unsorted".
  3. Timestamps: scene changes (ffmpeg scene score) -> frames + one contact sheet with m:ss labels in
     media/gameplay/intake/<sha12>/ (menus, prompts and prices are read from these frames at review).
  4. Transcript: local faster-whisper (free) of any speech, as m:ss segments (game sound only is fine: empty).
  5. Owner notes: any .txt next to the recordings with lines like "T3: 2nd car asked to replace the 1st (1:42)".
  6. Records: rights/gameplay-clips.json (source owner-capture; unknown fields stay null and are listed) and a DRAFT
     first-hand test record in content/learn/footage-intake.json ("result": null until a person reviews the frames;
     a draft never counts as a test: studio.sources.first_hand_problems).
  7. Output plan: the test's planned EN/ES Shorts, long-tutorial chapter, guide and map updates (FOOTAGE_PLAN), so
     one recording feeds several distinct pieces without repeating itself.
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "media" / "gameplay" / "raw"
INTAKE_DIR = ROOT / "media" / "gameplay" / "intake"
CLIPS = ROOT / "rights" / "gameplay-clips.json"
LOG = ROOT / "content" / "learn" / "footage-intake.json"
VIDEO_EXT = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}

# One recording -> several distinct pieces (owner: maximize each recording, no repetitive variations).
FOOTAGE_PLAN = {
    "T1": {"question": "Can you buy a house, apartment or business in story mode?",
           "en_short": "Can you buy a house in GTA 6? I checked the app", "es_short": "¿Se pueden comprar casas en GTA 6? Lo revisé en el juego",
           "long": "Garages & property, tested (chapter 1)", "guide": ["/es/guias/comprar-casas-gta-6/", "/guides/gta-6-stolen-cars-guide/"], "map": None},
    "T2": {"question": "Which garages are for sale, where, and at what price?",
           "en_short": "Cheapest garage in GTA 6 (real in-game prices)", "es_short": "La cochera más barata de GTA 6 (precio real)",
           "long": "Garages & property, tested (chapter 2)", "guide": ["/es/guias/comprar-casas-gta-6/", "/es/guias/carros-robados-gta-6/"], "map": "garage pins"},
    "T3": {"question": "How many vehicles fit in one bought garage?",
           "en_short": "How many cars fit in a GTA 6 garage? (tested)", "es_short": "¿Cuántos carros caben en una cochera de GTA 6? Lo probamos",
           "long": "Garages & property, tested (chapter 3)", "guide": ["/guides/gta-6-stolen-cars-guide/", "/es/guias/carros-robados-gta-6/"], "map": None},
    "T4": {"question": "How many outfits can you save at the wardrobe?",
           "en_short": "How many outfits can you save in GTA 6?", "es_short": "¿Cuántos conjuntos puedes guardar en GTA 6?",
           "long": "Outfits, tested (chapter 1)", "guide": ["/guides/gta-6-clothing-stores/", "/es/guias/tiendas-de-ropa-gta-6/"], "map": None},
    "T5": {"question": "Can you keep outfits in your car's trunk, how many, and change there?",
           "en_short": "GTA 6: store outfits in your car (tested)", "es_short": "GTA 6: guarda ropa en la cajuela de tu carro (probado)",
           "long": "Outfits, tested (chapter 2)", "guide": ["/guides/gta-6-shopping-guide/", "/es/guias/tiendas-de-ropa-gta-6/"], "map": None},
    "T6": {"question": "Do Jason and Lucia see different items in the same store?",
           "en_short": "Jason vs Lucia: same store, different clothes?", "es_short": "Jason vs Lucia: ¿la misma tienda vende lo mismo?",
           "long": "Outfits, tested (chapter 3)", "guide": ["/guides/gta-6-character-customization/"], "map": None},
    "T7": {"question": "Where does Lucia buy heels?",
           "en_short": "GTA 6: where to buy heels for Lucia", "es_short": "GTA 6: dónde comprar tacones para Lucia",
           "long": None, "guide": ["/guides/gta-6-shoe-stores/", "/es/guias/tienda-de-zapatos-gta-6/"], "map": "Nola / Ferruccio Tucci store pins"},
    "B1": {"question": "How do you put on a mask?", "en_short": "How to wear a mask in GTA 6", "es_short": "Cómo ponerte una máscara en GTA 6",
           "long": "Shops, tested", "guide": ["/guides/gta-6-masks/", "/es/guias/tiendas-de-ropa-gta-6/"], "map": None},
    "B2": {"question": "Does the map's Style filter list shoe stores, tattoo shops and barbers?", "en_short": None, "es_short": None,
           "long": "Shops, tested", "guide": ["/guides/gta-6-shopping-guide/", "/guides/gta-6-shoe-stores/"], "map": "shops layer check"},
    "B3": {"question": "Is jewelry sold in clothing stores?", "en_short": "How to buy jewelry in GTA 6", "es_short": "Dónde comprar joyas en GTA 6",
           "long": "Shops, tested", "guide": ["/guides/gta-6-jewelry/"], "map": None},
    "B4": {"question": "Can you buy socks?", "en_short": "GTA 6 socks myth, tested", "es_short": None,
           "long": None, "guide": ["/guides/gta-6-shoe-stores/"], "map": None},
    "B5": {"question": "Tattoo removal and grillz: is there a menu and a price?", "en_short": "How much are grillz in GTA 6?", "es_short": None,
           "long": "Shops, tested", "guide": ["/guides/gta-6-tattoo-shops/", "/guides/gta-6-jewelry/"], "map": None},
    "B6": {"question": "Which Vintage Vice City Pack items appear, and where?", "en_short": "Vintage Vice City Pack: what you actually get", "es_short": None,
           "long": None, "guide": ["/guides/gta-6-character-customization/"], "map": "Shore Court garage pin"},
    "C1": {"question": "Do cheats unlock after the story, and how do you enter one?", "en_short": "GTA 6 cheats: what happens to your save (tested)",
           "es_short": "Trucos de GTA 6: qué pasa con tu partida (probado)", "long": None, "guide": ["/guides/gta-6-cheats/", "/es/guias/trucos-gta-6/"], "map": None},
    "C2": {"question": "Can you save while a cheat is active?", "en_short": None, "es_short": None, "long": None,
           "guide": ["/guides/gta-6-cheats/", "/es/guias/trucos-gta-6/"], "map": None},
    "C3": {"question": "Are trophies/achievements disabled, and does reloading restore saving?", "en_short": None, "es_short": None, "long": None,
           "guide": ["/guides/gta-6-cheats/", "/es/guias/trucos-gta-6/"], "map": None},
}
TEST_ID = re.compile(r"(?<![A-Za-z0-9])([TBC][1-7])(?![0-9])", re.I)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def test_id(path):
    """T3 from 'T3-garage-capacity.mp4' or a folder named 'T3 garage'; None when nothing matches."""
    for part in [Path(path).name] + list(Path(path).parts[::-1]):
        m = TEST_ID.search(part)
        if m and m.group(1).upper() in FOOTAGE_PLAN:
            return m.group(1).upper()
    return None


def mmss(t):
    t = int(round(float(t)))
    return f"{t // 60}:{t % 60:02d}"


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    d = json.loads(out)
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), {})
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    fr = v.get("avg_frame_rate", "0/1").split("/")
    return {"duration_s": round(float(d.get("format", {}).get("duration") or 0), 2),
            "resolution": f"{v.get('width')}x{v.get('height')}" if v else None,
            "fps": round(float(fr[0]) / float(fr[1]), 2) if len(fr) == 2 and float(fr[1] or 0) else None,
            "video_codec": v.get("codec_name"), "audio": bool(a)}


def scene_times(path, duration, threshold=0.35, max_frames=24):
    """Scene-change timestamps; padded with an even spread so long static menus still get frames."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-vf", f"select='gt(scene,{threshold})',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    times = sorted({round(float(m), 1) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)})
    even = [round(duration * k / 8, 1) for k in range(8)] if duration else [0.0]
    merged = sorted(set([0.0] + times + even))
    if len(merged) > max_frames:  # keep the spread
        step = len(merged) / max_frames
        merged = [merged[int(i * step)] for i in range(max_frames)]
    return merged


def contact_sheet(path, times, outdir):
    from PIL import Image, ImageDraw
    outdir.mkdir(parents=True, exist_ok=True)
    frames = []
    for t in times:
        f = outdir / f"t{t:07.1f}.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(path), "-frames:v", "1",
                        "-vf", "scale=480:-2", str(f)], check=False)
        if f.exists():
            frames.append((t, f))
    if not frames:
        return None
    w, h = Image.open(frames[0][1]).size
    cols = 4
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + 22)), "black")
    d = ImageDraw.Draw(sheet)
    for i, (t, f) in enumerate(frames):
        x, y = (i % cols) * w, (i // cols) * (h + 22)
        sheet.paste(Image.open(f), (x, y + 22))
        d.text((x + 6, y + 4), mmss(t), fill="white")
    out = outdir / "contact-sheet.jpg"
    sheet.save(out, quality=85)
    return out


def transcribe(path):
    """Speech as [m:ss, text] segments, local and free; [] when there's no speech or no model."""
    try:
        from faster_whisper import WhisperModel
        model = WhisperModel("base", device="cpu", compute_type="int8")
        segs, _ = model.transcribe(str(path), vad_filter=True)
        return [[mmss(s.start), s.text.strip()] for s in segs if s.text.strip()]
    except Exception as e:  # noqa: BLE001 - a missing model never blocks the intake
        return [["0:00", f"(transcript unavailable: {str(e)[:80]})"]]


def owner_notes(folder):
    """{test id: [lines]} from any .txt in the folder ('T3: ...')."""
    notes = {}
    for txt in Path(folder).glob("*.txt"):
        for line in txt.read_text(errors="ignore").splitlines():
            m = TEST_ID.match(line.strip())
            if m and m.group(1).upper() in FOOTAGE_PLAN:
                notes.setdefault(m.group(1).upper(), []).append(line.strip())
    return notes


def _load(path, default):
    return json.loads(Path(path).read_text()) if Path(path).exists() else default


def intake(path, clips_path=CLIPS, log_path=LOG, intake_dir=INTAKE_DIR, do_transcribe=True):
    path = Path(path)
    digest = sha256(path)
    log = _load(log_path, {"_note": "studio.footage_intake: one entry per original recording (drafts until reviewed)", "recordings": {}})
    if digest in log["recordings"]:
        return {"skipped": True, "sha256": digest, "reason": "already taken in", "file": path.name}
    meta = probe(path)
    tid = test_id(path)
    outdir = Path(intake_dir) / digest[:12]
    times = scene_times(path, meta["duration_s"])
    sheet = contact_sheet(path, times, outdir)
    plan = FOOTAGE_PLAN.get(tid)
    notes = owner_notes(path.parent).get(tid, []) if tid else []
    rec = {"file": path.name, "sha256": digest, "taken_in": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           **meta, "test": tid, "question": plan["question"] if plan else None,
           "scene_timestamps": [mmss(t) for t in times], "contact_sheet": (str(sheet.relative_to(ROOT)) if sheet.is_relative_to(ROOT) else str(sheet)) if sheet else None,
           "transcript": transcribe(path) if do_transcribe else [], "owner_notes": notes,
           "draft_test_record": {"platform": None, "version": None, "date": None, "chapter": None, "prerequisites": None,
                                 "action": plan["question"] if plan else None, "result": None, "footage": path.name,
                                 "timestamp": None, "limitations": None},
           "outputs": ({k: plan[k] for k in ("en_short", "es_short", "long", "guide", "map")} if plan else None),
           "status": "draft: review the contact sheet + notes, fill result/timestamp, then studio.sources first-hand record"}
    log["recordings"][digest] = rec
    Path(log_path).write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n")
    clips = _load(clips_path, {"_note": "", "clips": []})
    if not any(c.get("sha256") == digest for c in clips["clips"]):
        clips["clips"].append({"file": f"media/gameplay/raw/{path.name}", "sha256": digest, "source": "owner-capture", "owner": "Vice Replay owner",
                               "location": None, "console_edition": None, "recorded": None, "game_version": None,
                               "resolution": meta["resolution"], "shot_list": None, "test": tid, "videos": [],
                               "rights": "owner's own gameplay; radio/music off; Rockstar fan policy (content/legal.md)",
                               "missing": ["location", "console_edition", "recorded", "game_version"]})
        Path(clips_path).write_text(json.dumps(clips, indent=1, ensure_ascii=False) + "\n")
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--no-transcript", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        log = _load(LOG, {"recordings": {}})
        by = {}
        for r in log["recordings"].values():
            by.setdefault(r.get("test") or "unsorted", []).append(r)
        for tid in sorted(by):
            print(f"{tid}: {FOOTAGE_PLAN.get(tid, {}).get('question', '')}")
            for r in by[tid]:
                print(f"   {r['file']}  {r['duration_s']} s  {r['resolution']}  result: {r['draft_test_record']['result']}")
        return 0
    files = [Path(a.file)] if a.file else sorted(p for p in RAW.rglob("*") if p.suffix.lower() in VIDEO_EXT)
    if not files:
        print("no recordings in media/gameplay/raw/ yet (python -m studio.gameplay pulls them from Drive)")
        return 0
    for f in files:
        r = intake(f, do_transcribe=not a.no_transcript)
        if r.get("skipped"):
            print(f"skip {f.name}: {r['reason']}")
        else:
            print(f"{f.name}: test {r['test'] or 'unsorted'}, {r['duration_s']} s, {len(r['scene_timestamps'])} frames, "
                  f"{len(r['transcript'])} transcript lines -> {r['contact_sheet']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
