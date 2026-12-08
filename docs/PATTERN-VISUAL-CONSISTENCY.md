# Pattern: named-subject ↔ visual consistency gate

A reusable design for one recurring creative defect: **the words name one thing while the picture shows a different
specific thing**. Vice Replay's implementation is `studio/vehicle_photos.py` (Dec 8, 2026). This page describes the
pattern so other channels (What If Arena, Elite Vibes) can build their own version **in their own repositories and
environments**. Nothing here asks them to import Vice Replay code, and Vice Replay's gates do not depend on theirs.

## Why a gate and not more reviewing

The vehicles long guide failed two independent reviews for the same defect:
- **Review 2:** a card saying "'64 MAMBA GT FOR RANDY" sat on a photo of an off-road truck.
- **Review 4:** the opening card and the narration named the Mamba GT for 14 seconds over a close-up of a different
  car.

A third review passed a render that had the same opening. Each fix was local (the card the reviewer named), so the
same mistake came back somewhere else. Reviews find instances; only a rule run on every render prevents the class.
Record: lesson `L-named-vehicle-wrong-photo` in `content/learn/lessons.json`, history in
`docs/LONGFORM-GUIDE-VEHICLES.md`.

## The five parts

1. **Subject registry: what can be named.** Built from the project's own verified data, not hand-typed lists. Each
   subject has a key and the names and aliases a script uses, per language. In Vice Replay the source is
   `site/vehicles.json`: "'64 Declasse Mamba GT" becomes key `mamba`.
2. **Asset labels: what each visual shows.** Every picture or clip is in one of three classes:
   - **exact**: it shows subject key(s) X;
   - **specific, unlabeled**: it shows a specific subject, but which one isn't recorded;
   - **nothing specific**: skylines, places, textures, maps.

   Labels are data. They are assigned once by a person, or by a model and then verified. An unlabeled specific
   visual is never allowed behind a named subject (default deny). Vice Replay: file-name prefixes of official
   screenshots (`car-grotti-cheetah-*` shows `cheetah`; `wyman-car-collection-*` is specific but unlabeled; `vice-city-*`
   shows nothing specific).
3. **What the viewer reads or hears at the same time.** Narration line, on-screen lettering, headline, list items and
   captions are gathered per segment, or per time window when word timestamps exist (see adaptation C).
4. **The visuals actually used.** Check the explicit ones, the configured ones, and the ones the renderer picked by
   itself. The renderer records its own picks, so the check sees the real artifact, not just the script. Vice Replay
   reads `output/<slug>/work/seg_NN.resume.json` `photos`; review 2's defect was an auto-picked photo.
5. **Rule, placement, regression proof.**

   | the words name | the visual shows | result |
   |---|---|---|
   | nothing from the registry | anything | OK |
   | X | X (exact) | OK |
   | X | nothing specific | OK |
   | X | Y, a different known subject | **BLOCK** |
   | X | a specific but unlabeled subject | **BLOCK** |

   The check is a **blocker in the publish gate** (`studio/longform.py` "card photo:"). Each message names the segment,
   the subject, the file and the fix. Tests are built from the real failures (`tests/test_vehicle_photos.py` holds the
   review-2 and review-4 cases). The lesson record points at the code (`studio/vehicle_photos.py::def problems`), and
   `tests/test_lessons.py` fails if that check disappears.

## Properties
- Deterministic, $0, no model calls, under a second per video. It runs on every render, not on a sample.
- Measured before switching it on: 0 problems in 179 existing Vice Replay episodes; both failed versions of the guide
  are flagged.
- It fails closed only where the labels say the visual shows something different. Unknown visuals that aren't
  recorded yet (not rendered) are skipped, and the gate separately requires a current render.

## Limits (state them, don't hide them)
- It is only as good as the labels. A wrong label passes a wrong picture.
- Names missing from the registry are not checked. Keep the registry fed from the source of truth.
- Segment granularity: a name anywhere in a 14 s segment applies to every visual in it. Use word timestamps when
  visuals change inside a segment (adaptation C).
