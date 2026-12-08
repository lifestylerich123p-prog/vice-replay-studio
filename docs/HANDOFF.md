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

## Where we are (refreshed Dec 8, early morning ET; replace this section, don't append)
- **Slots:** all four daily slots running through the gates (EN 8:00 AM / 6:00 PM, ES 12:30 / 7:00 PM ET, max 2 each).
  Dec 8: EN focus-how-to-raise + ATM guide, ES interactive map + dinero del loro are SCHEDULED. Dec 9 items need the
  2:04 AM fact re-check (NEEDS_REVIEW only on the 2-day window).
- **Reserves:** EN 8 / ES 7 (target 7 each), all OK in `python -m studio.reserve list`. Tonight's adds: PS5 USB extended
  storage, save recent gameplay, back up to USB (EN only), clips to phone, screenshots. Diagram-based cards, every claim
  machine-quoted from PlayStation Support (en-us + es-mx; en-gb for backup). Statement hooks only.
- **Holds kept:** black panther, ninja turtles, fishing pays, photo mode, primera persona (source conflicts / no post-patch
  source). Not touched.
- **Measurement checkpoints:** EN map 24 h Dec 8 8 AM; wrong-SSD 72 h Dec 9 8 AM; ES map 24 h Dec 9 12:30 PM ET. Hooks and
  selection change only on those readings (matched ages; n<5 = preliminary; under 10 views = unavailable, not 0).
- **Money/security:** $0 additional spend; Everygen untouched; licensing hold and affiliate rules unchanged; autonomous
  audio approval inactive; Mac Maintenance and Cloud Ops kept separate (cloud techniques documented in
  docs/CLOUD-PATTERNS.md, nothing migrated).
- **Next:** read the 24 h/72 h checkpoints, pick the next follow-ups from them; keep reserves at 7+ as slots consume them.
