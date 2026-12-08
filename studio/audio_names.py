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


def run(lang, cache=None):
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
            if k not in cache:
                wav = make_video.tts(text, voice, "+8%", Path(td) / k)
                heard = " ".join(w["w"] for w in (qc.transcribe(wav, lang=lang) or [])).strip()
                cache[k] = {"lang": lang, "voice": voice, "name": name, "spoken": spoken, "heard": heard,
                            "status": classify(name, heard, voice_eval.heard(name, heard))}
            rows.append(cache[k])
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lang", choices=["en", "es"])
    a = ap.parse_args(argv)
    data = json.loads(OUT.read_text()) if OUT.exists() else {}
    cache = data.get("cache", {})
    summary = {}
    for lang in ([a.lang] if a.lang else ["en", "es"]):
        rows = run(lang, cache)
        listen = [r["name"] for r in rows if r["status"] == "listen"]
        summary[lang] = {"voice": voice_for(lang), "tested": len(rows), "listen": listen}
        print(f"{lang} ({voice_for(lang)}): {len(rows)} names, {len(listen)} to listen to: {', '.join(listen) or '-'}")
    data.update(_note=__doc__.split("\n\n")[1].replace("\n", " "), cache=cache,
                summary={**data.get("summary", {}), **summary})
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
