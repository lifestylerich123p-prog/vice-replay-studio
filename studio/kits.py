"""Release-day kits: what we know, from official pages only, on the day GTA 6 comes to PC or goes online (owner Dec 24,
decision brand-lanes-dec24).

    python -m studio.kits                 # both sheets in one line each + which Shorts could be written
    python -m studio.kits pc|online       # the full fact sheet and the steps for that day
    python -m studio.kits fill pc price --quote "..." --url https://... --en "..." --es "..."

A line is known only with the exact quote, an official page (OFFICIAL) and the date it was read; anything else prints as
"not said yet" and keeps the Shorts that need it locked. This never writes a video and never publishes."""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "release-day-kits.json"
OFFICIAL = re.compile(r"^https://(www\.|support\.|store\.|blog\.|news\.|ir\.)?"
                      r"(rockstargames|take2games|playstation|xbox)\.com(/|$)", re.I)
# Dec 25 (review R3): an answer that says "we don't know" is not a fact and must never unlock a Short
NOT_AN_ANSWER = re.compile(r"\s*(not (yet|said|announced|known|confirmed)|no (word|date|info\w*) yet|unknown|tb[acd]\b|n/?a\b|"
                           r"todav[ií]a no|a[uú]n no|sin (confirmar|fecha|anunciar)|por (confirmar|anunciar)|"
                           r"no (se sabe|confirmad|anunciad)|desconocid)", re.I)
BARE_NO = re.compile(r"\s*no\W*", re.I)
# lines where a plain "No" is a real official answer; on every other line it says nothing
NO_IS_AN_ANSWER = {"crossplay", "save-transfer", "character-transfer", "console-owners", "preload", "subscription"}
UNKNOWN = {"en": "not said yet", "es": "todavía no lo han dicho"}


def load(path=None):
    return json.loads(Path(path or STORE).read_text())


def problems(fact):
    """Why a filled line can't count ([] for a good or an empty one)."""
    if not any(fact.get(k) for k in ("quote", "url", "read_on", "answer_en", "answer_es")):
        return []
    out = [f"no {k}" for k in ("quote", "url", "read_on", "answer_en", "answer_es") if not fact.get(k)]
    if fact.get("url") and not OFFICIAL.match(fact["url"]):
        out.append(f"{fact['url']} is not Rockstar's, Take-Two's, PlayStation's or Xbox's own page")
    answers = [str(fact.get(k) or "") for k in ("answer_en", "answer_es")]
    if fact.get("key") == "announced" and not (re.match(r"\s*yes\b", answers[0], re.I) and re.match(r"\s*s[ií]\b", answers[1], re.I)):
        out.append("this line is filled only when it IS announced (the answers start with Yes / Sí)")
    if any(NOT_AN_ANSWER.match(a) for a in answers):
        out.append("the answer says it isn't known: leave the line empty until an official page says it")
    if fact.get("key") not in NO_IS_AN_ANSWER and any(BARE_NO.fullmatch(a) for a in answers):
        out.append("a bare No says nothing on this line: write what the official page says")
    if fact.get("read_on"):
        try:
            dt.date.fromisoformat(fact["read_on"])
        except ValueError:
            out.append(f"read_on {fact['read_on']!r} is not a date")
    return out


def known(fact):
    return bool(fact.get("quote")) and not problems(fact)


def facts(doc, sheet):
    return {f["key"]: f for f in doc["sheets"][sheet]["facts"]}


def waiting(doc, short):
    """The facts a Short still waits for ([] = it may be written). The announcement itself always comes first."""
    have = facts(doc, short["sheet"])
    return [k for k in dict.fromkeys(["announced", *short["needs"]]) if not known(have[k])]


def answer(fact, lang="en"):
    return fact[f"answer_{lang}"] if known(fact) else UNKNOWN[lang]


def summary(doc):
    out = []
    for name, s in doc["sheets"].items():
        ready = [x["id"] for x in doc["shorts"] if x["sheet"] == name and not waiting(doc, x)]
        n = sum(known(f) for f in s["facts"])
        out.append(f"{s['title']}: {n} of {len(s['facts'])} facts official; Shorts that could be written: "
                   f"{', '.join(ready) or 'none'}")
    return out


def sheet_text(doc, name):
    s = doc["sheets"][name]
    out = [f"== {s['title']} (official facts only) =="]
    for f in s["facts"]:
        bad = problems(f)
        out.append(f"- {f['en']}: " + (f"NOT USABLE ({'; '.join(bad)})" if bad else answer(f))
                   + (f"  [{f['read_on']}] {f['url']}" if known(f) else ""))
    out.append("== Shorts ==")
    for x in doc["shorts"]:
        if x["sheet"] == name:
            w = waiting(doc, x)
            out.append(f"- {x['id']}: {'READY to write' if not w else 'waiting for ' + ', '.join(w)}  \"{x['en']}\"")
    for ev, steps in doc["events"].items():
        if ev.startswith(name):
            out.append(f"== When: {ev} ==")
            out += [f"{i}. {t}" for i, t in enumerate(steps, 1)]
    return "\n".join(out)


def fill(doc, sheet, key, quote, url, en, es, today=None):
    f = facts(doc, sheet)[key]
    new = {**f, "quote": quote, "url": url, "answer_en": en, "answer_es": es,
           "read_on": (today or dt.datetime.now(ZoneInfo("America/New_York")).date()).isoformat()}
    bad = problems(new)
    if bad:
        raise ValueError("; ".join(bad))
    f.update(new)
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="?", choices=["pc", "online", "fill"])
    ap.add_argument("sheet", nargs="?", choices=["pc", "online"])
    ap.add_argument("key", nargs="?")
    for o in ("--quote", "--url", "--en", "--es"):
        ap.add_argument(o)
    a = ap.parse_args(argv)
    doc = load()
    if a.what is None:
        print("\n".join(summary(doc)))
    elif a.what != "fill":
        print(sheet_text(doc, a.what))
    else:
        if not a.sheet or a.key not in facts(doc, a.sheet):
            sys.exit(f"which line? {', '.join(facts(doc, a.sheet or 'pc'))}")
        try:
            fill(doc, a.sheet, a.key, a.quote, a.url, a.en, a.es)
        except ValueError as e:
            sys.exit(f"not saved: {e}")
        STORE.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
        print(f"saved: {a.sheet} {a.key}")


if __name__ == "__main__":
    main()
