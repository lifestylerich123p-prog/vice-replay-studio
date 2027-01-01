"""Pre-render check: the publishing gate's text checks, run BEFORE a Short is rendered.

Owner Dec 8 (decision growth-monetization-dec8): "Validate factual claims before rendering. Reduce unnecessary
rerenders and late-stage content changes. Target an improvement from 60% first-pass acceptance to at least 80%,
without weakening mandatory checks."

Why: of the 52 Shorts the gate approved by Dec 8, 21 hit a quality hold first (studio.lessons first_pass_approval). 12 of
those holds were text the gate could have read before any render (unsupported/over-confident claims, English on the
Spanish cards, titles, a question hook, an 80-word script, a picture outside the vetted pool); 8 were renders that went
stale because the script changed after rendering. Catching the text problems first means one render instead of two.

This adds no new rule and changes none: every check is the SAME function the gate (studio.approvals.checks) and the
QA (studio.vice publish -> viewcheck, factcheck) already call, so a Short that passes here can still be stopped by the gate, and
the gate still runs every check on the rendered file. The differences: the claim ledger is required before the
render (the gate requires it before publishing anyway, from config/channel.json claims_required_from), and (Dec 22,
audit F7) a hedged material claim whose Spanish line shows none of its keywords needs "keywords_es" before the render,
so the gate's hedge check can read that line at all.

    python -m studio.preflight episodes/<slug>.json            # both languages the episode has
    python -m studio.preflight episodes/<slug>.json --lang en  # one language
    python -m studio.preflight --stats                         # pass rate from content/learn/preflight-log.jsonl

studio.ship runs it first and stops on a blocker; `studio.ship ... --skip-preflight "why"` renders anyway (logged here,
never used for a scheduled Short: the gate's own checks still apply in full).
"""
import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "content" / "learn" / "preflight-log.jsonl"


def _shorts(ep):
    """(item key, segments, English title, Spanish title) for each Short in the episode."""
    if ep.get("short"):
        yield "short", ep["short"], ep.get("short_title") or ep.get("title") or "", (ep.get("short_es") or {}).get("title")
    for s in ep.get("shorts") or []:
        yield s.get("id"), s.get("segments") or [], s.get("title") or "", (s.get("es") or {}).get("title")


# Dec 24: "one guide only", "both ways", "las fuentes coinciden en dos formas" were wrong three times in one night.
# A sentence that says nothing else exists (or that every guide agrees) needs a search for the others, not one source.
TOTAL = re.compile(
    r"\b(?:one (?:guide|source|site) only|only one (?:guide|source|site)|no (?:other|second) (?:guide|source|way|spot|place)"
    r"|the only (?:way|spot|place)\b|(?:all(?: the)?|both|two real) ways\b|every way\b|(?:guides|sources) (?:all )?agree\b"
    r"|una sola guía|solo una guía|la única (?:forma|manera)|todas las (?:formas|maneras)|las (?:dos|únicas) (?:formas|maneras)"
    r"|ninguna otra (?:guía|forma)|las (?:guías|fuentes) coinciden)[^.!?\n]{0,50}", re.I)


def total_claims(ep):
    """Sentences in the narration, titles or descriptions that claim a total or an absence."""
    texts = [ep.get("short_title"), ep.get("short_description"), ep.get("description")]
    texts += [(ep.get("short_es") or {}).get(k) for k in ("title", "description")]
    for _, segs, _, _ in _shorts(ep):
        texts += [x.get(k) for x in segs for k in ("text", "text_es")]
    return list(dict.fromkeys(m.group(0).strip() for t in texts if t for m in TOTAL.finditer(t)))


def numbered_quotes(ep):
    """Quotes from GTABase's map lists that start with the list number: the site renumbers them (Dec 29: #330 became #303)
    and the quote is then "not found" although nothing about the spot changed."""
    return list(dict.fromkeys(
        e["quote"][:60] for c in ep.get("claims") or [] for e in c.get("evidence") or []
        if "gtabase.com/gta-6/map/" in (e.get("url") or "") and re.match(r"\s*#\d+\s", e.get("quote") or "")))


def _plain(text):
    return unicodedata.normalize("NFKD", (text or "").lower()).encode("ascii", "ignore").decode()


def old_spoken_lines(ep):
    """Lines whose voice-only version ("say" / "say_es") leaves out ordinary words of the written line.

    Dec 28: 5 of 31 reworded Shorts kept the old "say_es", so the voice would have read the old sentence under the new
    captions. Names and numbers are spelled differently on purpose there, so only lowercase words of 4+ letters count."""
    out = []
    for key, segs, _, _ in _shorts(ep):
        for i, seg in enumerate(segs):
            for written, spoken in (("text", "say"), ("text_es", "say_es")):
                if not (seg.get(written) and seg.get(spoken)):
                    continue
                said = re.sub(r"[^a-z]", "", _plain(seg[spoken]))
                gone = [w for w in re.findall(r"[^\W\d_]+", seg[written])
                        if len(w) >= 4 and w.islower() and _plain(w) not in said]
                if gone:
                    out.append(f"{key}[{i}].{spoken}: the voice never says {', '.join(gone[:4])}")
    return out


