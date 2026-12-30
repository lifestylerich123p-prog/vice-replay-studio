# Experiment backlog (planned, not running)

Experiments planned on Dec 23 (fun-to-watch review) that wait for the running ones to close (owner Dec 7,
pedro-handoff-dec7: close running experiments first). Nothing here goes into `content/learn/experiments.json` until
then. Readouts follow decision readouts-matched-ages: 24 h / 72 h / 7 d, fair pairs, each language on its own, no
causal claims, n stated.

## Straddle rule (every readout from Dec 23)
Renders since Dec 23 may carry `"sound": 2` / `"look": 2` (content/episode-format.md "Fun to watch"). A readout drops or
flags a pair whose two renders straddle the change: compare the renderer code hash in `<video>.watch.json`
(`python -m studio.rendercheck`) or the render's `.inputs.json` "engine" record, plus the episode's sound/look keys.
Pre-change renderer hash: `bb68a7269dbc`. The dated notes sit on es-native-hook, es-guia-numerada-2026-12,
en-route-card-2026-12 and en-named-next (`straddle_notes` in experiments.json).

## B1. Multi-reveal (pre-registered Dec 23; hypothesis)
- **Hypothesis**: a Short with 2+ separate verified payoffs, the second revealed between 5 and 10 s, keeps viewers
  longer than a single-payoff Short of the same language, category and length.
- **Why only a hypothesis**: in the Dec 23 review, hand-labelled multi-reveal Shorts showed +29.5 vs +0.9 residual
  points, which became +8 after the sensitivity checks. The labels were made with the outcomes visible, an
  outcome-blind proxy shows no difference, and 4 Shorts carry the effect.
- **Operational definition**: 2+ separate verified payoffs (map pin, code, reward, catch), each on its own card. The
  second payoff's card starts between 5 and 10 s: `python -m studio.formats review` estimates it and the render's
  `.timings.json` confirms it. Episodes are tagged `"structure": "multi-reveal"`; the recipe is
  `python -m studio.formats new multi-reveal ...`.
- **Blind coding before any claim**: code past Shorts against the definition from their episode files and timings
  only (no views, retention or likes in view). Save the coding file with the readout.
- **Design**: fair pairs. Each multi-reveal Short is paired with a single-payoff Short of the same language, category,
  length band (±3 s), slot time and week. A statement needs n ≥ 5 pairs per language.
- **Metrics**: residual of average % viewed against the per-language length fit, end_kept, cumulative audience at
  7 s (the 0-7 s loss) and likes per 100 views. All come from retention.json at matched ages; studio.growth and
  studio.howto learn don't group by structure yet, so build the readout from the tag.
- **Cap**: at most 3 Shorts per language before the readout. Each needs 2-3 verified finds, which limits both the
  find inventory and the duplicate risk.
- **Guardrails**: every find comes from the claims ledger with 2+ sources (`python -m studio.sources lookup` first)
  in a fresh grouping that passes the duplicate check. The gate is unchanged.
  - **English** waits for the en-route-card-2026-12 and en-named-next readouts: no new English map/location
    structure while they run, and never on English vehicle-location Shorts while en-route-card runs. Multi-reveal
    Shorts are excluded from en-named-next pairs, or paired like with like.
  - **Spanish** pilots (`--es-only`) may start within the cap. They follow their es-native-hook arm's first-line rule
    and count as straddles.

## B2. Seamless loop frame (P12; planned only)
- `loop_frame`: the last frame hands back into the first. hook_motion is dropped. No engine work before the running
  experiments close.
- Then: the key goes in renderdeps.SHARED_KEYS (or a segment key), with a pilot only on unbooked, non-map-series Shorts
  in a scratch slug and an audiodirector review (abrupt_cut, truncated_ending). Fair pairs, measured on end_kept and
  likes per 100.

## B3. Music bed on vs off (P1/P2; a readout, not an experiment)
- Turning the bed back on restores the written audio standard (content/learn/audio-requirements.json, measured dead
  air). It was not justified by retention: topic- and length-matched data shows no difference so far.
- The readout needs a real tool: an on/off split from retention.json (residual against the length fit, end_kept,
  audience at 7 s), matched on topic and length.
- Confound: the silent How-Tos booked Dec 23-31 (Christmas week) against the later How-Tos with the bed. Date and
  topic move together, so there is no claim without matched pairs.
- **Tool (Dec 24)**: `python -m studio.watchreadout [--lang en|es] [--save]` (offline, report-only): published Shorts
  by the sound plan of the published render (silent / bed-on / sound-2; keys from the episode as committed before
  publishing), views at 24 h / 72 h / 7 d, % viewed residual against each language's length fit, audience at 7 s,
  the 4-7 s drop and end kept (English; Spanish has averages only), and fair pairs (same category + length band,
  <= 14 days apart) with STRADDLE flags. Daily in the 1:05 PM report (content/learn/watch-readout.json + .md).

## B4. English how-to structure (P3)
- Compare English how-tos with the new structure (15-20 s, result first, at most 3 steps) against pre-change how-tos
  and routine Shorts at matched ages, n ≥ 5 per side.
- Metrics: residual against the length fit, the 4-7 s drop, audience at 7 s and end_kept, from retention.json
  (`studio.howto learn` doesn't produce these yet). The en-howto-connected-set readout (due Dec 25) comes first.
- The multi-row-list-as-card-2 preference is soft: confounded, n=7, 6 of them how-tos.
- **Tool (Dec 24)**: the same `python -m studio.watchreadout` groups How-Tos by length band (<15 / 15-20 / 21-29 /
  30 s+) and by sound plan, with look-1 vs look-2, same metrics and rules. It doesn't tag "new structure" yet: read the
  15-20 s band with `"recipe_version": 2` / `"look": 2` episodes, and wait for n >= 5 per side.

## B5. Closer constructions (P5)
- An open vs closed closer split, from an ad hoc grouping over retention.json. No retention claim before it:
  matched-length data shows no difference and reverses within how-tos.

## B6. Picture change on a list card 2 (P6 engine part; unproven)
- Compare a new picture on a list card 2 against E4's alternative: the list already filled, with a highlight that
  follows the narration.
- Opt-in, piloted first and gated on a new episode key in renderdeps.SHARED_KEYS. The picture changes only when
  neither card 2 nor the hook has an exact-name match. Spanish location Shorts keep their opener until es-native-hook
  is read.

## B5. Answer drawing in the first frame (registered Dec 30, English how-to Shorts; runs Jan 12 - Jan 30)
- 11 matched pairs in experiments.json `en-answer-drawing-2026-12`: our own drawing that shows the answer
  (`media/art/how-*.jpg`, `tools/art/room5.js`) against today's dimmed photo. Read with `python -m studio.openread` on Feb 5.
- Don't move a paired Short (its pair is dropped). Nothing changes in Spanish.
- Label a first frame with `studio.openread.first_frame`, never by the first card's own type: lettering over the next
  card's map is a map (lesson L-first-frame-mislabelled).
