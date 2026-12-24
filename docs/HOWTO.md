# Daily How-To Shorts (owner Dec 23, decision howto-daily-dec23, permanent)

Owner directive "VICE REPLAY - DAILY HOW-TO CONTENT EXPANSION": How-To videos are a permanent content category. Each
channel (English Vice Replay, Spanish Vice Replay en Español) publishes **at least one dedicated How-To Short a day** at
its own How-To slot, **on top of** its 2 routine slots, fully automated, with $0 spending and no routine human approval.
No gate is weakened for it.

## What a How-To is
- An episode whose `"category"` is `"how-to"` (the configured `howto.category`; `studio.howto.is_howto`). Set it when
  you write the episode (content/episode-format.md); nothing infers it.
- Practical and searchable: step-by-step tutorials, hidden features, useful tips, troubleshooting ("why can't I ..."),
  "how to get / unlock / remove / open ...". Title STARTS with the search phrase ("GTA 6 how to swap plates (first one
  free)", "Cómo ... en GTA 6"); answer in the first frame; steps on screen; no spoilers, no leaks, no exploits/glitches,
  no piracy or "sin consola" intents (CLAUDE.md, docs/OPS-JOBS.md PC topics).
- Every normal rule applies: claims ledger with explicit quotes (content/learn/source-policy.json, `studio.sources`),
  `claim_status`, Kokoro / Piper voice (free), our lettering cards on official pictures or the owner's gameplay,
  `studio.vice publish` QA, Spanish pronunciation check. A Spanish How-To is written for Spanish speakers (natural Latin
  American search phrase, "(Guía #n)" at the end per experiment es-guia-numerada-2026-12), not a re-voiced English one.
- Not a How-To: map/location Shorts (their own numbered series), news, rankings, quizzes.

## Fun to watch (Dec 23; content/episode-format.md "Fun to watch")
- New How-Tos start from `python -m studio.formats new step-tutorial ...`: `"sound": 2` + `"look": 2` + the `bright`
  bed + SFX (no `"music": "none"` without a `music_reason`). Never add the keys to a booked or reserve How-To.
- English: 15-20 s, at most 50 words, at most 3 countdown steps (longer tasks = a connected set); card 1 states the
  RESULT on card 2's finished picture (the map steps only for printed map labels, otherwise ONE result picture);
  optional catch card after ~5 s (`--catch`); a text-only one-tap closer written from this Short's hook. Spanish keeps
  22-29 s / 55-75 words until `es-guia-numerada-2026-12` is read (the Spanish render change is recorded there as a
  straddle note).
- Optional ONE 'show it' device (a WRONG/RIGHT `versus` step, a `callout` ring on a map card's pin with
  `"callout": {"pin": true, "at": s, "label": "..."}` (`true` = the last or only pin, a number = that pin, 1-based; map
  cards only, an unknown pin draws no ring, never hand-typed x/y on a map), a `meter`), tagged `"device": "<name>"`.