def wants_spanish(ep):
    """The Spanish render is made unless the episode is English-only (studio.ship --no-es is a run option, not data)."""
    return bool(ep.get("es_only") or ep.get("short_es") or any((s.get("es") or {}) for s in ep.get("shorts") or [])
                or all(x.get("text_es") for _, segs, _, _ in _shorts(ep) for x in segs))


CUT = re.compile(r"\b(because|so|and|but|that|porque|que|y|pero|as[ií] que)\s*[,.…:]*\s*$", re.I)
BEG = re.compile(r"\b(comment|comenta|escribe|reply) (yes|no|s[ií])\b|\bcomenta que s[ií]\b", re.I)


def cut_off(ep):
    """Last spoken lines that stop in the middle of a sentence ("Comment yes, because" / "..., porque")."""
    out = []
    for key, segs, _, _ in _shorts(ep):
        last = (segs or [{}])[-1]
        for f in ("text", "text_es"):
            t = (last.get(f) or "").strip()
            if CUT.search(t):
                out.append(f"{key}: the last line stops mid-sentence («{t[-45:]}»): end on a whole question a viewer can answer")
    return out


def opening_advice(ep):
    """Advice from the Jan 1 outside viewers and our own 72 h numbers: big lettering opens best; no "comment yes"."""
    out = []
    for key, segs, _, _ in _shorts(ep):
        if not segs:
            continue
        kind = (segs[0].get("chart") or {}).get("type")
        if kind in ("list", "text", "table", "tier", "versus"):
            out.append(f"{key}: opens on a {kind} card: two lines of big lettering that name the thing did better (kinetic)")
        if any(BEG.search(segs[-1].get(f) or "") for f in ("text", "text_es")):
            out.append(f"{key}: ends on 'comment yes': ask something a player wants to answer in a word")
    return out


