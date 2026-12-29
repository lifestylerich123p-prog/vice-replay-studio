"""One compact sheet of the unpublished scripts for a review, and a memory of what was already reviewed.

    python -m studio.scriptsheet --from 2027-01-10 --to 2027-01-17 [--lang en|es] [--out DIR]
    python -m studio.scriptsheet --mark --from ... --to ...      after the review and its fixes

Dec 28: the first review of 64 booked scripts by small agents found 24 unclear lines, 9 of them serious (a door code no viewer
could work out, a way in that is closed on the second visit). Nothing else reads a script the way a new viewer does. A script is
listed again only when its words change, so the same text is never reviewed twice. Then: saved run `vr-review` with CHECKS below.
Advice only: facts, rights and publishing stay with the gates."""
import argparse
import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMORY = "content/learn/script-reviews.json"
CHECKS = [
    "Spoken line 1 gives the answer or the most interesting concrete thing; not a greeting, a vague tease or background.",
    "The title promises exactly what the video delivers, and no line contradicts the title.",
    "No line contradicts another line or the on-screen words of the same video (numbers, places, buttons, order of steps).",
    "A viewer who never read a guide can follow the steps: no missing step, unexplained name or pronoun without a meaning.",
    "The language is natural when spoken by a native speaker (Spanish: neutral Latin American); give a better wording.",
    "No sentence is filler that could be cut without losing anything (the closing comment prompt is allowed).",
]
CARD_WORDS = ("title", "label", "lines", "sub", "text", "note", "q", "who", "options", "items", "left", "right", "vs", "name", "value")


def _strings(x):
    if isinstance(x, str):
        return [x]
    if isinstance(x, list):
        return [s for y in x for s in _strings(y)]
    if isinstance(x, dict):
        return [s for k in CARD_WORDS if k in x for s in _strings(x[k])]
    return []


def screen(seg, lang):
    """The words on screen in this language: its own headline and card, never the other language's."""
    es = lang == "es"
    words = [seg.get("headline_es") if es else seg.get("headline")]
    words += _strings((seg.get("chart_es") if es else seg.get("chart")) or {})
    return " | ".join(dict.fromkeys(w.strip() for w in words if w and w.strip()))


def segments(ep, item):
    if item == "short":
        return ep.get("short") or []
    return next((x.get("segments") or x.get("short") or [] for x in ep.get("shorts") or [] if x.get("id") == item), [])


def title(ep, item, lang):
    if item != "short":
        x = next((x for x in ep.get("shorts") or [] if x.get("id") == item), {})
        return ((x.get("es") or {}) if lang == "es" else x).get("title") or ""
    if lang == "es":
        return (ep.get("short_es") or {}).get("title") or ""
    return (ep.get("short_meta") or ep.get("short_en") or {}).get("title") or ep.get("title") or ""


def block(ep, slug, item, lang, when):
    """One script as text, or None when it has no spoken words in this language."""
    lines = [((s.get("text_es") if lang == "es" else s.get("text")) or "").strip() for s in segments(ep, item)]
    if not any(lines):
        return None
    out = [f"## {slug}{'' if item == 'short' else ' ' + item} [{when[0]} {when[1]}] title: {title(ep, item, lang)}"]
    out += [f"{n}. {t}   [screen: {screen(s, lang)}]" for n, (t, s) in enumerate(zip(lines, segments(ep, item)), 1)]
    return "\n".join(out)


def fingerprint(text):
    """The words only: another day or slot doesn't make it a new script."""
    head, _, body = text.partition("\n")
    return hashlib.sha256((head.split("] title:", 1)[-1] + "\n" + body).encode()).hexdigest()[:16]


def collect(start, end, langs=("en", "es"), root=ROOT, memory=None):
    """{lang: [(key, fingerprint, text)]} of booked scripts between two dates that weren't reviewed with these words."""
    queue = json.loads((root / "content/learn/approved_queue.json").read_text(encoding="utf-8"))["items"]
    memory = load(root) if memory is None else memory
    out = {lang: [] for lang in langs}
    for it in queue:
        path = root / "episodes" / f"{it['slug']}.json"
        if not path.exists():
            continue
        ep = None
        for lang in langs:
            when = it.get(lang)
            if not (isinstance(when, list) and len(when) == 2 and start <= when[0] <= end):
                continue
            ep = ep or json.loads(path.read_text(encoding="utf-8"))
            item = it.get("item", "short")
            text = block(ep, it["slug"], item, lang, when)
            if text is None:
                continue
            key, fp = f"{it['slug']}:{item}:{lang}", fingerprint(text)
            if memory.get(key, {}).get("words") != fp:
                out[lang].append((when, key, fp, text))
    return {lang: [r[1:] for r in sorted(rows, key=lambda r: (r[0][0], dt.datetime.strptime(r[0][1], "%I:%M %p").time()))]
            for lang, rows in out.items()}


def load(root=ROOT):
    p = root / MEMORY
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def mark(rows, day, root=ROOT):
    memory = load(root)
    for key, fp, _ in rows:
        memory[key] = {"words": fp, "reviewed": day}
    (root / MEMORY).write_text(json.dumps(memory, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return len(rows)


def main(argv=None):
    from .approvals import ET
    a = argparse.ArgumentParser(prog="python -m studio.scriptsheet")
    a.add_argument("--from", dest="start", required=True)
    a.add_argument("--to", dest="end", required=True)
    a.add_argument("--lang", choices=("en", "es"))
    a.add_argument("--out", default="output/scriptsheet")
    a.add_argument("--mark", action="store_true", help="remember these scripts as reviewed with their present words")
    o = a.parse_args(argv)
    for d in (o.start, o.end):
        dt.date.fromisoformat(d)
    found = collect(o.start, o.end, (o.lang,) if o.lang else ("en", "es"))
    if o.mark:
        n = mark([r for rows in found.values() for r in rows], dt.datetime.now(ET).date().isoformat())
        print(f"{n} script(s) remembered as reviewed")
        return 0
    out = ROOT / o.out
    out.mkdir(parents=True, exist_ok=True)
    for lang, rows in found.items():
        path = out / f"scripts-{lang}.md"
        path.write_text("\n\n".join(r[2] for r in rows) + "\n", encoding="utf-8")
        print(f"{lang}: {len(rows)} script(s) not reviewed yet -> {path}" if rows else f"{lang}: nothing new to review")
    if any(found.values()):
        print("next: saved run vr-review, one item per file, checks:")
        print(json.dumps(CHECKS, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
