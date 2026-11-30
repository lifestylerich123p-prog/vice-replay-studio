# Continuity record: Vice Replay English + Spanish (read after content/INDEX.md)

Owner Nov 30: "Record established decisions, publishing permissions, pronunciation lessons, financial restrictions,
pending owner tasks and production checkpoints. Do not repeatedly ask questions that have already been answered. If
historical research or an owner decision is pending, continue independent work."

This page is the short, dated summary a new chat or a resumed session reads before acting. Each line names its
source of truth; when the two disagree, the source wins and this page gets fixed. Last full review: **2026-11-30**.
(The owner's "Claude Continuity Starter" file wasn't found in this chat, the repos or Drive; the owner was asked once
on Nov 30. Until they share it, this record is built from the established records below. Don't ask again.)

## 1. Answered: don't ask these again

| Question | Answer (date, source) |
|---|---|
| Do videos need the owner's approval before publishing? | No. A Short that passes every gate check publishes automatically, on both channels (Nov 26 authorization; restated Nov 30). `studio/approvals.py` |
| Is "scheduled" enough to report a video as published? | No. Only YouTube reporting it public counts (Nov 30). `python -m studio.approvals verify` |
| A video didn't publish: re-upload it? | Never automatically. Diagnose from YouTube's fields; a processed, gate-approved video still private 10+ min after its slot is made public (`verify --fix`, with `recovery_hold`); anything else goes to the owner with the cause (Nov 30) |
| Mistake in a public video? | Correction first in our comment + a dated line at the top of the description; never delete or re-upload (Nov 30). `python -m studio.comments correct` |
| Re-upload today's Spanish Shorts because of the "guías" pronunciation? | No (Nov 30). Assessment in `content/learn/pronunciation-es.json` "assessments" |
| Spanish voice? | Free local Piper `es_MX-claude-high`; improve it, don't replace it; no new paid voice (Nov 26, Nov 30). `config/channel.json` `voice_es` |
| TikTok? | The owner posts by hand; we prepare files on the `tiktok-files` branch |
| Instagram limit? | Max 4 posts a day (owner Nov 19/Phase 10). `content/learn/reels_queue.json` |
| More spending (Everygen, ads, SEO, tools, subscriptions)? | $0 additional authorized; no Everygen credits; no paid generation (Nov 29-30) |
| Long videos? | Hold on NEW long videos until the Dec 4 review; the two progress tutorials were the owner's own request (uploaded, public Nov 30 7 AM) |
| Who posts? | Only the main control chat; helper chats work on their own `claude/...` branch |
| What If Arena? | Separate project: never modify it from here |

## 2. Publishing permissions (both channels, independent)

| | English (Vice Replay) | Spanish (Vice Replay en Español) |
|---|---|---|
| Slots (ET) | 8:00 AM, 6:00 PM | 12:30 PM, 7:00 PM |
| Daily max | 2 routine Shorts | 2 routine Shorts |
| Gate | `youtube-en` in `studio/approvals.py` | `youtube-es` (Spanish render + title, Piper word check, English-on-screen check) |
| Config | `config/channel.json` `auto_publish` | `config/channel.json` `auto_publish_es` |
| Upload run | 3:45 AM `python -m studio.spend upload` (slots within 48 h only) | same run |
| Verification | slot + 10 min wake-ups: `verify --fix`, then our comment | same |
| Registry | `content/learn/uploads.json` | `content/learn/uploads-es.json` |

Comments only through `python -m studio.comments` (never say "pinned": pinning is manual). Instagram through
`.claude/commands/instagram.md`. Website through `/publish-site` and `python -m studio.release site`. Pushes only
through `python -m studio.release studio|site`.

## 3. Spanish pronunciation lessons (free Piper voice)

Source: `content/learn/pronunciation-es.json` (evidence per word) + `config/pronounce-es.json` (what the renderer
applies). Check before every Spanish render: `python -m studio.pronounce_check episodes/<slug>.json --whisper`.

* "guías" is heard as "vidas": say "según las fuentes" / "las fuentes dicen" (the gate blocks "guías").
* "sin cuenta" is heard as "cincuenta": say "no necesitas cuenta".
* English place names: Spanish respellings work (Vice City, Little Cuba, Flip Flop House, Inked Mermaid 2/2 each);
  inline English phonemes were tested and rejected (4/10, and they blur the next word).
* "Sunbelt Highway" failed every spelling: say "la autopista Sunbelt", keep the full name on screen.
* Bounded tests: 2 takes per variant, max 4 variants, then a safe wording; never retry an established failure.

## 4. Financial and legal restrictions

* Additional spending authorized: **$0**. No Everygen credits, purchases, subscriptions, ads, SEO tools, backlinks
  or traffic. Everygen: 56 purchased credits verified Nov 30; full history audit in
  `content/learn/everygen-audit.json` (`python -m studio.credits show`).
* Affiliate: Amazon on the website only (`site/affiliates.json`); Razer partnership active but links OFF until the
  promotional terms are verified; Newegg on hold (Florida eligibility); Rakuten unverified; SteelSeries closed.
  `python -m studio.affiliate status`.
* Licensing: Take-Two inquiry sent Nov 29, no answer yet: no NEW commercial use of Rockstar screenshots, artwork or the
  Leonida map, no YPP application, no sponsored posts (`rights/licensing-requests.json`; follow-up check Dec 17).
* Security: no credentials, private IDs, emails, agreements or financial reports in either public repo; the private
  denylist lives outside git; no history rewrite, force-push or visibility change without the owner; the incident
  remediation plan stays as recorded.
* Analytics: read-only keys, aggregate counts only, no personal data, no fingerprinting; missing data is
  "unavailable", never 0.

## 5. Pending owner tasks (only the owner can do these)

Full list with steps: `docs/OWNER-TODO.md`. Open on Nov 30, newest first:
* Pin our comments on the new Shorts and on both tutorials (YouTube Studio; the API can't pin).
* Set "Related video" on the tracker promo Shorts: English nfn91uxsX2k -> i8oDacRQUK8, Spanish hW1sv8E97RU -> dsulSfhR5TY.
* Upload `output/gta6-progress-tutorial/thumb-es.jpg` as the Spanish tutorial thumbnail (the channel needs phone
  verification for custom thumbnails).
* Say which project the Nov 14 horror/thriller test scenes (186 plan credits) and the Nov 22 "Pulse" sprite edits
  (2 credits) belonged to (Everygen audit open question).
* Share the "Claude Continuity Starter" if it should replace this record (asked once; don't ask again).

## 6. Production checkpoints (ET)

| When | What | Where |
|---|---|---|
| Daily 2:04 AM | fact re-checks (next 2 days, both channels), patch watch, experiment variants, comment replies | `docs/AUTOMATION.md` |
| Daily 3:45 AM | gate + uploads for slots within 48 h, verify, wake-ups | `studio.spend upload` |
| Daily 5:13 AM | helper run: one new item on its own branch (merged at 1 PM after review) | `.claude/commands/daily-video.md` |
| Daily 10:23 AM | Spanish director run | `.claude/agents/vice-replay-es-director.md` |
| Daily 1:05 PM | owner report (one message), experiment readouts (`python -m studio.expreadout --save`) | trigger prompt |
| Slot + 10 min | verify public, post our comment, Instagram queue | send_later wake-ups |
| Dec 3 | Spanish week review (report only) | |
| Dec 4 | long-form decision (ATM + map-secrets guides' search traction) | |
| Dec 5 | 8 AM slot test review | |
| Dec 6 | en-opening-map-first and es-title-natural slots end; readouts continue at 72 h / 7 d | `content/learn/experiments.json` |
| Dec 8 | posting-frequency review (3rd daily Short? owner decides) | |
| Dec 11 | Newegg reply check (read-only) | |
| Dec 12 | Everygen plan credits reset (+500); still $0 authorized | |
| Dec 17 | Take-Two follow-up check | |

## 7. Experiments running (no permanent decision on fewer than 10 fair pairs over two weeks)

`content/learn/experiments.json`: en-opening-map-first (Nov 30-Dec 6), es-title-natural, then one variable at a time:
en-length, en-map-zoom, en-benefit-headline, en-tip-after-reveal, en-cta-save-share; en-pinned-guide-link can run
alongside; es-opening-map-first after es-title-natural. Readout: `python -m studio.expreadout`.