- Thumbnails, titles and descriptions need the same rule applied separately.
- A local vision model (for example CLIP zero-shot) can **propose** labels or flag disagreements for a person to
  confirm. It is an assist, never the authority for accuracy: Vice Replay's owner rule `master-autonomy-efficiency`
  says local models are never the sole authority for accuracy or final perceptual quality.

## Adaptations for the other channels (Maintenance and Pedro; build them outside Vice Replay)

**A. What If Arena: animal and species accuracy**
- **Registry:** the species the channel covers, with common and scientific names and a **confusable-pairs** list
  (leopard/jaguar/cheetah, alligator/crocodile, wolf/coyote, hippo/rhino, orca/dolphin and so on).
- **Labels:** licensed stock clips arrive with provider tags. Tags are **unverified** (class "specific, unlabeled")
  until someone confirms the species. Store the confirmed species per clip with the clip's ID and source.
- **Rule:** narration naming species S over a clip confirmed as T≠S blocks, and so does a clip not yet confirmed.
  In versus videos, check each side's segments against that side's species.
- Confusable pairs also tell reviewers where to look first.

**B. Scientific visual accuracy**
- **Registry:** entities and concepts (planets, organisms, cells, molecules, landmarks).
- **Labels:** add *depicts*, *to scale: yes/no* and *artist's impression: yes/no*.
- **Rules:**
  - a named entity over a visual of a different one blocks;
  - a size or distance comparison over a visual not marked to scale needs an on-screen "not to scale";
  - an artist's impression shown as a photograph needs a disclosure.

**C. Narration-to-image consistency (general)**
- Use word-level timestamps (TTS alignment or a local ASR pass on the final audio) to check the visual **on screen
  when the name is spoken**, within a small window, instead of the whole segment.
- Also check **order**: when a card reveals lines in sequence, they follow the narration's order. Review 4 found
  "NO HOUSES." shown before the voice said "Buy a garage".

**D. Elite Vibes: product and lifestyle visual accuracy**
- **Registry:** the product catalog (brand, model, variant/colour, SKU).
- **Labels:** each product image maps to a SKU; lifestyle shots are "no specific product" or the SKU they feature.
- **Rules:**
  - a caption or voice naming product P over an image of product Q blocks;
  - claims (material, size, price wording) tie to the catalog record and are checked the same way;
  - affiliate disclosure and that channel's own commercial rules stay with that channel.

**E. Automatic prevention of previously identified creative defects**
- Keep a **defects registry**. Every defect a review confirms gets: an id, a detector (code that finds it on a
  render), a fixture from the real case, a severity, and a lesson link.
- The gate runs every detector. A test asserts every registered defect has a live detector, the way
  `tests/test_lessons.py` checks that each lesson's prevention still exists.
- Reviewer briefs list the past defects so reviewers check them explicitly. Vice Replay's review-5 brief names
  failures 1, 2 and 4.
- A recurrence reopens the record (`studio.lessons repeat`) until the detector is strengthened. Don't just patch the
  instance.

## Minimal interface (any language)
```
registry   = load_subjects()                  # key -> names/aliases per language
label(a)   -> {"shows": [keys]} | "specific-unlabeled" | "none"
words(seg) -> text the viewer reads/hears (optionally with time windows)
visuals(seg, render_record) -> assets actually on screen (explicit + configured + auto-picked)
problems   = [(seg, key, asset) for violations of the table above]   # gate blocker + message with the fix
```

## Boundaries
- Each channel builds and runs its adaptation in its own repository and environment. Vice Replay's production
  (renderer, gates, Cloudflare, scheduled jobs) is not changed for them, and Vice Replay sessions never modify What
  If Arena (owner rule `what-if-arena-separate`).
- $0: deterministic code first. Local models are assists only. No paid API is needed for any part of this.
