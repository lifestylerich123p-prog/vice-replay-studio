"""Presentation recipes for Shorts (owner Dec 7 'Project continuation': move beyond repetitive map animations,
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
    python -m studio.formats new multi-reveal gta6-x-spots-es --title "GTA 6: 2 tiendas + el código" --es-only \
        --finds "Little Cuba|Tienda 1;Vice Beach|Tienda 2" --payoff "CÓDIGO 0451"   # opt-in hypothesis, see below
    python -m studio.formats new proof-demo gta6-ps5-ssd-install --title "How to install an SSD in PS5 for GTA 6" \
        --question "Move this spacer first?" --wrong "SPACER LEFT|✗" --right "SPACER AT YOUR SSD'S SIZE|✓" \
        --steps "power-off.jpg|Off, unplugged, cooled;slot.jpg|Slot cover off" --result format-screen.jpg
    python -m studio.formats check episodes/<slug>.json     # recipe rules: first frame, words, card order, TODOs
    python -m studio.formats review episodes/<slug>.json    # creative standard: the 6 priorities (report-only)
    python -m studio.formats variety [--lang en|es]         # are the next booked Shorts all one visual template?
                                                            # + repeated closers / first cards (report-only)

Recipes (the why: content/learn/competitor-channels.json + the Dec 6 scout; EN how-tos of 46-75 s ran 1.61x the
channel median on the competitors we track, and our own Nov 22-Dec 6 data put search-answer Shorts first):
- step-tutorial (English 15-20 s, at most 50 words and 3 steps since Dec 23; Spanish keeps 22-29 s / 55-75 words until
  es-guia-numerada-2026-12 is read; studio.vice publish blocks any Short over 75 words): card 1 = a kinetic hook that
  states the RESULT, ON the finished picture of card 2 (the renderer's payoff-first frame; the new targets apply to
  episodes scaffolded since Dec 23, "recipe_version": 2, or carrying "look": 2; older files keep 22-29 s / 55-75
  words in `check`, so a booked How-To is never told to cut words); card 2 = the map `steps`
  only when the stops are labels printed on Rockstar's map, else ONE finished-result picture (a single-row result
  card, a diagram, or step 1 itself); then one numbered `countdown` card per step, an optional catch/bonus card after
  5 s from the claims ledger, then the closer. Why (fun-to-watch review, Dec 23): the length argument holds (at 20+ s
  our how-tos held 55.9% viewed vs 68.7% for all Shorts that long, n=7); "how-tos are our worst type" did NOT survive
  the verifier's re-classification, and a multi-row list as card 2 is only a soft writing preference (n=7, confounded).
- location-intro (17-29 s, "cinematic"): frame 1 = the place's own official screenshot full-bleed under ONE line of
  lettering (its name), slow push-in; then a `route` from a place viewers know to the pin; then one detail card.
- map-challenge (15-25 s): frame 1 = a 3-option `quiz` card ("Where is X?") with the countdown; then the `area`/zoom
  reveal on the official map; then the one-tap prompt (text-only card: emoji draw as boxes). Answers come from
  site/map-pins.json.
- multi-reveal (15-19 s, at most 50 words EN, 4-6 cards; OPT-IN HYPOTHESIS, pre-registered in
  docs/EXPERIMENT-BACKLOG.md): a kinetic hook promising a set ON find #1's finished map; find #1 pinned by ~3.5 s;
  find #2 revealed between 6 and 10 s; the last payoff (code, reward or catch) at ~11-13 s; then the loop closer; every
  pin line at least 2.5 s; tagged "structure": "multi-reveal". Every find from the claims ledger with 2+ sources
  (python -m studio.sources lookup first) and a fresh grouping that passes the duplicate check. An outcome-blind
  proxy showed no difference and 4 Shorts carry the effect, so it stays capped at a few Shorts.
- proof-demo (20-29 s, owner Dec 7 'Post-deployment growth priorities' #2-#3): a real demonstration on OUR OWN
  pictures (media/hardware/ or media/gameplay/, rights record owner-hardware-photos / owner-gameplay): frame 1 = the
  practical question or the common mistake as a WRONG/RIGHT `versus` on the real photo; then one numbered step per
  photo (the photo IS the proof), then the finished result on screen (the satisfying conclusion), then a prompt.
  Steps only from the manufacturer's own instructions (claims ledger).
- diagram-demo (20-29 s, owner Dec 7 handoff review #6: the photo-free alternative when our own pictures aren't
  available): the same order as proof-demo, drawn as OUR OWN diagrams (studio/diagrams.py -> media/diagrams/, rights
  record vice-replay-diagrams, every picture tagged ILLUSTRATION) on `diagram` cards over the Vice City set. Diagrams
  explain, they don't prove: the review's `proof` check stays false for it, and details that differ between product
  models are left out of the drawings.

Fun to watch (Dec 23, content/episode-format.md): new scaffolds write the recipe's mood bed + SFX and "sound": 2 +
"look": 2 (the renderer's new sound plan and card look; episodes without the keys render exactly as before), except
English map/location recipes while en-route-card-2026-12 / en-named-next run (`english_map_hold`): those keep today's
audio with a "music_reason". The closers are text-only (the old '✅ OR 😭' card drew two boxes and the gate blocks
emoji on cards). `review` adds report-only notes (music off without a reason, closer kind, the still opening, map
zoom, step count, the multi-reveal timing); `variety` also counts repeated closers and first cards.

Creative standard (owner Dec 7 #2; `review`, report-only, the gate stays the only blocker): immediate attention,
a useful answer, visual proof, an original demonstration, sustained interest, a satisfying conclusion, measured by
observable proxies on the episode JSON (never a prediction of views). `variety` flags a run of booked Shorts that
share one visual template (first card + background), because the owner asked for several distinct formats that
keep the recognizable identity.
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
        "label": "Step tutorial (EN 15-20 s, ES 22-29 s)",
        "format": "tutorial", "category": "tutorial", "hook_type": "immediate-answer",
        "first_frame": "kinetic hook stating the result on card 2's finished picture (map steps or one result card)",
        # Dec 23 (fun-to-watch P3, English only): shorter, at most 3 countdown steps; the length argument holds, the
        # 'worst type' claim did not survive re-classification. Dec 7: viewcheck blocks > 75 words.
        "seconds": (15, 20), "words": (32, 50), "max_steps": 3,
        # Spanish keeps the old targets until es-guia-numerada-2026-12 has its readout
        "seconds_es": (22, 29), "words_es": (55, 75),
        "mood": "bright",
    },
    "location-intro": {
        "label": "Cinematic location intro (17-29 s)",
        "format": "search-answer", "category": "location", "hook_type": "place-reveal",
        "first_frame": "the place's own official screenshot, full-bleed, one line of lettering (its name)",
        "seconds": (17, 29), "words": (45, 75), "mood": "night",
    },
    "map-challenge": {
        "label": "Map challenge (15-25 s)",
        "format": "quiz", "category": "experiment", "hook_type": "question",
        "first_frame": "3-option quiz card 'Where is X?' with the countdown running",
        "seconds": (15, 25), "words": (35, 65), "mood": "night",
    },
    "proof-demo": {
        "label": "Proof demo on our own pictures (20-29 s)",
        "format": "tutorial", "category": "tutorial", "hook_type": "mistake",
        "first_frame": "the common mistake or practical question as WRONG/RIGHT on our own real photo",
        "seconds": (20, 29), "words": (50, 75), "mood": "bright",
    },
    "diagram-demo": {
        "label": "Diagram demo on our own drawings (20-29 s)",
        "format": "tutorial", "category": "tutorial", "hook_type": "mistake",
        "first_frame": "the common mistake as a WRONG/RIGHT diagram we drew (tagged ILLUSTRATION)",
        "seconds": (20, 29), "words": (50, 75), "mood": "bright",
    },
    # Dec 23 (fun-to-watch P4): OPT-IN hypothesis, capped at a few Shorts, pre-registered in docs/EXPERIMENT-BACKLOG.md
    "multi-reveal": {
        "label": "Multi-reveal (15-19 s, opt-in hypothesis)",
        "format": "search-answer", "category": "location", "hook_type": "immediate-answer",
        "first_frame": "kinetic hook promising the set, on find #1's finished map",
        "seconds": (15, 19), "words": (32, 50), "mood": "night",
    },
}
# Dec 23 (fun-to-watch): the renderer's new sound plan (voice-normalised mix, reveal hits, bar-aligned bed) and card look
# (countdown slab de-duplication, neutral photo rotation + tint alternation) apply only to episodes with these keys, so
# booked and reserve Shorts re-render exactly as before
ENGINE = {"sound": 2, "look": 2}
# Dec 24 (review): every scaffold since Dec 23 writes "recipe_version": 2. Since Dec 24 it is a render key
# too (renderdeps.SHARED_KEYS: scenery rotation, narration pinned to the picture's timeline). check() and the how-to notes use the Dec 23 targets only for
# these (or for episodes carrying the new "look": 2); every episode written before keeps the targets it was written and
# gate-approved against, so a booked or reserve How-To never gets a "cut words" warning (cutting = a re-render + a new
# gate evaluation).
RECIPE_VERSION = 2
BEFORE_DEC23 = {"step-tutorial": {"seconds": (22, 29), "words": (55, 75)}}
MAP_RECIPES = ("location-intro", "map-challenge", "multi-reveal")
# no English map/location format change while these run (en-route-card-2026-12 'interaction'; en-named-next end card)
EN_MAP_HOLD = ("en-route-card-2026-12", "en-named-next")
GAP = 0.45  # seconds of pause between two cards in our renders (output/*/<video>.timings.json)
OWN_MEDIA = ("media/hardware/", "media/gameplay/")  # our own captures: the 'original demonstration' pictures
OWN_DIAGRAMS = "media/diagrams/"  # our own drawings (studio/diagrams.py): they demonstrate, they don't prove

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


def new_style(ep):
    """True for an episode written for the Dec 23 rules: scaffolded since then ("recipe_version": 2). The sound/look keys
    alone don't count: an older Short upgraded to the new sound and look (owner Dec 23 'approve any change that will
    help', decision approve-helpful-changes-dec23) keeps the targets it was written against, so its check() result
    and notes stay exactly as they were."""
    try:
        version = int((ep or {}).get("recipe_version") or 0)
    except (TypeError, ValueError):
        version = 0
    return version >= RECIPE_VERSION


def targets(recipe, ep):
    """((lo, hi) words, (lo, hi) seconds, spanish) that check() measures an episode against."""
    r = RECIPES[recipe]
    if not new_style(ep):  # the targets the file was written against; its spoken words were counted from "text"
        old = BEFORE_DEC23.get(recipe, r)
        return old["words"], old["seconds"], False
    if ep.get("es_only") and "words_es" in r:
        return r["words_es"], r["seconds_es"], True
    return r["words"], r["seconds"], False


def english_map_hold(path=None):
    """The running experiments that freeze the English map/location format (unreadable file = assume they run)."""
    try:
        d = json.loads(Path(path or ROOT / "content" / "learn" / "experiments.json").read_text())
    except (OSError, ValueError):
        return list(EN_MAP_HOLD)
    running = {e.get("id") for e in d.get("experiments", []) if str(e.get("status", "")).startswith("running")}
    return [x for x in EN_MAP_HOLD if x in running]


def _audio(recipe, es_only=False, hold=None):
    """Dec 23 (fun-to-watch P1): the recipe's mood bed + SFX and the new sound/look keys; English map/location recipes
    keep today's silent scaffold while the English map experiments run (Spanish-only episodes: straddle recorded in
    experiments.json)."""
    out = {"mood": RECIPES[recipe]["mood"]}
    hold = (english_map_hold() if hold is None else hold) if recipe in MAP_RECIPES and not es_only else []
    if hold:
        out.update(music="none", sfx=False,
                   music_reason=f"English map/location format unchanged while {' + '.join(hold)} run; the Dec 23 "
                                f"sound/look upgrade waits for their readouts")
    else:
        out.update(ENGINE)
    return out


def _base(recipe, slug, title, es_only=False, hold=None):
    r = RECIPES[recipe]
    return {
        "title": title, "slug": slug, "recipe": recipe, "recipe_version": RECIPE_VERSION,
        "format": r["format"], "category": r["category"],
        "use_gameplay": False, **_audio(recipe, es_only, hold), **({"es_only": True} if es_only else {}),
        **({"structure": "multi-reveal"} if recipe == "multi-reveal" else {}),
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


def _photo(name):
    name = (name or "").strip()
    if not name:
        return f"photo:media/hardware/{TODO}-photo.jpg"
    return "photo:" + (name if "/" in name else f"media/hardware/{name}")


CLOSER_TODO = (f"{TODO}: one-tap prompt written from THIS Short's hook that hands back into line 1 (no open opinion "
               f"question, no site plug)")


def _closer(en, es):
    """A text-only one-tap closing card (Dec 23, fun-to-watch P5: the old scaffold's '✅ OR 😭' drew two boxes in the
    headline font and the gate blocks emoji on cards)."""
    return _seg("YOUR TURN", CLOSER_TODO, {"type": "kinetic", "lines": list(en), "pink": [en[-1]]},
                chart_es={"type": "kinetic", "lines": list(es), "pink": [es[-1]], "locale": "es"})


def _printed(at):
    """A stop named exactly as a label printed on Rockstar's map (studio/mappins.py PLACES)."""
    from . import mappins
    return any(k.lower() == str(at).strip().lower() for k in mappins.PLACES)


