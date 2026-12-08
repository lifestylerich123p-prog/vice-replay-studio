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

## Where we are (refreshed Dec 8, ~midnight ET; replace this section, don't append)
- **Phase:** owner Dec 8 "Growth phase" (decision v45 growth-phase-dec8). Autonomous publishing through the gates, all
  four slots (EN 8:00 AM / 6:00 PM, ES 12:30 / 7:00 PM ET, max 2 each).
- **Reserves:** rolling minimum 7 per language (config/channel.json reserve_minimum). Now EN 8 / ES 7;
  `python -m studio.reserve list --check` exits 1 below it; the session brief prints the count; the 2:37 PM inventory
  job refills from the format verdict.
- **What to produce (docs/DECEMBER-PLAN.md "Growth phase" verdict):** EN more location / "where is" Shorts and series
  (72 h median 329.5 vs channel 245); hardware how-to measured until n>=5; news stopped. ES is a search channel (85% of
  views from search): more natural "dónde / cómo" location Shorts, no streamer news, hardware at most 1 in 4 slots.
- **Next production:** (1) English "Can you buy houses in GTA 6?" from gta6-comprar-casas-es's claims (only READY gap
  after the scorer fix); (2) long-form guide #1 "GTA 6 shops" per docs/LONGFORM-GUIDE-SHOPS.md (clothing ledger and the
  mask wording check come first).
- **Holds kept:** black panther, ninja turtles, fishing pays, photo mode, primera persona.
- **Checkpoints:** EN map 24 h Dec 8 8 AM; wrong-SSD 72 h Dec 9 8 AM; ES map 24 h Dec 9 12:30 PM ET.
- **Maintenance:** cloud applicability table for What If Arena / Elite Vibes in docs/CLOUD-PATTERNS.md + Drive doc
  section 18. The Workers AI token is Maintenance's; Vice Replay's Cloudflare production is unchanged.
- **Money/security:** $0 additional spend; Everygen untouched; licensing hold and affiliate rules unchanged; autonomous
  audio approval inactive.