- The English targets apply to How-Tos written since Dec 23 (`"recipe_version": 2`); a booked or reserve How-To,
  also one upgraded to `"sound": 2` / `"look": 2` on Dec 23, keeps the targets it was approved against (`formats check` doesn't ask to cut it).
- `studio.ship` runs `python -m studio.rendercheck` on every render (EN + ES): read its warnings (still opening, weak
  cuts, dead air, quiet bed) with check.jpg / check-es.jpg. `python -m studio.formats review <ep>` prints the notes.
  Report-only: the gate rule below is unchanged.

## Slots
- The times live ONLY in config/channel.json: `auto_publish.howto_slots` (English) and `auto_publish_es.howto_slots`
  (Spanish); the `howto` block holds `on`, `category`, `per_day` (1) and `reserve_minimum` ({en: 7, es: 7}). Code reads
  them (`studio.howto.howto_slots`, `studio.approvals.auto_cfg`, `studio.quota`, `studio.fallback`); never type a time in
  code or docs as the rule. At the time of writing (Dec 23, provisional) they are EN 12:00 PM ET and ES 4:00 PM ET;
  `python -m studio.howto status` prints the current ones.
- Routine slots are unchanged (EN 8:00 AM + 6:00 PM, ES 12:30 PM + 7:00 PM ET; `max_per_day` stays the ROUTINE cap).
  The How-To slot is counted apart (`howto_per_day`), so it never displaces a routine Short.
- Uploads go up early and scheduled, like every Short (3:45 AM run).

## Gate rule
- Only a How-To may take a How-To slot, through every one of the gate's checks (studio/approvals.py) on its platform
  (`youtube-en` / `youtube-es`): facts re-checked within 2 days, QA, 1080x1920 + audio, final metadata, no duplicate,
  tests passed, switch on, slot in the future. The approval is bound to the exact file and slot.
- A How-To that fails stays held and **the slot stays empty**: never a non-How-To, never weaker content to make the
  quota. A How-To may still run at a routine slot (then it counts as routine).
- Long videos never take a How-To slot (studio/longform.py).
- `studio.reserve place` refuses a non-How-To at a How-To slot; the backup publisher (`studio.fallback`) fills a free
  How-To slot only with an eligible How-To reserve, else reports a gap.

## Reserves
- Keep **>= 7 eligible, unbooked How-To reserves per language** (`howto.reserve_minimum`). They are ordinary durable
  reserves (`python -m studio.reserve register <slug> --lang en|es`, content/learn/reserves.json) whose episode is a
  How-To (category `how-to` or `tutorial`, config `howto.categories`), and they count toward the general reserve minimum too.
- Counted by `studio.reserve.howto_counts()` (the same eligibility as `python -m studio.reserve list`);
  `python -m studio.howto status` shows them per language. Unknown is "n/a", never 0.

## Commands (`python -m studio.howto ...`)
| Command | What it does | Writes |
|---|---|---|
| `status [--days 7] [--check]` | per language: the How-To slot time(s); each of the next N days' How-To slot with the booked slug, whether it is a How-To and its gate state (approved_queue.json + approvals.json); gaps; How-To reserves vs the minimum. `--check` exits 1 on an empty How-To slot within 3 days, a non-How-To or a double booking on a How-To slot, or reserves below the minimum / not countable | nothing |
| `plan [--lang en\|es] [--n 7] [--leads 5]` | How-To topics to produce next: unproduced How-To-type candidates (category/family/key/title) from `studio.oppscore` (offline: freshness n/a), READY first, then RESEARCH_REQUIRED; COVERED / POSSIBLE DUPLICATE / PRODUCED / WAITS_FOR_CAPTURE never. Then up to `--leads` (default 5) recurring How-To questions from `studio.topicscan` that no episode or candidate covers (unscored leads: research them into map-candidates.json first) | nothing |
| `fill [--days 3] [--lang en\|es] [--dry-run]` | every FREE How-To slot from TOMORROW through N days after today (today's is held: the day's only upload run, 3:45 AM, is over) gets the best eligible How-To reserve (oppscore prediction recorded before production, moved by a sustained learning reading; ties: longest-waiting reserve) via `studio.reserve.place(slug, lang, slot=...)`, which re-checks quotes, evaluates the exact file at the exact slot and books it. Never displaces a booking (never `--replace`); avoids the neighbouring days' topic family when another reserve is available; up to 3 reserves tried per slot (a refusal about the slot itself, e.g. booked meanwhile or the How-To cap, stops trying that slot and keeps the reserve); each slot reported booked / held with the reason | the queue, only through `studio.reserve place` (not with `--dry-run`) |
| `learn [--save] [--offline]` | every published How-To Short at matched ages 24 h / 72 h / 7 d (each language alone; `studio.expreadout.measure`: views from our snapshots or Analytics daily totals, average % viewed, YT_SEARCH share, likes + comments per 1,000 views from the same Analytics row), by topic family, next to up to 20 non-How-To Shorts of the same weeks at the same ages; plus the routine (non-How-To) Shorts published since `howto.since` vs the 14 days before, same ages (does the extra daily Short hurt the routine ones? the Dec 8 frequency question). How-To-named Shorts without a How-To category are left out of both groups | `--save`: content/learn/howto-learning.json (a run without Analytics keeps a stored readout that had it); without `--offline` the Analytics key check logs 1 channels unit per language in content/learn/quota.json |

### Learning rules
- n < 5 = preliminary; 5-7 = early reading, topic selection unchanged. `plan` and `fill` move a family's rank (+-10%)
  only with **n >= 8 matched How-Tos** in that family (views at both 72 h and 7 d) AND the view ratio vs non-How-To on
  the same side at 72 h and 7 d (>= 1.1x up, <= 0.9x down). Below that they say "preliminary" and change nothing.
- A comparison is a reading, never a cause: topic, slot, length and publish date all differ. Missing data is n/a.
- Families: the episode's own `family`, else the map-candidates topic it was made from (covered_by / produced_en /
  slug / its `studio.oppscore record` key), else the map-candidates family keywords, else "unassigned".
