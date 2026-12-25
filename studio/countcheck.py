"""Lines that count guides ("two guides say", "one wiki", "another says") need a recorded count check before a render.

Dec 24 (lesson L-absence-claims, repeat 1): three long videos had 11 wrong counts of guides. The quotes were all real, but
nobody had looked at the OTHER pages of the same sites ("one guide says" when a second one said it too). Two checks:
  1. the number spoken against the ledger: a line that says "three guides" needs evidence from three sites in the claims
     whose keywords it uses (certain, no search needed);
  2. a record that each counted line was searched for on every source site: "count_audit": {"at", "searched", "lines"}.
     A new or changed counted line is missing from that record, so it has to be checked again.
Long videos: 1 blocks and 2 holds them (studio/longform.py). Shorts: 1 is advice before the render (studio/preflight.py).

    python -m studio.countcheck episodes/<slug>.json                      # the counted lines, what the ledger shows
    python -m studio.countcheck episodes/<slug>.json --tails              # what each page says right after our quote
    python -m studio.countcheck episodes/<slug>.json --record "Dec 24: searched all saved pages of the 8 source sites"
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

from . import sources

NUM = {"one": 1, "a single": 1, "another": 1, "two": 2, "both": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
       "una": 1, "un": 1, "otra": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8}
WHO = r"(?:guides?|wikis?|sources?|sites?|guías?|fuentes?|sitios?|páginas?)"
COUNT = re.compile(rf"\b({'|'.join(sorted(NUM, key=len, reverse=True))}|\d)\s+(?:other\s+|more\s+|otras?\s+)?{WHO}\b", re.I)
VAGUE = re.compile(rf"\b(?:another|a (?:second|third|fourth)|two others|three others|the others?(?: we read)?|otra|otras dos|las demás)\s+"
                   rf"(?:one\s+)?(?:says?|calls?|list|lists|puts?|just|don't|dice|dicen|pone)\b|\b{WHO}\s+(?:all\s+)?(?:dis)?agree\b"
                   r"|\b(?:las )?guías (?:no )?coinciden\b", re.I)


def texts(ep):
    """(where, text) of every line and small on-screen text, English and Spanish, long video and Shorts."""
    groups = [("main", ep.get("segments") or []), ("short", ep.get("short") or [])]
    groups += [(s.get("id") or f"shorts[{i}]", s.get("segments") or []) for i, s in enumerate(ep.get("shorts") or [])]
    for name, segs in groups:
        for i, s in enumerate(segs):
            for k in ("text", "text_es", "sub", "headline"):
                v = s.get(k) or (s.get("opts") or {}).get(k)
                if isinstance(v, str) and v.strip():
                    yield f"{name}[{i}].{k}", v.strip()


def counted(ep):
    return [(w, t) for w, t in texts(ep) if COUNT.search(t) or VAGUE.search(t)]


def _key(t):
    return re.sub(r"\W+", " ", t).strip().lower()


def ledger_sites(ep, text):
    """The sites with direct evidence in the claims whose keywords this line uses (official sources aren't guides)."""
    out = set()
    for c in ep.get("claims") or []:
        if any(k and k.lower() in text.lower() for k in sources.claim_keywords(c)):
            out |= {sources.host(e.get("url") or "") for e in c.get("evidence") or [] if e.get("type") != "official" and e.get("quote")}
    return out - {""}


def problems(ep):
    """(certain, unchecked): lines whose number is higher than the sites in the ledger; counted lines never searched."""
    done = {_key(t) for t in (ep.get("count_audit") or {}).get("lines") or []}
    certain, unchecked = [], []
    for where, t in counted(ep):
        said = max([NUM.get(m.group(1).lower()) or int(m.group(1)) for m in COUNT.finditer(t)] or [0])
        have = ledger_sites(ep, t)
        if have and said > len(have):
            certain.append(f"{where}: says {said}, the ledger shows {len(have)} ({', '.join(sorted(have))}): {t[:90]!r}")
        if _key(t) not in done:
            unchecked.append(f"{where}: {t[:90]!r}")
    return certain, unchecked


def low(ep):
    """Lines that say fewer guides than the ledger's own sites for that claim: not always wrong (the claim may hold more
    than the line says), but the first places to look. Dec 24: every wrong count of night 1 was in this list."""
    out = []
    for where, t in counted(ep):
        said = sum(NUM.get(m.group(1).lower()) or int(m.group(1)) for m in COUNT.finditer(t))
        have = ledger_sites(ep, t)
        if 0 < said < len(have):
            out.append(f"{where}: says {said}, the ledger has {', '.join(sorted(have))}: {t[:90]!r}")
    return out


def tails(ep, page=None, n=110):
    """(claim, site, quote, what the page says right after it) for every saved quote. Dec 24: a quote of VICE stopped at
    "optional the first time around" and the next words were "And the very last.", so "only the first time" was wrong."""
    from . import sourcecheck
    if page is None:
        def page(url):
            got = sourcecheck.fetch(url)
            return Path(got["path"]).read_text() if got.get("path") else ""
    out = []
    for c in ep.get("claims") or []:
        for e in c.get("evidence") or []:
            q = re.sub(r"\s+", " ", e.get("quote") or "").strip()
            if not q or e.get("type") == "official":
                continue
            text = re.sub(r"\s+", " ", page(e["url"]) or "")
            i = text.lower().find(q.lower())
            out.append((c.get("claim", ""), sources.host(e["url"]), q, text[i + len(q):][:n].strip() if i >= 0 else None))
    return out


def record(ep, searched, at=None):
    ep["count_audit"] = {"at": at or dt.date.today().isoformat(), "searched": searched, "lines": list(dict.fromkeys(t for _, t in counted(ep)))}
    return ep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode")
    ap.add_argument("--record", metavar="WHAT_WAS_SEARCHED")
    ap.add_argument("--tails", action="store_true", help="what each page says right after our quote (read it: does it limit the claim?)")
    a = ap.parse_args(argv)
    p = Path(a.episode)
    raw = p.read_text()
    ep = json.loads(raw)
    if a.tails:
        for claim, site, q, after in tails(ep):
            print(f"{claim[:80]}\n   {site}: ...{q[-90:]} >>> {after if after is not None else '(quote not found as one piece: read the page)'}")
        return 0
    for w, t in counted(ep):
        print(f"{w}: {t[:110]}  <- ledger: {', '.join(sorted(ledger_sites(ep, t))) or 'no claim names this line'}")
    certain, unchecked = problems(ep)
    if a.record:
        if certain:
            print("NOT recorded, fix first:\n  " + "\n  ".join(certain))
            return 1
        ind = next((len(x) - len(x.lstrip()) for x in raw.split("\n")[1:2]), 1) or 1
        p.write_text(json.dumps(record(ep, a.record), ensure_ascii="\\u" in raw, indent=ind) + ("\n" if raw.endswith("\n") else ""))
        print("recorded")
        return 0
    print(f"{len(certain)} wrong for sure, {len(unchecked)} not searched yet")
    print("\n".join(["  WRONG " + c for c in certain] + ["  LOOK HERE FIRST " + x for x in low(ep)]))
    return 1 if certain or unchecked else 0


if __name__ == "__main__":
    sys.exit(main())
