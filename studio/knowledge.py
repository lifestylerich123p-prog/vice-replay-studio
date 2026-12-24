"""Gameplay knowledge index (owner Nov 29, "Build a gameplay knowledge base ... extend the existing content and evidence
records rather than creating another competing database").

Nothing new is stored here: the index is REBUILT from what already exists, so it can't drift from it:
  - every episode's claims ledger (studio.sources verdict + basis: official / first-hand / corroborated reporting /
    fan interpretation / conflicting / unverified),
  - map pins (site/map-pins.json: each pin cites 2+ guides),
  - researched topics (content/learn/map-candidates.json: verified or still researching),
  - cut claims (content/learn/cut-claims.json: wrong / conflicting / rejected, never to be repeated).
Topics: vehicles, property, money, map, controls (a claim can sit in more than one). Rumours, fan interpretations and
confirmed mechanics stay in separate columns.

    python -m studio.knowledge            # writes content/learn/knowledge.md, prints the counts
    python -m studio.knowledge vehicles   # one topic on screen
"""
import json
import re
import sys
from pathlib import Path

from . import sources

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "content" / "learn" / "knowledge.md"
TOPICS = {
    "vehicles": r"\b(cars?|vehicles?|tracker|register|garage|moses|randy|pay ?'?n'? ?spray|mod shops?|dealership|mamba|"
                r"cheetah|buggy|squalo|stanier|helicopter|jets?|key clon|waink|carros?|coches?|rastreador|taller)\b",
    "property": r"\b(houses?|safehouses?|garages?|real estate|property|apartments?|casas?|refugios?|garajes?)\b",
    "money": r"\b(money|jewel\w*|fence|yasmani|dunk|atm|treasure|fishing|hunt\w*|payout|pays?|sell|dinero|joyas|perista|cajeros?)\b",
    "map": r"\b(map|location|where|pin|little cuba|vice city|key lento|port gellhorn|grassrivers|ambrosia|leonida|"
           r"easter eggs?|backrooms|ufo|crab|mapa|dónde)\b",
    "controls": r"\b(d-?pad|press|hold|r1|rb|l1|lb|photo mode|sleep|switch\w*|settings?|accessibility|fast travel|button)\b",
}
STATUS = {"confirmed": "CONFIRMED", "reported": "REPORTED (guides)", "theory": "FAN THEORY", "conflicting": "CONFLICTING",
          "unverified": "UNVERIFIED (held: gameplay claim on search summaries only)",
          "unsupported": "UNSUPPORTED"}


def _load(p, default):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return default


def topics_of(text):
    t = text.lower()
    return [k for k, rx in TOPICS.items() if re.search(rx, t)]


def rows(root=ROOT):
    """[{topic, claim, status, basis, evidence, where}] from every existing record."""
    out = []
    for f in sorted((root / "episodes").glob("*.json")):
        ep = _load(f, {})
        for c in ep.get("claims") or []:
            st, conf, _ = sources.verdict(c)
            ind = len(sources.independent(c.get("evidence") or []))
            basis = sources.basis(c, st)
            for t in topics_of(c.get("claim", "") + " " + " ".join(c.get("keywords") or [])):
                out.append({"topic": t, "claim": c.get("claim", ""), "status": STATUS.get(st, st), "basis": basis,
                            "evidence": f"{ind} independent ({conf})", "where": f"episodes/{f.name}"})
    pins = _load(root / "site" / "map-pins.json", {}).get("pins") or []
    for p in pins:
        n = len(p.get("src") or [])
        claim = f"{p['en']['t']}: {p['en']['d']}"
        st = "REPORTED (guides)" if n >= 2 else "UNSUPPORTED"
        if p.get("cat") == "places":
            st, basis = "CONFIRMED", "official map label"
        else:
            basis = "corroborated reporting" if n >= 2 else "unverified claim"
        for t in sorted(set(["map"] + topics_of(claim))):
            out.append({"topic": t, "claim": claim, "status": st, "basis": basis,
                        "evidence": f"{n} guides", "where": "site/map-pins.json"})
    for c in _load(root / "content" / "learn" / "map-candidates.json", {}).get("candidates", []):
        ready, why = sources.topic_readiness(c)
        claim = f"{c.get('title_en') or c.get('key')} (topic)"
        for t in topics_of(" ".join([claim, c.get("key", ""), " ".join(c.get("keywords") or [])])) or ["map"]:
            out.append({"topic": t, "claim": claim, "status": "TOPIC " + ready, "basis": c.get("claim_status") or "-",
                        "evidence": why or f"{len(c.get('sources') or [])} sources", "where": "content/learn/map-candidates.json"})
    for c in _load(root / "content" / "learn" / "cut-claims.json", {}).get("claims", []):
        claim = c.get("claim") or c.get("phrase", "")
        for t in topics_of(claim + " " + c.get("phrase", "")) or ["map"]:
            out.append({"topic": t, "claim": claim, "status": "CUT (" + (c.get("status") or "rejected") + ")",
                        "basis": c.get("why", ""), "evidence": c.get("checked", ""), "where": "content/learn/cut-claims.json"})
    return out


def build(root=ROOT, out=OUT):
    rs = rows(root)
    lines = ["# Gameplay knowledge index (generated by `python -m studio.knowledge`; don't edit by hand)", "",
             "Rebuilt from the claim ledgers, map pins, researched topics and cut claims. CONFIRMED = official or our own",
             "first-hand test; REPORTED = 2+ independent guides/outlets (say \"guides say\"); FAN THEORY / CONFLICTING /",
             "UNSUPPORTED never carry a material claim; CUT = removed by a fact-check, never repeat it.", ""]
    counts = {}
    for t in TOPICS:
        sub = [r for r in rs if r["topic"] == t]
        seen, uniq = set(), []
        for r in sub:
            k = (r["claim"], r["where"])
            if k not in seen:
                seen.add(k)
                uniq.append(r)
        counts[t] = {}
        for r in uniq:
            key = r["status"].split(" (")[0]
            counts[t][key] = counts[t].get(key, 0) + 1
        lines += [f"## {t.title()} ({len(uniq)})", "", "| Status | Claim | Basis | Evidence | Record |", "|---|---|---|---|---|"]
        order = ["CONFIRMED", "REPORTED", "TOPIC READY", "TOPIC RESEARCH_REQUIRED", "CONFLICTING", "FAN THEORY", "UNSUPPORTED", "CUT"]
        uniq.sort(key=lambda r: next((i for i, o in enumerate(order) if r["status"].startswith(o)), 99))
        for r in uniq:
            lines.append(f"| {r['status']} | {r['claim'][:110].replace('|', '/')} | {str(r['basis'])[:60].replace('|', '/')} | "
                         f"{r['evidence']} | {r['where']} |")
        lines.append("")
    Path(out).write_text("\n".join(lines))
    return counts


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in argv or ()):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in argv) else 2)
    if argv and argv[0] in TOPICS:
        for r in rows():
            if r["topic"] == argv[0]:
                print(f"{r['status']:<24} {r['claim'][:90]}  [{r['where']}]")
        return
    counts = build()
    for t, c in counts.items():
        print(f"{t:<9} " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    print(f"-> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
