# Controller handoff (kept current by the main chat; read this instead of old conversations)

Start here: CLAUDE.md -> content/INDEX.md -> docs/CONTINUITY.md (section 1 = all owner decisions, generated from
config/decisions.json) -> this file. Never load past conversations.

**Authority:** one production controller = the main chat (session_01CJRsWP9GjYTirqgQXefGyG). Ops worker
session_01CJRsWQGJvJCLhcnwhfBZM3 runs routine jobs (docs/OPS-JOBS.md). Fable consultant session_01CJRsWRuw8o7NKExFkqbLTQ
(archived Dec 7, unused; unarchive first) only via docs/FABLE.md. TikTok files chat session_01CJRsWQ4prmRGdfaEyZXz7q. Two controllers must never publish at once:
a new controller takes over only after every main-chat scheduled task is re-created for it and the old one is idle.

**Current state lives in files:** calendar content/learn/approved_queue.json (+ `python -m studio.calcheck --live`);
gate states `python -m studio.approvals status`; reserves content/learn/reserves.json (pool=holiday kept apart);
policy worklist content/learn/semantic-fixes.json policy_items; Christmas campaign content/learn/holiday-2026.json +
docs/HOLIDAY-2026.md; Dec 7 map release docs/DEC7-RELEASE.md + `python -m studio.mapv2_release status`; job log
content/learn/ops-alerts.jsonl; lessons content/learn/lessons.json; affiliate rules site/affiliates.json + studio.affiliate.

**What runs without Claude:** YouTube publishes already-uploaded Shorts at their publishAt on its own; the website is
static (stays up); GitHub Actions monitor uptime/SSL/links (studio.monitor) and open an issue on failure.
**What needs Claude (scheduled sessions):** 2:04 AM nightly prep (fact re-checks, comments), 3:45 AM publish-run
(uploads due Shorts through the gate; without it, Shorts not yet uploaded miss their slots), slot wake-ups (verify +
comment), 2:37 PM inventory, 10:23 AM Spanish director, 1:05 PM report (+ Instagram queue + affiliate mail, main only),
Sat Dec 5 report, Dec 7 map release (main). **Owner-only:** TikTok posting, Studio pins/related videos, Amazon and
Impact reports, account security.

## Where we are (refreshed Dec 8, ~1:30 AM ET; replace this section, don't append)
- **Phase:** owner Dec 8 "Growth-phase strategy accepted" (decision v46 growth-allocation-dec8): effort ~40%
  acquisition / 25% quality / 20% website + money / 10% long-form / 5% infrastructure, adjusted only on measured
  results. Autonomous publishing through the gates, all four slots (EN 8:00 AM / 6:00 PM, ES 12:30 / 7:00 PM ET).
- **Reserves:** rolling minimum 7 per language. Now EN 9 / ES 7 (`python -m studio.reserve list --check`); newest EN
  reserve "Can you buy houses in GTA 6?" (gta6-buy-houses: re-check its facts within 2 days of whatever slot it gets).
- **Weekly targets:** `python -m studio.targets` (week of Dec 7, 17 lines from actual baselines; YouTube lines wait for
  Analytics days after Dec 5; Amazon lines have no baseline until an Associates report is imported). Review Mon Dec 14.
- **Long-form #1 (shops guide):** 4 independent reviews (FAIL, FAIL, PASS, PASS on the exact file), long-form gate
  PASS, uploaded scheduled as bE_jtmXjhaY for 7:00 AM ET Wed Dec 9 (API read-back verified). A one-time 7:25 AM ET
  check-in verifies public, posts the comment and sets published_at in guide-launches.json (batch shops-guide-2026-12,
  read out at 24 h / 72 h / 7 d by the 1:05 PM report). Owner actions queued: related:shops-guide-6, pin:bE_jtmXjhaY.
  Record: docs/LONGFORM-GUIDE-SHOPS.md. Long videos publish autonomously through the long-form gate (decision
  longform-autonomy-dec8); next: vehicles / advanced tracker guide, Tue Dec 15 7:00 AM ET, UPLOADED Dec 13 as 8r0zwaZrGd4 (private, publishAt 2026-12-15T12:00Z; docs/LONGFORM-GUIDE-VEHICLES.md: the Dec 13 re-check found PowerPyx now lists the Mamba GT as Chapter 4, so the timing lines were corrected, render 8 passed independent review 6 and the gate). Tue Dec 15 check-in verifies public, posts the comment, starts measurement; owner item #25 (Related video on 6 car Shorts + pin). Owner Dec 13: keep the scheduled release as is; readouts run through the 1:05 PM report step 6b (24 h due Dec 17, 72 h Dec 19, 7 d Dec 23, pending until Analytics has the days); #25 automation re-checked Dec 13: no officially supported method (docs/LONGFORM-GUIDE-SHOPS.md "Re-checked Dec 13"), stays manual, re-check at the next guide upload.
- **What to produce next:** EN location / "where is" Shorts and series follow-ups; ES search-driven "dónde / cómo";
  website: qualified external arrivals through content + search before new map features.
- **Monitoring:** site-functional issue (map search "not visible") was a stale browser check, not a broken site: the
  Dec 7 usability release closes the Layers & search panel on maps under 760 px. tools/functional_check.js now opens it
  like a visitor (lesson L-monitor-stale-after-ux-change); the issue closes itself on the next scheduled run.
- **Holds kept:** black panther, ninja turtles, fishing pays, photo mode, primera persona.
- **Checkpoints:** EN map 24 h Dec 8 8 AM; wrong-SSD 72 h Dec 9 8 AM; ES map 24 h Dec 9 12:30 PM ET.
- **Maintenance:** owns the shared Cloudflare initiative and the Workers AI token; cloud patterns in
  docs/CLOUD-PATTERNS.md + Drive doc section 18. Vice Replay's Cloudflare production is unchanged.
- **Money/security:** $0 additional spend; Everygen untouched; licensing hold and affiliate rules unchanged; autonomous
  audio approval inactive.