def new(recipe, slug, title, steps=None, place=None, frm=None, photo=None, options=None,
        question=None, wrong=None, right=None, result=None, finds=None, catch=None, payoff=None, es_only=False,
        hold=None):
    if recipe not in RECIPES:
        raise ValueError(f"unknown recipe {recipe!r}: {', '.join(RECIPES)}")
    ep = _base(recipe, slug, title, es_only, hold)
    if recipe == "step-tutorial":
        st = _steps(steps) or [{"at": f"{TODO}: place", "label": f"{TODO}: step 1"}]
        most = RECIPES[recipe]["max_steps"]
        if len(st) > most and not es_only:
            raise ValueError(f"step-tutorial: at most {most} steps in English; make a connected set (each part names "
                             f"the next and carries its own answer)")
        # card 2: the map steps only when every stop is a printed map label, else ONE finished-result picture
        second = ({"type": "map", "style": "steps", "steps": st, "src": f"{TODO}: guide names"}
                  if all(_printed(x["at"]) for x in st) else
                  {"type": "list", "title": f"{TODO}: THE RESULT", "items": [[f"{TODO}: what you end up with", "DONE"]]})
        short = [
            _seg("THE RESULT", f"{TODO}: the result the viewer gets, said first, under 10 words.",
                 {"type": "kinetic", "lines": [f"{TODO}: 2-3 WORD", "RESULT"], "pink": ["RESULT"]}),
            _seg("THE STEPS" if second["type"] == "map" else "THE RESULT",
                 f"{TODO}: one short line on the finished picture ({len(st)} steps).", second),
        ]
        for n, s in enumerate(st, 1):
            short.append(_seg(f"STEP {n}", f"{TODO}: step {n}, one sentence, what to do there.",
                              {"type": "countdown", "n": n, "of": len(st), "label": s["label"], "sub": f"{TODO}"}))
        if catch:  # optional, after 5 s: the detail most players miss, from the claims ledger
            short.append(_seg("THE CATCH", f"{TODO}: the catch in one sentence (claims ledger).",
                              {"type": "kinetic", "lines": [catch.upper()], "pink": [catch.upper()]}))
        short.append(_closer(["WORKED?", "YES OR NO"], ["¿TE SALIÓ?", "¿SÍ O NO?"]))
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
    elif recipe == "proof-demo":
        def side(spec, mark):
            label, _, value = (spec or f"{TODO}: label|{mark}").partition("|")
            return [label.strip(), (value or mark).strip()]
        st = _steps(steps) or [{"at": "", "label": f"{TODO}: step 1"}]
        first = {"type": "versus", "a": side(wrong, "✗"), "b": side(right, "✓"), "winner": "b",
                 "bg": _photo(photo or st[0]["at"])}
        short = [_seg((question or f"{TODO}: the question").upper(),
                      f"{TODO}: the question or the mistake in under 12 words.", first, payoff=False)]
        for n, s in enumerate(st, 1):
            short.append(_seg(f"STEP {n}", f"{TODO}: step {n} in one sentence, the manufacturer's words.",
                              {"type": "countdown", "n": n, "of": len(st), "label": s["label"], "sub": "",
                               "bg": _photo(s["at"])}, payoff=False))
        short.append(_seg("THE RESULT", f"{TODO}: what you see when it worked.",
                          {"type": "kinetic", "lines": [f"{TODO}: IT WORKED"], "pink": [], "bg": _photo(result)},
                          payoff=False, result=True))
        short.append(_seg("YOUR TURN", f"{TODO}: one-tap prompt.",
                          {"type": "kinetic", "lines": ["DID IT WORK", "FIRST TRY?"], "pink": ["FIRST TRY?"]}))
    elif recipe == "diagram-demo":
        st = _steps(steps) or [{"at": "", "label": f"{TODO}: step 1"}]
        img = f"media/diagrams/{TODO}"
        short = [_seg((question or f"{TODO}: the question").upper(),
                      f"{TODO}: the question or the mistake in under 12 words.",
                      {"type": "diagram", "img": f"{img}/mistake-en.png", "bg": "vice"},
                      chart_es={"type": "diagram", "img": f"{img}/mistake-es.png", "bg": "vice", "locale": "es"},
                      payoff=False)]
        for n, s_ in enumerate(st, 1):
            short.append(_seg(f"STEP {n}", f"{TODO}: step {n} in one sentence, the manufacturer's words.",
                              {"type": "diagram", "img": f"{img}/step{n}-en.png", "n": n, "of": len(st), "bg": "vice"},
                              chart_es={"type": "diagram", "img": f"{img}/step{n}-es.png", "n": n, "of": len(st),
                                        "bg": "vice", "locale": "es"}, payoff=False))
        short.append(_seg("THE RESULT", f"{TODO}: what you see when it worked.",
                          {"type": "diagram", "img": f"{img}/result-en.png", "bg": "vice"},
                          chart_es={"type": "diagram", "img": f"{img}/result-es.png", "bg": "vice", "locale": "es"},
                          payoff=False, result=True))
        short.append(_seg("YOUR TURN", f"{TODO}: one-tap prompt.",
                          {"type": "kinetic", "lines": ["DID IT WORK", "FIRST TRY?"], "pink": ["FIRST TRY?"], "bg": "vice"}))
        ep["card_photos"] = False
    elif recipe == "multi-reveal":
        fs = _steps(finds) or [{"at": f"{TODO}: printed map label", "label": f"{TODO}: find {n}"} for n in (1, 2)]
        if not 2 <= len(fs) <= 3:
            raise ValueError("multi-reveal: 2 or 3 verified finds (--finds 'Place|label;Place|label')")
        last = (payoff or f"{TODO}: THE CODE").upper()
        short = [_seg("THE SET", f"{TODO}: promise the set in one line ({len(fs)} finds + the payoff), under 10 words.",
                      {"type": "kinetic", "lines": [f"{TODO}: {len(fs)} SPOTS", f"+ {TODO}: THE CODE"],
                       "pink": [f"{TODO}: {len(fs)} SPOTS"]})]
        for n, f in enumerate(fs, 1):  # find #1 pinned by ~3.5 s, find #2 revealed between 6 and 10 s
            short.append(_seg(f"FIND {n}", f"{TODO}: find {n} and where it is, 7+ words (a pin line runs 2.5 s+).",
                              {"type": "map", "at": f["at"], "n": n, "label": f["label"],
                               "src": f"{TODO}: guide names"}, answer=True))
        short.append(_seg("THE PAYOFF", f"{TODO}: the last payoff (code, reward or catch) from the claims ledger.",
                          {"type": "kinetic", "lines": [last], "pink": [last]}, answer=True))
        short.append(_closer(["FOUND THEM?", "YES OR NO"], ["¿LOS ENCONTRASTE?", "¿SÍ O NO?"]))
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
            _closer(["GOT IT?", "YES OR NO"], ["¿ACERTASTE?", "¿SÍ O NO?"]),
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
    segs = ep.get("short") or []
    if not segs:
        return ["no short segments"]
    keys = ("chart", "chart_es") if ep.get("short_es") else ("chart",)  # no short_es = an English-only Short
    blob = json.dumps(ep, ensure_ascii=False)
    if TODO in blob:
        out.append(f"{blob.count(TODO)} TODO left")
    (lo, hi), secs, es = targets(recipe, ep)  # a new Spanish-only Short against the Spanish targets
    words = sum(_words(s.get("text_es" if es else "text")) for s in segs)
    if not lo <= words <= hi:
        out.append(f"{words} words: {recipe} wants {lo}-{hi}{' (Spanish)' if es else ''} (~{secs[0]}-{secs[1]} s)")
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
    elif recipe == "multi-reveal":
        finds = [x for x in segs[1:] if (x.get("chart") or {}).get("type") == "map"]
        if first != "kinetic" or second != "map":
            out.append("multi-reveal: card 1 must be the kinetic hook promising the set and card 2 find #1's map "
                       "(payoff-first frame)")
        if len(finds) < 2:
            out.append("multi-reveal: 2+ separate verified finds, each on its own map card")
        if not 4 <= len(segs) <= 6:
            out.append(f"multi-reveal: {len(segs)} cards (4-6: hook, finds, last payoff, closer)")
        if ep.get("structure") != "multi-reveal":
            out.append('multi-reveal: tag the episode "structure": "multi-reveal" (readouts group it)')
    elif recipe == "map-challenge":
        if first != "quiz":
            out.append("map-challenge: card 1 must be the quiz")
        if second != "map":
            out.append("map-challenge: card 2 must be the map reveal")
    elif recipe == "proof-demo":
        if first != "versus":
            out.append("proof-demo: card 1 must be the WRONG/RIGHT versus (the mistake or question, on the photo)")
        for i, s in enumerate(segs[:-1]):
            bg = str((s.get("chart") or {}).get("bg", ""))
            if not bg.startswith("photo:") or not bg[6:].startswith(OWN_MEDIA):
                out.append(f"proof-demo: segment {i + 1} needs our own photo (bg photo:media/hardware/... or "
                           f"media/gameplay/...)")
            elif not (ROOT / bg[6:]).exists():
                out.append(f"proof-demo: photo not here yet: {bg[6:]}")
        if not any(s.get("result") for s in segs):
            out.append("proof-demo: no 'result' segment (the finished state on screen)")
    elif recipe == "diagram-demo":
        if first != "diagram":
            out.append("diagram-demo: card 1 must be the WRONG/RIGHT diagram")
        for i, s in enumerate(segs[:-1]):
            for key in keys:
                ch = s.get(key) or {}
                img = str(ch.get("img", ""))
                if ch.get("type") != "diagram" or not img.startswith(OWN_DIAGRAMS):
                    out.append(f"diagram-demo: segment {i + 1} {key} needs our own diagram (type diagram, img "
                               f"{OWN_DIAGRAMS}...)")
                elif not (ROOT / img).exists():
                    out.append(f"diagram-demo: diagram not drawn yet: {img} (python -m studio.diagrams <set>)")
        if ep.get("card_photos") is not False:
            out.append("diagram-demo: set \"card_photos\": false (no automatic game screenshot behind the drawings)")
        if not any(s.get("result") for s in segs):
            out.append("diagram-demo: no 'result' segment (the finished state on screen)")
    for i, s in enumerate(segs):
        for key in ("chart", "chart_es"):  # Dec 8: Anton has no emoji glyphs; '✅ OR 😭' rendered as two boxes
            ch = s.get(key) or {}
            drawn = " ".join(str(x) for x in (ch.get("lines") or []) + [ch.get("label", ""), ch.get("text", ""),
                                                                         ch.get("title", "")])
            if EMOJI.search(drawn):
                out.append(f"segment {i + 1} {key}: emoji in card lettering (the headline font draws them as boxes; "
                           f"keep emoji for titles/comments)")
        if s.get("chart") and not s.get("chart_es") and "chart_es" in keys:
            out.append(f"segment {i + 1}: chart without chart_es")
    if not ep.get("claims"):
        out.append("no claims ledger (studio.sources): the gate will block it")
    return out