def check(ep, langs=("en", "es"), today=None):
    """(blockers, advice): what the gate would hold on this script, before rendering it."""
    from . import approvals, sourcecheck, sources
    from .vice import factcheck, viewcheck
    today = today or dt.date.today()
    block, advice = [], []
    shorts = list(_shorts(ep))
    if not shorts:
        return block, advice
    found = [] if ep.get("total_search") else total_claims(ep)
    if found:  # advice only: say it less broadly, or record the search ("total_search": "Dec 24: looked for ... in ...")
        advice.append("total: " + " | ".join(found[:4]) + ": true only if you searched for the others. Reword (\"two ways, "
                      "according to guides\") or record the search in \"total_search\"")
    from . import countcheck  # Dec 25 (L-absence-claims, repeat 1): "two guides say" against the sites in the ledger
    # Dec 30: two or more missing words = the voice reads another sentence than the captions show (several of 31 corrected Shorts
    # would have aired that way): a blocker. One word can be spelled for the voice on purpose: advice.
    for x in old_spoken_lines(ep):
        (block if "," in x else advice).append(f"voice: {x} (written line changed? update the spoken one too)")
    if "es" in langs and wants_spanish(ep):   # Dec 30: words the free voice can't say clearly, before the render
        from . import pronounce_check
        block += [f"voice: {r['where']}: {b}" for r in pronounce_check.static(ep) for b in r["block"]]
    advice += [f"count: {x}" for x in countcheck.problems(ep)[0]]
    for x in cut_off(ep):   # Jan 1, 2027: four of five outside viewers took the "because" loop for a broken cut
        block.append(f"ending: {x}")
    advice += opening_advice(ep)
    advice += [f"quote: «{x}» starts with the map list's number, which changes: quote it without the number"
               for x in numbered_quotes(ep)[:3]]
    # 1: facts (gate condition 1): 2+ sources, and the claim ledger BEFORE the render (owner Dec 8)
    if len(ep.get("sources") or []) < 2:
        block.append("fewer than 2 sources in the episode")
    if ep.get("claims"):
        sv = sources.evaluate(ep)  # unsupported / over-confident / cut / removed claims, wording vs evidence
        block += ["claims: " + b for b in sv["blockers"]]
        advice += ["claims: " + a for a in sv["advice"][:5]]
        # Dec 23 (upgrade scan round 2 F5-production-backup-signal): ADVICE only, never a blocker and no instruction to
        # change a source: quotes on hosts the GitHub backup's runner could not read in its rehearsals (that backup
        # holds such a Short whenever it must re-check the facts itself); no rehearsal data = "unknown", never "0"
        try:
            line = sourcecheck.backup_line(ep)
        except Exception as e:  # noqa: BLE001 - advice must never stop the check
            line = f"backup: unknown (the rehearsal readability check failed: {type(e).__name__})"
        if line:
            advice.append(line)
        if "es" in langs and wants_spanish(ep):
            # Dec 22 (audit F7): a Spanish line that matches none of its claim's keywords is never hedge-checked or
            # removed-claim-checked ("Key Cloner" vs "clonador de llaves"): a hedged material claim needs keywords_es
            for c, where in sources.spanish_keyword_gaps(ep):
                msg = (f"{where}.text_es shows none of the keywords of {c.get('claim', '')[:60]!r}: add its Spanish "
                       "words as \"keywords_es\"")
                if c.get("material", True) and c.get("wording") == "hedged":
                    block.append(f"claims: {msg} (the hedge check can't read that line)")
                else:
                    advice.append(f"claims: {msg}")
    else:
        try:
            req_from = json.loads((ROOT / "config" / "channel.json").read_text()).get("claims_required_from")
        except (OSError, ValueError):
            req_from = None
        if req_from and today.isoformat() >= req_from:
            block.append("no claim ledger yet: validate the claims before rendering (\"claims\": evidence read "
                         "directly, independence, confidence, wording; python -m studio.sources episodes/<slug>.json)")
    # 2-5: the QA's script checks (hooks, script length, card pictures, layouts, titles with '#<number>')
    vb, vw = viewcheck.check(ep)
    block += ["QA: " + b for b in vb]
    from . import lanes  # Dec 24 (decision brand-lanes-dec24): videos that aren't about GTA 6
    block += lanes.problems(ep) + lanes.mod_problems(ep)
    # Dec 25: "confirmed" without an official source (mods + trophies) only stopped at studio.vice publish, after the render
    block += [f"facts: {x['where']}: {x['text'][:90]} ({x['fix'][:90]})" for x in factcheck.check_episode(ep)
              if x["level"] == "fail"]
    advice += vw
    for key, segs, title_en, title_es in shorts:
        emo = approvals.emoji_on_card(segs)
        if emo:
            block.append(f"{key}: emoji on a card (no emoji glyphs in the card fonts): " + "; ".join(emo[:3]))
        if "en" in langs and not ep.get("es_only") and title_en and lanes.title_problem(ep, title_en):
            block.append(f"{key}: English {lanes.title_problem(ep, title_en)}")
        if "es" in langs and wants_spanish(ep):
            if not all(x.get("text_es") for x in segs):
                block.append(f"{key}: a segment has no Spanish line (text_es)")
            if not title_es:
                block.append(f"{key}: no Spanish title")
            elif lanes.title_problem(ep, title_es):
                block.append(f"{key}: Spanish {lanes.title_problem(ep, title_es)}")
            eng = approvals.english_on_spanish(segs)
            if eng:
                block.append(f"{key}: English words on the Spanish Short's screen: " + "; ".join(eng[:3]))
            try:
                voice = ep.get("voice_es") or json.loads((ROOT / "config" / "channel.json").read_text()).get("voice_es")
            except (OSError, ValueError):
                voice = "piper:es_MX"
            unclear = approvals.piper_unclear(segs, voice)
            if unclear:
                block.append(f"{key}: Spanish narration the free voice can't say clearly: " + "; ".join(unclear[:2]))
    return block, advice


def log(slug, block, skipped=None, path=None):
    path = Path(path or LOG)
    rec = {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "slug": slug, "pass": not block,
           "blockers": [b[:160] for b in block[:8]]}
    if skipped:
        rec["skipped"] = skipped
    with path.open("a") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def stats(path=None):
    """First-try pass rate: of the episodes checked, how many passed on their first preflight (later fixes count as
    second tries). Measures the script quality reaching the render step, next to the gate's first-pass metric."""
    path = Path(path or LOG)
    if not path.exists():
        return "preflight: no runs logged yet"
    first = {}
    skips = 0
    for line in path.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        first.setdefault(r["slug"], r["pass"])
        skips += 1 if r.get("skipped") else 0
    if not first:
        return "preflight: no runs logged yet"
    ok = sum(1 for v in first.values() if v)
    return f"preflight: {ok}/{len(first)} episodes ({ok / len(first):.0%}) passed on the first check; skipped {skips}x"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("episode", nargs="?")
    ap.add_argument("--lang", choices=("en", "es"))
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--no-log", action="store_true", help="don't record this run (dry checks)")
    a = ap.parse_args(argv)
    if a.stats or not a.episode:
        print(stats())
        return 0
    ep = json.loads(Path(a.episode).read_text())
    block, advice = check(ep, (a.lang,) if a.lang else ("en", "es"))
    if not a.no_log:
        log(ep.get("slug", Path(a.episode).stem), block)
    print(json.dumps({"slug": ep.get("slug"), "pass": not block, "blockers": block, "advice": advice[:10]},
                     indent=1, ensure_ascii=False))
    return 1 if block else 0


if __name__ == "__main__":
    sys.exit(main())
