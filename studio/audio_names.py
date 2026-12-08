"""GTA 6 name pronunciation screen for both channel narrators (owner Dec 7-8 overnight order, section 9: "Identify
pronunciation challenges involving GTA 6 locations and character names. Preserve each channel's established
narrator identity").

    python -m studio.audio_names            # English (Kokoro af_heart) + Spanish (Piper es_MX, dictionary applied)
    python -m studio.audio_names --lang es  # one narrator only

Each name is spoken by the channel's OWN narrator (config/channel.json "voice" / "voice_es", the renderer's tts and
respellings) in a short carrier line and transcribed with local Whisper. A name Whisper doesn't recover is a
CANDIDATE problem to listen to; a name it does recover is not proof of good pronunciation (the audio director pilot
showed Whisper "corrects" garbled words: docs/AUDIO-DIRECTOR.md). Results are cached per (voice, spoken text) in
content/learn/audio-names-check.json, so an unchanged name is never re-tested. Free and local: no paid voice, no
network.

Samples (owner Dec 8: the main session generates and caches the watchlist samples; Mac Maintenance must not install
duplicate audio models): every spoken line is kept as a mono MP3 in content/learn/audio-names-samples/<lang>/<key>.mp3,
listed with its SHA-256 in content/learn/audio-names-samples/manifest.json, so Mac Maintenance can play them to
Gemini as they are. The transcript always comes from the same take that is saved. `--no-samples` skips saving.
"""
import argparse
import hashlib
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "audio-names-check.json"
PINS = ROOT / "site" / "map-pins.json"
# Names our scripts actually say (checked against episodes/ on Dec 7) besides the official map labels in map-pins.json.
EXTRA = ["Leonida", "Jason", "Lucia", "Jason Duval", "Lucia Caminos", "Vercetti", "Thrax", "Stanier", "Ammu-Nation",
         "Pay 'n' Spray", "Rockstar Games", "GTA 6", "PS5", "PS5 Pro", "Xbox Series X", "M.2 SSD", "NVMe"]
CARRIER = {"en": "Next stop: {name}.", "es": "Próxima parada: {name}."}
SAMPLES = ROOT / "content" / "learn" / "audio-names-samples"


def names():
    """Official map labels + the extra names, de-duplicated, in a stable order."""
    pins = json.loads(PINS.read_text())["pins"]
    seen, out = set(), []
    for n in sorted({p["at"] for p in pins}) + EXTRA:
        if n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out


def voice_for(lang):
    cfg = json.loads((ROOT / "config" / "channel.json").read_text())
    return cfg.get("voice_es", "piper:es_MX-claude-high") if lang == "es" else cfg.get("voice", "af_heart")


def _key(voice, text):
    return hashlib.sha1(f"{voice}|{text}".encode()).hexdigest()[:16]


def classify(name, heard, hit):
    """'ok' when Whisper recovered the name, else 'listen' (a candidate, not a verdict)."""
    return "ok" if hit else "listen"


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def sample_ok(entry, samples=SAMPLES):
    """True when the cached entry has its saved take on disk, unchanged (SHA-256 matches)."""
    f = entry.get("sample")
    return bool(f) and (samples.parent / f).exists() and sha256(samples.parent / f) == entry.get("sha256")


def _mp3(wav, out):
    import subprocess
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav), "-ac", "1", "-ar", "24000", "-b:a", "48k",
                    "-map_metadata", "-1", str(out)], check=True)


def run(lang, cache=None, keep=True, samples=SAMPLES):
    from . import make_video, pronounce, voice_eval
    from .vice import qc
    voice = voice_for(lang)
    cache = {} if cache is None else cache
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for name in names():
            text = CARRIER[lang].format(name=name)
            spoken = pronounce.apply(text, lang)
            k = _key(voice, spoken)
            if k not in cache or (keep and not sample_ok(cache[k], samples)):
                wav = make_video.tts(text, voice, "+8%", Path(td) / k)
                heard = " ".join(w["w"] for w in (qc.transcribe(wav, lang=lang) or [])).strip()
                cache[k] = {"lang": lang, "voice": voice, "name": name, "spoken": spoken, "heard": heard,
                            "status": classify(name, heard, voice_eval.heard(name, heard))}
                if keep:
                    out = samples / lang / f"{k}.mp3"
                    _mp3(wav, out)
                    cache[k].update(sample=str(out.relative_to(samples.parent)), sha256=sha256(out))
            rows.append(cache[k])
    return rows


def write_manifest(rows_by_lang, samples=SAMPLES):
    """manifest.json beside the samples: what Mac Maintenance needs to test them (no voice model needed there)."""
    keep = {r["sample"] for rows in rows_by_lang.values() for r in rows if r.get("sample")}
    for f in samples.glob("*/*.mp3"):  # names that left the watchlist: drop their old takes
        if str(f.relative_to(samples.parent)) not in keep:
            f.unlink()
    man = {"_note": "GTA 6 name watchlist samples, made and cached by the main Vice Replay session (python -m "
                    "studio.audio_names). Each file is the channel's own narrator saying the carrier line; 'heard' is "
                    "local Whisper on that same take. 'listen' = a candidate to check, not a verdict; 'ok' is not "
                    "proof of good pronunciation. Mac Maintenance: play these as they are; don't re-synthesize them.",
           "samples": [{k: r.get(k) for k in ("lang", "voice", "name", "spoken", "heard", "status", "sample", "sha256")}
                       for lang in sorted(rows_by_lang) for r in rows_by_lang[lang] if r.get("sample")]}
    samples.mkdir(parents=True, exist_ok=True)
    (samples / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=1) + "\n")
    return man


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", choices=["en", "es"])
    ap.add_argument("--no-samples", action="store_true", help="don't save the spoken takes")
    a = ap.parse_args(argv)
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    cache = data.get("cache", {})
    summary, by_lang = {}, {}
    for lang in ([a.lang] if a.lang else ["en", "es"]):
        rows = by_lang[lang] = run(lang, cache, keep=not a.no_samples)
        listen = [r["name"] for r in rows if r["status"] == "listen"]
        summary[lang] = {"voice": voice_for(lang), "tested": len(rows), "listen": listen}
        print(f"{lang} ({voice_for(lang)}): {len(rows)} names, {len(listen)} to listen to: {', '.join(listen) or '-'}")
    data.update(_note=__doc__.split("\n\n")[1].replace("\n", " "), cache=cache,
                summary={**data.get("summary", {}), **summary})
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    if not a.no_samples and not a.lang:
        man = write_manifest(by_lang)
        print(f"samples: {len(man['samples'])} takes in {SAMPLES.relative_to(ROOT)}/ (manifest.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