- Not available through the API: viewed vs swiped away (Studio only, `/stats` screenshots).
- Record each new How-To's predicted score BEFORE production (`python -m studio.oppscore record <key> <slug> --lang
  en|es`), so `studio.oppscore evaluate` and `fill` can use it.

## The daily loop (research -> score -> verify -> produce -> fill -> publish -> learn)
| Step | What | Run (ET) |
|---|---|---|
| Research | `python -m studio.topicscan` (YouTube suggestions EN/ES + comments; How-To questions recurring 2+ days); Sunday `studio.search_demand`; `python -m studio.howto plan` leads | 5:13 AM helper + 10:23 AM Spanish director; Sunday scout |
| Score | `python -m studio.oppscore` (how-to candidates; weights in config `opportunity_weights`); `python -m studio.howto plan --lang en\|es` picks the How-To to produce | 2:37 PM inventory (EN), 10:23 AM Spanish director (ES) |
| Verify | 2+ sources / official page with explicit quotes (`studio.sources`, `studio.sourcecheck`); `claim_status`; facts re-checked within 2 days of the slot | inventory + director (new topics); 2:04 AM nightly prep (booked slots, routine + How-To) |
| Produce | episode with `"category": "how-to"`, `studio.ship` (render + checks), frames read, `studio.oppscore record`, `studio.reserve register` | 2:37 PM inventory (a How-To first when a language is below 7), 10:23 AM Spanish director (Spanish How-Tos) |
| Fill | `python -m studio.howto fill --days 3` (`--lang es` in the director run) | 2:37 PM inventory; 10:23 AM Spanish director |
| Publish | gate evaluation at the slot + early scheduled upload (`python -m studio.spend upload`); YouTube read-back | 3:45 AM publish run; GitHub Actions publish-fallback 5:50 AM EST when Claude's run left no line; 1:05 PM report verifies on YouTube |
| Learn | `python -m studio.howto status` + `python -m studio.howto learn --save` (report-only); `studio.oppscore evaluate` | 1:05 PM report |

Alerts: the inventory run writes one ops-alerts line when `python -m studio.howto status --check` fails ("HOWTO: EN
n/7 reserves, ES n/7; gaps <dates>"). Owner involvement: none for routine work; repeated failures, conflicting sources,
spending or strategy changes go to the owner as everywhere else (CLAUDE.md).

## Where it is wired
- Config: config/channel.json `howto`, `auto_publish.howto_slots`, `auto_publish_es.howto_slots`.
- Code: studio/howto.py (definitions + commands), studio/approvals.py (gate), studio/reserve.py (How-To reserves,
  `place`), studio/quota.py, studio/fallback.py (backup publisher), tests/test_howto.py.
- Runs: docs/OPS-JOBS.md (inventory 2b, es-director), docs/PUBLISH-RUN.md, docs/NIGHTLY-PREP.md, docs/AUTOMATION.md
  (1:05 PM report row), .claude/agents/vice-replay-es-director.md.
