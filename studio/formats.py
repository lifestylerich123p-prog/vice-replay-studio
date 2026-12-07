"""Three presentation recipes for Shorts (owner Dec 7 'Project continuation': move beyond repetitive map animations,
keep our identity, compelling visuals in the first second, no long intros, genuine value).

Each recipe only arranges what the renderer already has (studio/make_video.py, charts.py, vicecards.py, mappins.py):
no new render code. A recipe scaffolds an episode JSON with the right card order, first frame and pacing; the claims
ledger, sources and final words are still written by hand, and studio.vice publish + studio/approvals.py stay the gate
(an empty ledger or a TODO line can't pass).

    python -m studio.formats list
    python -m studio.formats new step-tutorial gta6-bank-vault-how --title "GTA 6 how to open a bank vault" \
        --steps "Ocean Beach|Find a big bank;Vice City|Follow the armored truck"
    python -m studio.formats new location-intro gta6-x-where --title "Where is X in GTA 6" --place "Key Lento" \
        --from "Vice City" --photo media/official/<exact-place>.jpg
    python -m studio.formats new map-challenge gta6-x-quiz --title "Find X on the GTA 6 map" --place "Key Lento" \
        --options "Key Lento;Port Gellhorn;Ambrosia"
    python -m studio.formats check episodes/<slug>.json     # recipe rules: first frame, words, card order, TODOs

Recipes (the why: content/learn/competitor-channels.json + the Dec 6 scout; EN how-tos of 46-75 s ran 1.61x the
channel median on the competitors we track, and our own Nov 22-Dec 6 data put search-answer Shorts first):
- step-tutorial (22-29 s, 60-75 words: studio.vice publish blocks a Short over 75 words): the payoff as a kinetic card ON the finished picture of card 2 (the renderer's payoff-first
  frame): the map `steps` when the stops are labels printed on Rockstar's map, else a `list` (e.g. guide district
  names, which the map rule keeps off the map); then one numbered `countdown` card per step, then a one-tap prompt.
- location-intro (17-29 s, "cinematic"): frame 1 = the place's own official screenshot full-bleed under ONE line of
  lettering (its name), slow push-in; then a `route` from a place viewers know to the pin; then one detail card.
- map-challenge (15-25 s): frame 1 = a 3-option `quiz` card ("Where is X?") with the countdown; then the `area`/zoom
  reveal on the official map; then the comment prompt ("Got it? ✅ or 😭"). Answers come from site/map-pins.json.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODO = "TODO"

RECIPES = {
    "step-tutorial": {
        "label": "Step tutorial (22-29 s)",
        "format": "tutorial", "category": "tutorial", "hook_type": "immediate-answer",
        "first_frame": "payoff kinetic card on the finished numbered steps map",
        "seconds": (22, 29), "words": (55, 75),  # Dec 7: viewcheck blocks > 75 words
    },
    "location-intro": {
        "label": "Cinematic location intro (17-29 s)",
        "format": "search-answer", "category": "location", "hook_type": "place-reveal",
        "first_frame": "the place's own official screenshot, full-bleed, one line of lettering (its name)",
        "seconds": (17, 29), "words": (45, 75),
    },
    "map-challenge": {
        "label": "Map challenge (15-25 s)",
        "format": "quiz", "category": "experiment", "hook_type": "question",
        "first_frame": "3-option quiz card 'Where is X?' with the countdown running",
        "seconds": (15, 25), "words": (35, 65),
    },
}

WPS = 2.6  # Kokoro af_heart at our speed: ~2.6 words a second (Nov 22-Dec 6 renders)


def _seg(headline, text, chart, headline_es=None, text_es=None, chart_es=None, **extra):
    seg = {"headline": headline, "headline_es": headline_es or f"{TODO}: {headline}",
           "text": text, "text_es": text_es or f"{TODO}: Spanish line (natural Latin American Spanish, its own words)",
           "chart": chart}
    seg["chart_es"] = chart_es or dict(chart, locale="es", **({"label": f"{TODO}: {chart['label']}"}
                                                              if chart.get("label") else {}))
    seg.update(extra)
    return seg


def _steps(spec):
    out = []
    for part in [p for p in (spec or "").split(";") if p.strip()]:
        at, _, label = part.partition("|")
        out.append({"at": at.strip(), "label": (label or at).strip()})
    return out


def _base(recipe, slug, title):
    r = RECIPES[recipe]
    return {
        "title": title, "slug": slug, "recipe": recipe, "format": r["format"], "category": r["category"],
        "use_gameplay": False, "music": "none", "sfx": False,
        "claim_status": "community-found", "hook_type": r["hook_type"], "first_frame": r["first_frame"],
        "short_title": f"{title} #GTA6",
        "short_title_options": [f"{title} #GTA6"],
        "short_description": f"{TODO}: first line answers the search ({title}); sources named; not affiliated line",
        "short_es": {"title": f"{TODO}: natural Latin American search phrase with 'GTA 6', max one hashtag",
                     "description": f"{TODO}: first line answers the question in Spanish"},
        "short_playlist": "GTA 6 Shorts",
        "pinned_comment": "Found it? Reply ✅ — or 😭",
        "short_pinned_comment_es": "¿Lo encontraste? Responde ✅ — o 😭",
        "sources": [],
        "claims": [],
    }


def new(recipe, slug, title, steps=None, place=None, frm=None, photo=None, options=None):
    if recipe not in RECIPES:
        raise ValueError(f"unknown recipe {recipe!r}: {', '.join(RECIPES)}")
    ep = _base(recipe, slug, title)
    if recipe == "step-tutorial":
        st = _steps(steps) or [{"at": f"{TODO}: place", "label": f"{TODO}: step 1"}]
        short = [
            _seg("THE ANSWER", f"{TODO}: the answer in one sentence, said first.",
                 {"type": "kinetic", "lines": [f"{TODO}: 2-3 WORD", "ANSWER"], "pink": ["ANSWER"]}),
            _seg("THE STEPS", f"{TODO}: one line naming the {len(st)} stops.",
                 {"type": "map", "style": "steps", "steps": st, "src": f"{TODO}: guide names"}),
        ]
        for n, s in enumerate(st, 1):
            short.append(_seg(f"STEP {n}", f"{TODO}: step {n}, one sentence, what to do there.",
                              {"type": "countdown", "n": n, "of": len(st), "label": s["label"], "sub": f"{TODO}"}))
        short.append(_seg("YOUR TURN", f"{TODO}: one-tap prompt that loops back to the first card.",
                          {"type": "kinetic", "lines": ["DID IT WORK?", "✅ OR 😭"], "pink": ["✅"]}))
    elif recipe == "location-intro":
        place = place or f"{TODO}: place printed on the map"
        first = {"type": "kinetic", "lines": [place.upper()], "pink": [place.upper()]}
        if photo:
            first["bg"] = f"photo:{photo}"
        short = [
            _seg(place.upper(), f"{TODO}: the place and why you'd go, under 12 words.", first, payoff=False),
            _seg("HOW TO GET THERE", f"{TODO}: from {frm or 'a place viewers know'}, the direction in one line.",
                 {"type": "map", "style": "route", "from": frm or f"{TODO}: known place", "at": place,
                  "label": f"{TODO}: label", "src": f"{TODO}: guide names"}),
            _seg("WHAT'S THERE", f"{TODO}: the one detail worth the trip.",
                 {"type": "list", "title": f"{TODO}: AT {place.upper()}", "items": [[f"{TODO}", "YES"]]}),
        ]
    else:  # map-challenge
        opts = [o.strip() for o in (options or "").split(";") if o.strip()] or [f"{TODO}: A", f"{TODO}: B", f"{TODO}: C"]
        place = place or opts[0]
        answer = opts.index(place) if place in opts else 0
        q = {"type": "quiz", "tag": "MAP", "q": f"{TODO}: Where is ...?", "options": opts, "answer": answer}
        short = [
            _seg("WHERE IS IT?", f"{TODO}: the question, then 'three seconds'.", q),
            _seg("THE ANSWER", f"{TODO}: the answer and how guides place it.",
                 {"type": "map", "style": "area", "at": place, "r": 0.025, "label": f"{TODO}: label",
                  "src": f"{TODO}: guide names"}),
            _seg("GOT IT?", f"{TODO}: one-tap prompt.",
                 {"type": "kinetic", "lines": ["GOT IT?", "✅ OR 😭"], "pink": ["✅"]}),
        ]
    ep["short"] = short
    return ep


def _words(text):
    return len(re.findall(r"[\w'’]+", text or ""))


def check(ep):
    """Recipe rules as warnings (the publish gate stays the only blocker). Returns a list of strings."""
    out = []
    recipe = ep.get("recipe")
    if recipe not in RECIPES:
        return [f"no recipe (one of {', '.join(RECIPES)})"]
    r = RECIPES[recipe]
    segs = ep.get("short") or []
    if not segs:
        return ["no short segments"]
    blob = json.dumps(ep, ensure_ascii=False)
    if TODO in blob:
        out.append(f"{blob.count(TODO)} TODO left")
    words = sum(_words(s.get("text")) for s in segs)
    lo, hi = r["words"]
    if not lo <= words <= hi:
        out.append(f"{words} words: {recipe} wants {lo}-{hi} (~{r['seconds'][0]}-{r['seconds'][1]} s)")
    first = (segs[0].get("chart") or {}).get("type")
    second = (segs[1].get("chart") or {}).get("type") if len(segs) > 1 else None
    if recipe == "step-tutorial":
        from . import charts
        if first != "kinetic" or second not in charts.PAYOFF_TYPES:
            out.append("step-tutorial: card 1 must be the kinetic answer and card 2 a finished picture (map steps/area, "
                       "list...) so the payoff shows in the first frame")
    elif recipe == "location-intro":
        if first != "kinetic" or not str(segs[0]["chart"].get("bg", "")).startswith("photo:"):
            out.append("location-intro: card 1 needs the place's own official screenshot as 'bg': 'photo:...'")
        elif not (ROOT / segs[0]["chart"]["bg"][6:]).exists():
            out.append(f"location-intro: photo not found: {segs[0]['chart']['bg'][6:]}")
        if len(segs[0]["chart"].get("lines", [])) > 1:
            out.append("location-intro: one line of lettering on the first frame")
        if _words(segs[0].get("text")) > 12:
            out.append("location-intro: first line over 12 words (no long intros)")
    elif recipe == "map-challenge":
        if first != "quiz":
            out.append("map-challenge: card 1 must be the quiz")
        if second != "map":
            out.append("map-challenge: card 2 must be the map reveal")
    for i, s in enumerate(segs):
        if s.get("chart") and not s.get("chart_es"):
            out.append(f"segment {i + 1}: chart without chart_es")
    if not ep.get("claims"):
        out.append("no claims ledger (studio.sources): the gate will block it")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.formats", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    n = sub.add_parser("new")
    n.add_argument("recipe", choices=sorted(RECIPES))
    n.add_argument("slug")
    n.add_argument("--title", required=True)
    n.add_argument("--steps")
    n.add_argument("--place")
    n.add_argument("--from", dest="frm")
    n.add_argument("--photo")
    n.add_argument("--options")
    n.add_argument("--force", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("episode")
    a = ap.parse_args(argv)
    if a.cmd == "list":
        for k, r in RECIPES.items():
            print(f"{k:15} {r['label']}: first frame = {r['first_frame']}")
        return 0
    if a.cmd == "new":
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,80}", a.slug):
            print("slug: lowercase letters, digits and dashes", file=sys.stderr)
            return 2
        path = ROOT / "episodes" / f"{a.slug}.json"
        if path.exists() and not a.force:
            print(f"{path.relative_to(ROOT)} exists (use --force to overwrite)", file=sys.stderr)
            return 1
        ep = new(a.recipe, a.slug, a.title, a.steps, a.place, a.frm, a.photo, a.options)
        path.write_text(json.dumps(ep, ensure_ascii=False, indent=2) + "\n")
        print(f"wrote {path.relative_to(ROOT)}; fill every TODO, the claims ledger and sources, then "
              f"python -m studio.formats check {path.relative_to(ROOT)}")
        return 0
    ep = json.loads(Path(a.episode).read_text())
    issues = check(ep)
    for line in issues:
        print(f"- {line}")
    print("OK" if not issues else f"{len(issues)} recipe warning(s)")
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
