# After each "One Night in Leonida" goes public (7:00 AM ET)

Decision: night-pilots-dec24 (three test videos, each only through the long-form gate).

| Night | Slot | Episode | Page | Short that leads to it (English) |
|---|---|---|---|---|
| 1 | Sun Dec 27 | gta6-ghost-ship-night | /guides/gta-6-ghost-ship/ | AkMYmj5c4oo (ghost ship location) |
| 2 | Tue Dec 29 | gta6-ufo-elevator-night | /guides/gta-6-ufo-vice-beach/ | 0Dh7v9U0heo (the other UFO, in Kelly County) |
| 3 | Thu Dec 31 | gta6-ghost-lady-night | /guides/gta-6-ghost-lady/ | none public yet |

Steps, same morning, only after YouTube reports the video public:

1. `python -m studio.approvals verify`, then our first comment on the long video (`studio.comments post`).
2. One comment on the Short that leads to it, through `studio.comments post` (it checks public state and duplicates):
   - Night 1, on AkMYmj5c4oo: "We made the whole night into one video that runs on your game's clock: the two ghosts, the book, the fog, the knife, then the ship. Press play at 12:30 AM in the game: <link>"
   - Night 2, on 0Dh7v9U0heo: "This one is out in Kelly County. Guides describe a second UFO over Vice Beach, around midnight. The whole night, on your game's clock: <link>"
   Dec 27: the Night 1 comment was refused as a duplicate (we already have one there). That is final: one comment of ours
   per video, never a second one. If the Night 2 Short has our comment too, skip this step.
3. Put the video on its page (`video` in site/guides/<page>.json, English page only), rebuild, `studio.release site`.
4. Readouts at 24 h, 72 h and 7 days: views, average watch time, where people leave (matched ages only).

### Readouts (views; YouTube's public counter)

| Night | 24-25 h | 49 h | 72 h | 7 days | Notes |
|---|---|---|---|---|---|
| 1 (550vibFpKbA) | 45 | 47 | 49 | Jan 3 | Title swapped automatically at 45 h (lesson L-title-swap-kind): later numbers carry that change. |
| 2 (XPy2A-3mPZg) | 20 | 49 | Jan 1 | Jan 5 | |
| 3 (qzYsgCJiZbw) | Jan 1, 7 AM | Jan 2 | Jan 3 | Jan 7 | Public 7:00 AM Dec 31; our comment is up, the video is on its page. No Short that leads to it yet. |

For comparison, the other long video of that week (xHZ5LRaZkkw, rare cars, Dec 26): 12 at 25 h, 12 at 73 h (title swapped
at the same run on Dec 28). Two videos: preliminary, no conclusion about the format.

## Before a night is rendered: the count audit (since Dec 24)

Three nights had 11 wrong counts of guides before this check existed (lesson L-absence-claims). For every line, small
on-screen text and page sentence that counts or attributes ("one guide", "two guides", "another says", "the guides
disagree", "none of the guides we read"):

1. Search all saved pages of all the video's source sites (`output/source-cache/*.txt`, the address is in the `.json`
   beside it), not only the page the ledger cites: each item's own page, the map pages, the list pages.
2. Count sites, not pages. "One guide says" is wrong when a second source site says it too.
3. For a disagreement, count both sides ("two guides call it optional, two others just say pay").
4. When two or more sites agree and nobody disagrees, drop the attribution.
5. Fix the English and Spanish page with the same count, and add the extra pages to the ledger and the sources.
6. Read the words right after every saved quote on its page (lesson L-quote-cut-before-limit): "optional the first time
   around" went on with "And the very last." Never add "only", "always" or "never" that the page doesn't say.