def _secs(seg):
    return _words(seg.get("text")) / WPS


def _picture(seg, auto_photos=True):
    """What is behind a card as the renderer draws it (studio/make_video.py): 'photo' (a real picture: explicit bg, or
    the automatic official card photo when a card has no bg), 'map', 'gameplay', or None (lettering on the brand
    background: bg 'vice'/'gradient')."""
    ch = seg.get("chart") or {}
    bg = str(ch.get("bg", ""))
    if bg.startswith(("photo:", "still:")):
        return "photo"
    if ch.get("type") in ("map", "quiz") or ch.get("style") in ("route", "steps", "area"):
        return "map"
    if ch and not bg and auto_photos and seg.get("_card_photos", True):
        return "photo"
    if not ch and seg.get("media"):
        return "gameplay" if str(seg["media"]).startswith("media/gameplay/") else "photo"
    return None


def _auto(ep):
    from . import cardphotos
    return cardphotos.enabled(ep)


EMOJI = re.compile("[\u2600-\u27bf\u2b00-\u2bff\U0001f000-\U0001faff]")
PLUG = re.compile(r"\b(link|our site|website|profile|gift guide|subscribe|follow)\b", re.I)


def review(ep):
    """The owner's Dec 7 creative standard as six observable checks. Returns [(priority, ok, note)]; report-only."""
    segs = ep.get("short") or []
    if not segs:
        return [("attention", False, "no short segments")]
    from . import charts
    out, auto = [], _auto(ep)
    first = segs[0]
    fw, kind = _words(first.get("text")), (first.get("chart") or {}).get("type")
    nxt = (segs[1].get("chart") or {}).get("type") if len(segs) > 1 else None
    payoff_first = kind == "kinetic" and nxt in charts.PAYOFF_TYPES and first.get("payoff") is not False
    pic = "the next card's finished picture" if payoff_first else (
        "a real picture" if _picture(first, auto) else "the plain brand background")
    ok = bool(ep.get("hook_type") and ep.get("first_frame")) and fw <= 12 and (
        payoff_first or _picture(first, auto) is not None or kind in ("versus", "quiz"))
    out.append(("attention", ok, f"first line {fw} words, first card {kind or 'none'} on {pic}"))
    k = next((i for i, s in enumerate(segs) if s.get("answer") or s.get("result")
              or (s.get("chart") or {}).get("type") in charts.PAYOFF_TYPES + ("countdown", "versus")), None)
    at = sum(_secs(s) for s in segs[:k]) if k is not None else None
    out.append(("answer", at is not None and at <= 8,
                "no answer card (a map/list/steps/versus card, or mark the card \"answer\": true)" if at is None
                else f"the answer starts at ~{at:.0f} s"))
    pics = sum(1 for s in segs if _picture(s, auto))
    out.append(("proof", pics >= max(1, round(len(segs) * 0.6)),
                f"{pics}/{len(segs)} cards show a real picture, map or gameplay"))
    own = [s for s in segs if any(str(v).startswith(OWN_MEDIA) or str(v)[6:].startswith(OWN_MEDIA)
                                  for v in (s.get("media"), (s.get("chart") or {}).get("bg")) if v)]
    mapped = any((s.get("chart") or {}).get("type") == "map" for s in segs)
    drawn = [s for s in segs if str((s.get("chart") or {}).get("img", "")).startswith(OWN_DIAGRAMS)]
    out.append(("demonstration", bool(own or mapped or drawn), f"{len(own)} card(s) on our own captures" if own else
                ("shown on our own map pins/route" if mapped else
                 (f"illustrated on {len(drawn)} of our own diagrams (explains, not a real capture)" if drawn else
                  "stated, not shown: no own capture or map work"))))
    longest = max(_secs(s) for s in segs)
    runs, run, prev = 1, 1, None
    for s in segs:
        ch = s.get("chart") or {}  # a different picture behind the same card type is a visual change
        sig = (ch.get("type"), _picture(s, auto), ch.get("bg") if str(ch.get("bg", "")).startswith("photo:") else None)
        run = run + 1 if sig == prev else 1
        runs, prev = max(runs, run), sig
    out.append(("interest", longest <= 6 and runs <= 3,
                f"longest card ~{longest:.0f} s; {runs} identical cards in a row"))
    last = segs[-2] if len(segs) > 1 and _words(segs[-1].get("text")) <= 6 else segs[-1]
    plug = bool(PLUG.search(last.get("text") or ""))
    concl = (last.get("result") or (last.get("chart") or {}).get("type") in charts.PAYOFF_TYPES) and not plug
    out.append(("conclusion", bool(concl), "ends on a plug, not a result" if plug else
                ("ends on the result" if concl else "no result or recap card before the prompt")))
    return out


