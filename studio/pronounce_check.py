"""Spanish narration check BEFORE rendering (owner Nov 30: "Build a persistent pronunciation dictionary ... Use local
speech recognition and pronunciation testing before full rendering ... Do not run dozens of identical retries after
a pronunciation problem has been established. Use bounded experiments and switch to a safe wording alternative").

    python -m studio.pronounce_check episodes/<slug>.json            # dictionary check of every Spanish line (instant)
    python -m studio.pronounce_check episodes/<slug>.json --whisper  # + speak each line with the free Spanish voice and
                                                                     #   transcribe it locally (Whisper small), cached
    python -m studio.pronounce_check --sync                          # dictionary and respelling map agree?

Dictionary: content/learn/pronunciation-es.json (evidence per word); the renderer applies config/pronounce-es.json
"terms". BLOCK = a word whose status is "avoid" or "safe wording" is in a narration line (use the listed wording).
UNTESTED = an English-looking name the dictionary doesn't know yet: run one bounded test (2 takes) before relying on
it. The Whisper pass caches results by (voice, exact spoken text), so the same line is never re-tested; a line that
changes gets one new test. Exit code 1 on any BLOCK. Free and local: no paid voice, no network.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DICT = ROOT / "content" / "learn" / "pronunciation-es.json"
TERMS = ROOT / "config" / "pronounce-es.json"
CACHE = ROOT / "content" / "learn" / "pronounce-cache.json"
MAX_LINES = 14            # a Short has 3-8 lines; anything longer is checked in its first 14
LINE_MIN_MATCH = 0.7      # Whisper word match under this = listen to the line before rendering
ENGLISHY = re.compile(r"(k|w|th|sh|ee|oo|ck|ay|ey|ight)", re.I)
SPANISH_CAPS = {"GTA", "Rockstar", "Miami", "Florida", "Leonida", "Jason", "Lucia", "Lucía", "Cuba", "Habana", "Dime",
                "Mantén", "Según", "Ahí", "Dicen", "Tu", "Es", "La", "El", "Los", "Las", "Y", "Si", "Sí"}


def _fold(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def load(path=None, terms_path=None):
    d = json.loads(Path(path or DICT).read_text())
    t = json.loads(Path(terms_path or TERMS).read_text()).get("terms", {})
    return d, t


def sync_problems(d=None, terms=None):
    if d is None:
        d, terms = load()
    out, words = [], {e["word"] for e in d["entries"]}
    for e in d["entries"]:
        if e["status"] == "respelled" and terms.get(e["word"]) != e.get("say_as"):
            out.append(f"{e['word']}: dictionary says '{e.get('say_as')}', the renderer uses '{terms.get(e['word'])}'")
        if e["status"] in ("avoid", "safe wording", "as written") and e["word"] in terms:
            out.append(f"{e['word']}: status '{e['status']}' but the renderer still respells it")
        if e["status"] in ("avoid", "safe wording") and not e.get("use_instead"):
            out.append(f"{e['word']}: '{e['status']}' needs use_instead")
    out += [f"{w}: in the renderer's map but not in the dictionary" for w in terms if w not in words]
    return out


def lines_of(ep):
    """Every Spanish narration line: the Short first, then the main video (Spanish-only episodes too)."""
    out = []
    for part in ("short", "segments"):
        for i, s in enumerate(ep.get(part) or []):
            t = (s.get("text_es") or "").strip()
            if t:
                out.append((f"{part}[{i}]", t, bool(s.get("audio_es"))))
    return out


def spoken_lines(ep):
    """{where: what the voice really reads}: the voice-only "say_es" when a segment has one (Dec 24: the check read the
    caption instead, so a voice-only fix was never tested), else the caption."""
    return {f"{part}[{i}]": (s.get("say_es") or s.get("text_es") or "").strip()
            for part in ("short", "segments") for i, s in enumerate(ep.get(part) or [])}


def _has(word, text):
    w = _fold(word)
    if w in ("guias",):  # guía / guías / guia
        return re.search(r"(?<![a-z])guias?(?![a-z])", _fold(text)) is not None
    return re.search(r"(?<![\w'])" + re.escape(w) + r"(?![\w'])", _fold(text)) is not None


# Dec 30: the free Spanish voice's first word runs together: lines that start with "GTA seis" were heard as "que te hace"
# in 19 of 19 cached checks (Whisper small), against 5 of 116 when the name comes later in the line.
OPENS_WITH_GTA = re.compile(r"[\W_]*GTA\b", re.I)


def static(ep, d=None):
    if d is None:
        d, _ = load()
    known = {_fold(e["word"]) for e in d["entries"]}
    rows, said = [], spoken_lines(ep)
    for where, text, paid in lines_of(ep):
        text = said[where]
        r = {"where": where, "text": text, "block": [], "untested": [], "respelled": [], "paid_voice": paid}
        if not paid and OPENS_WITH_GTA.match(text):
            r["block"].append("the line starts with 'GTA': say 'En GTA seis...' or put the name later")
        for e in d["entries"]:
            if not _has(e["word"], text):
                continue
            if e["status"] in ("avoid", "safe wording") and not paid:
                r["block"].append(f"'{e['word']}' ({e['status']}): say " + " / ".join(f"'{u}'" for u in e["use_instead"]))
            elif e["status"] == "respelled":
                r["respelled"].append(e["word"] + ("" if e.get("tests") else " (not individually tested)"))
        # English-looking capitalised names the dictionary doesn't know (advisory)
        for m in re.finditer(r"(?<!^)(?<![.¿¡?!] )\b([A-Z][\w'’]+(?: [A-Z][\w'’]+)*)", text):
            name = m.group(1)
            if name in SPANISH_CAPS or _fold(name) in known or any(_fold(name) in k or k in _fold(name) for k in known):
                continue
            if ENGLISHY.search(name):
                r["untested"].append(name)
        rows.append(r)
    return rows


def _key(voice, text):
    return hashlib.sha1(f"{voice}|{text}".encode()).hexdigest()[:16]


def whisper(ep, voice=None, cache_path=None, limit=MAX_LINES):
    """Speak each line with the episode's free Spanish voice (the renderer's own tts, respellings applied) and
    transcribe it with local Whisper. Cached per exact line: never re-tested unless the text or voice changes."""
    import tempfile
    from . import make_video, pronounce, voice_eval
    from .vice import qc
    cfg = json.loads((ROOT / "config" / "channel.json").read_text())
    voice = voice or ep.get("voice_es") or cfg.get("voice_es") or "piper:es_MX-claude-high"
    cp = Path(cache_path or CACHE)
    cache = json.loads(cp.read_text()) if cp.exists() else {}
    d, _ = load()
    out, said = [], spoken_lines(ep)
    with tempfile.TemporaryDirectory() as td:
        for where, text, paid in lines_of(ep)[:limit]:
            if paid:
                out.append({"where": where, "text": text, "skipped": "paid voice file (not re-voiced)"})
                continue
            say = said[where]
            spoken = pronounce.apply(say, "es")
            k = _key(voice, spoken)
            if k not in cache:
                wav = make_video.tts(say, voice, "+8%", Path(td) / k)
                words = qc.transcribe(wav, lang="es") or []
                heard = " ".join(w["w"] for w in words).strip()
                terms = {e["word"]: voice_eval.heard(e["word"], heard) for e in d["entries"]
                         if e["status"] in ("respelled", "as written") and _has(e["word"], text)}
                cache[k] = {"voice": voice, "spoken": spoken, "heard": heard,
                            # the viewer must hear the caption; a respelled voice-only line may also come back as written
                            "match": max(voice_eval.word_match(text, heard), voice_eval.word_match(say, heard)),
                            "terms": terms}
            r = dict(cache[k], where=where, text=text, cached=True)
            r["flag"] = r["match"] < LINE_MIN_MATCH or not all(r["terms"].values())
            out.append(r)
    cp.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.pronounce_check", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--whisper", action="store_true")
    ap.add_argument("--sync", action="store_true")
    a = ap.parse_args(argv)
    probs = sync_problems()
    for p in probs:
        print("DICTIONARY:", p)
    if a.sync or not a.episode:
        print("dictionary and respelling map agree" if not probs else f"{len(probs)} problem(s)")
        return 1 if probs else 0
    ep = json.loads(Path(a.episode).read_text())
    blocks = 0
    for r in static(ep):
        tag = "BLOCK" if r["block"] else ("CHECK" if r["untested"] else "ok")
        blocks += bool(r["block"])
        print(f"{tag:5} {r['where']}: {r['text'][:90]}")
        for b in r["block"]:
            print(f"      {b}")
        if r["untested"]:
            print(f"      untested name(s): {', '.join(r['untested'])} -> one bounded test (2 takes) or keep it on screen only")
    if a.whisper:
        for r in whisper(ep):
            if r.get("skipped"):
                print(f"skip  {r['where']}: {r['skipped']}")
                continue
            miss = [t for t, ok in r["terms"].items() if not ok]
            print(f"{'LISTEN' if r['flag'] else 'heard':6} {r['where']}: match {r['match']}"
                  + (f", missed {', '.join(miss)}" if miss else "") + f" | {r['heard'][:90]}")
    return 1 if (blocks or probs) else 0


if __name__ == "__main__":
    sys.exit(main())