ONE_TAP = re.compile(r"\b(comment|reply|yes or no|comenta|responde|s[ií] o no)\b", re.I)
OPINION = re.compile(r"\b(what do you think|would you|which (one|would|is)|your favou?rite|best|worst|should|agree|"
                     r"qu[eé] opinas|cu[aá]l|prefieres|favorit[oa]|mejor|peor)\b", re.I)
DEVICES = ("callout", "zoom", "magnify")  # optional per-segment 'show it' devices (make_video.seg_effects)


def _starts(segs, lang="en"):
    """Estimated start second of each card: 0.2 s lead, the line, then the pause before the next card."""
    key = "text_es" if lang == "es" else "text"
    t, out = 0.2, []
    for x in segs:
        out.append(t)
        t += _words(x.get(key) or x.get("text")) / WPS + GAP
    return out


def closer_kind(text):
    """'plug' / 'opinion' when the last spoken line is a site plug or an open opinion question, else None."""
    t = (text or "").strip()
    if PLUG.search(t):
        return "plug"
    if t.endswith("?") and OPINION.search(t) and not ONE_TAP.search(t):
        return "opinion"
    return None


def _map_short(ep):
    return ep.get("recipe") in MAP_RECIPES or ep.get("category") == "location" or "spot" in ep


def review_notes(ep, hold=None):
    """Dec 23 fun-to-watch notes: report-only, never a failing priority, never a gate (the gate stays the only blocker).
    Returns a list of strings."""
    segs = ep.get("short") or []
    if not segs:
        return []
    out, es_only, fresh = [], bool(ep.get("es_only")), new_style(ep)
    hold = english_map_hold() if hold is None else hold
    lang = "es" if es_only else "en"
    gameplay = any(str(x.get("media", "")).startswith("media/gameplay/") for x in segs)
    if ep.get("music") == "none" and not ep.get("music_reason") and not gameplay:
        out.append('music off without a reason: Shorts carry the mood bed + SFX (content/learn/audio-requirements.json); '
                   'keep "music": "none" only with a "music_reason" (e.g. owner gameplay with its own game sound)'
                   + ("" if fresh else " - for new Shorts: a booked or reserve file keeps its approved audio (changing "
                                       "it means a re-render and a new gate evaluation)"))
    english_map = _map_short(ep) and not es_only
    if all(k in ep for k in ENGINE):
        if english_map and hold:
            out.append(f'"sound"/"look" on an English map/location Short while {" + ".join(hold)} run: remove them '
                       f'(no English format change during the test)')
    elif not (english_map and hold):  # an English map/location Short without them is right while the hold lasts
        out.append('no "sound": 2 / "look": 2: renders exactly as before (right for booked and reserve files); a new '
                   'Short carries both, except English map/location Shorts while en-route-card-2026-12 / en-named-next run')
    kinds = [(x.get("chart") or {}).get("type") for x in segs]
    if kinds[0] == "map":
        out.append("opens on a bare map card: it must move in the first ~4 s (target: no still stretch >= 1.5 s at "
                   "-40 dB; python -m studio.rendercheck reports it)")
    tutorial = ep.get("recipe") == "step-tutorial" or ep.get("category") in ("how-to", "tutorial")
    if tutorial and not es_only and fresh:  # Dec 24: new Shorts only; a booked/reserve How-To is never re-cut
        two = (segs[1].get("chart") or {}) if len(segs) > 1 else {}
        if two.get("type") == "list" and len(two.get("items") or []) > 1:
            out.append("card 2 is a multi-row list: soft preference for ONE finished-result picture (a single-row "
                       "result card, a diagram, or step 1) or the map steps when the stops are printed map labels")
        steps = kinds.count("countdown")
        if steps > RECIPES["step-tutorial"]["max_steps"]:
            out.append(f"{steps} countdown steps: English how-tos keep 3 at most; longer tasks become a connected set")
        est = _starts(segs)[-1] + _secs(segs[-1])
        if ep.get("recipe") == "step-tutorial" and est > RECIPES["step-tutorial"]["seconds"][1] + 1:
            out.append(f"~{est:.0f} s: the English step-tutorial aims at 15-20 s, at most 50 words")
    if ep.get("structure") == "multi-reveal" or ep.get("recipe") == "multi-reveal":
        starts = _starts(segs, lang)
        finds = [i for i, k in enumerate(kinds) if k == "map"]
        later = [starts[i] for i, x in enumerate(segs) if i >= 2 and (x.get("answer") or kinds[i] == "map")]
        hit = [t for t in later if 5 <= t <= 10]
        out.append(f"a new reveal card starts at ~{hit[0]:.1f} s (the 5-10 s window)" if hit else
                   "no new reveal card starts between 5 and 10 s (find #2 belongs there)")
        key = "text_es" if lang == "es" else "text"
        for i in finds:
            secs = _words(segs[i].get(key) or segs[i].get("text")) / WPS
            if secs < 2.5:
                out.append(f"card {i + 1}: pin line ~{secs:.1f} s (pin lines run at least 2.5 s)")
        if len(ep.get("claims") or []) < len(finds):
            out.append(f"{len(finds)} finds but {len(ep.get('claims') or [])} claims: every find comes from the claims "
                       f"ledger with 2+ sources (python -m studio.sources lookup first)")
        if not es_only and hold:
            out.append(f"English multi-reveal waits for the {' + '.join(hold)} readouts (docs/EXPERIMENT-BACKLOG.md); "
                       f"Spanish pilots follow their es-native-hook arm")
    last = segs[-1].get("text_es" if es_only else "text")
    kind = closer_kind(last)
    if kind:
        out.append({"plug": "the last line is a site plug: keep it in the description or pinned comment, close on "
                            "the final reveal + a one-tap prompt",
                    "opinion": "the last line is an open opinion question: close on the final reveal + a one-tap "
                               "prompt written from this Short's hook"}[kind])
    used = sorted({d for x in segs for d in DEVICES if x.get(d)}
                  | ({"versus"} if tutorial and "versus" in kinds[1:] else set()) | ({"meter"} if "meter" in kinds else set()))
    for i, x in enumerate(segs):
        if x.get("zoom") and kinds[i] == "map":
            out.append(f"card {i + 1} zooms a map card: the zoom crops the official-map credit and source line; never "
                       f"zoom map cards")
        c = x.get("callout")
        if c and isinstance(c, dict) and "pin" in c:
            k, ch = c["pin"], x.get("chart") or {}
            pins = len(ch.get("steps") or [{}]) if ch.get("style") == "steps" else 1
            number = not isinstance(k, bool) and str(k).strip().isdigit() and int(str(k).strip()) >= 1
            if kinds[i] != "map":  # on a map card the renderer places it on the pin (make_video.pin_callout): no note
                out.append(f'card {i + 1}: a "callout": {{"pin": ...}} works on map cards only; on this '
                           f'{kinds[i] or "footage"} card it draws no ring')
            elif not (k is True or number) or (number and int(str(k).strip()) > pins):
                out.append(f'card {i + 1}: callout "pin": {k!r} names no pin on this card (true = the last or only '
                           f'pin, or 1-{pins}): the render skips the ring')
        elif c and kinds[i] == "map":
            out.append(f'card {i + 1}: hand-typed callout x/y on a map card miss the pin (they are fractions of the '
                       f'screen after the camera move); use "callout": {{"pin": true, "at": s}} (true = the last or '
                       f'only pin, or the 1-based pin number) and the renderer puts the ring on the pin')
        elif c:
            out.append(f'card {i + 1}: hand-placed callout x/y (screen fractions): check the ring sits on its row in '
                       f'a frame grab; "callout": {{"pin": ...}} places it for you on map cards only')
    if used and english_map and hold:
        out.append(f"'show it' device ({', '.join(used)}) on an English map/location Short while {' + '.join(hold)} "
                   f"run: none until their readouts")
    if len(used) > 1:
        out.append(f"{len(used)} 'show it' devices ({', '.join(used)}): one per Short, opt-in")
    if used and not ep.get("device"):
        out.append(f'tag the device: "device": "{used[0]}" (readouts group by it)')
    return out


def closer_key(text, words=5):
    """The final clause of a closing line, normalised ('Seen one yet? Comment yes.' -> 'comment yes')."""
    t = re.sub(r"[^\w\s?!.]", " ", (text or "").lower())
    parts = [x.strip() for x in re.split(r"[?!.]", t) if x.strip()]
    return " ".join(parts[-1].split()[:words]) if parts else ""


def _first_template(ep, lang="en"):
    segs = ep.get("short") or []
    if not segs:
        return None
    pick = lambda x: x.get("chart_es" if lang == "es" else "chart") or x.get("chart") or {}
    first, nxt = pick(segs[0]), (pick(segs[1]) if len(segs) > 1 else {})
    from . import charts
    if first.get("type") == "kinetic" and nxt.get("type") in charts.PAYOFF_TYPES and segs[0].get("payoff") is not False:
        return f"kinetic hook on the finished {nxt.get('type')} card"
    return _signature(ep, lang)


def repeats(lang="en", n=12, items=None, load=None, minimum=3):
    """Repeated closers and first-card templates across the last n booked Shorts in one language. Report-only and
    separate from variety()'s template warnings. Returns {"n", "closers": [(phrase, count)], "first_cards": [...]}."""
    from collections import Counter
    load = load or _load_ep
    if items is None:
        items = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items") or []
    rows = []
    for it in items:
        when = it.get(lang)
        if not when or it.get("item", "short") != "short":
            continue
        ep = load(it["slug"])
        if ep and ep.get("short"):
            rows.append((_when(when[0], when[1]), ep))
    rows = [ep for _, ep in sorted(rows, key=lambda r: r[0])][-n:]
    key = "text_es" if lang == "es" else "text"
    closers = Counter(closer_key(ep["short"][-1].get(key) or ep["short"][-1].get("text")) for ep in rows)
    firsts = Counter(_first_template(ep, lang) for ep in rows)
    top = lambda c: [(k, v) for k, v in c.most_common() if k and v >= minimum]
    return {"n": len(rows), "closers": top(closers), "first_cards": top(firsts)}


def _signature(ep, lang="en"):
    segs = ep.get("short") or []
    if not segs:
        return None
    ch = segs[0].get("chart_es" if lang == "es" else "chart") or segs[0].get("chart") or {}
    return f"{ch.get('type') or 'footage'}/{_picture(dict(segs[0], chart=ch), _auto(ep)) or 'brand-bg'}"


def _when(day, clock):
    import datetime as dt
    try:
        return f"{day} {dt.datetime.strptime(clock.strip().upper(), '%I:%M %p').strftime('%H:%M')}"
    except ValueError:
        return f"{day} {clock}"


def _load_ep(slug):
    try:
        return json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    except (OSError, ValueError):
        return None


def variety(lang="en", n=8, today=None, items=None, load=_load_ep):
    """The next n booked Shorts in one language and their visual template; warns on 3+ in a row."""
    import datetime as dt
    today = today or dt.date.today().isoformat()
    if items is None:
        items = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items") or []
    rows = []
    for it in items:
        when = it.get(lang)
        if not when or str(when[0]) < today or it.get("item", "short") != "short":
            continue
        ep = load(it["slug"])
        if not ep:
            continue
        rows.append((_when(when[0], when[1]), it["slug"], ep.get("recipe") or ep.get("format") or "-",
                     _signature(ep, lang)))
    rows = sorted(rows)[:n]
    warn, run = [], 1
    for i in range(1, len(rows)):
        run = run + 1 if rows[i][3] == rows[i - 1][3] else 1
        if run == 3:
            warn.append(f"3+ in a row share '{rows[i][3]}' from {rows[i - 2][0]}")
    return rows, warn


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
    n.add_argument("--question")
    n.add_argument("--wrong")
    n.add_argument("--right")
    n.add_argument("--result")
    n.add_argument("--finds", help="multi-reveal: 'Place|label;Place|label[;Place|label]' (printed map labels)")
    n.add_argument("--catch", help="step-tutorial: optional catch/bonus card text (claims ledger)")
    n.add_argument("--payoff", help="multi-reveal: the last payoff's lettering (code, reward or catch)")
    n.add_argument("--es-only", action="store_true", help="a Spanish-only episode (\"es_only\": true)")
    n.add_argument("--force", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("episode")
    r = sub.add_parser("review")
    r.add_argument("episode")
    v = sub.add_parser("variety")
    v.add_argument("--lang", choices=("en", "es"), default="en")
    v.add_argument("--n", type=int, default=8)
    v.add_argument("--last", type=int, default=12, help="repeats: how many of the newest booked Shorts to read")
    a = ap.parse_args(argv)
    if a.cmd == "review":
        res = review(json.loads(Path(a.episode).read_text()))
        for name, ok, note in res:
            print(f"{'✓' if ok else '!'} {name:13} {note}")
        print(f"{sum(ok for _, ok, _ in res)}/{len(res)} of the creative standard (report-only; the gate decides)")
        ep = json.loads(Path(a.episode).read_text())
        notes = review_notes(ep)
        if notes and not new_style(ep):
            print("  (written before the Dec 23 rules: these notes are for new Shorts; never edit a booked or reserve "
                  "file to satisfy them)")
        for note in notes:
            print(f"  note: {note}")
        return 0
    if a.cmd == "variety":
        rows, warn = variety(a.lang, a.n)
        for when, slug, recipe, sig in rows:
            print(f"{when:20} {sig:22} {recipe:14} {slug}")
        for w in warn:
            print(f"! {w}")
        print("OK: no long run of one template" if not warn else "report-only: vary the next free slot's format")
        rep = repeats(a.lang, a.last)
        print(f"repeats in the newest {rep['n']} booked {'Spanish' if a.lang == 'es' else 'English'} Shorts "
              f"(report-only; write each closer from its own hook):")
        for k, c in rep["closers"]:
            print(f"  closer '{k}' x{c}")
        for k, c in rep["first_cards"]:
            print(f"  first card '{k}' x{c}")
        if not rep["closers"] and not rep["first_cards"]:
            print("  none used 3+ times")
        return 0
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
        try:
            ep = new(a.recipe, a.slug, a.title, a.steps, a.place, a.frm, a.photo, a.options,
                     a.question, a.wrong, a.right, a.result, a.finds, a.catch, a.payoff, a.es_only)
        except ValueError as e:
            print(e, file=sys.stderr)
            return 2
        path.write_text(json.dumps(ep, ensure_ascii=False, indent=2) + "\n")
        print(f"wrote {path.relative_to(ROOT)}; fill every TODO, the claims ledger and sources, then "
              f"python -m studio.formats check {path.relative_to(ROOT)}")
        if ep.get("music_reason"):
            print(f"note: {ep['music_reason']} (a Spanish-only episode: --es-only)")
        elif a.es_only:
            print("note: Spanish render change recorded as a straddle on es-native-hook / es-guia-numerada-2026-12 "
                  "(content/learn/experiments.json)")
        return 0
    ep = json.loads(Path(a.episode).read_text())
    issues = check(ep)
    for line in issues:
        print(f"- {line}")
    print("OK" if not issues else f"{len(issues)} recipe warning(s)")
    return 0 if not issues else 1


if __name__ == "__main__":
    sys.exit(main())
