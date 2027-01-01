# Nightly prep + comment replies (2:04 AM ET)

Run by the ops worker from Dec 3, 2026 (owner Dec 1 night, permanent decision `ops-worker-authorized`); the main chat ran it
before. Text unchanged from the main chat's trigger prompt (Nov 30 version).

Owner rules: Nov 22 (use the quota for posting and answering comments); Nov 26 (autonomous publishing gate on both
channels); Phase 6 (claim-level source verification); Nov 28 (growth experiment, patch watch, lean usage); Nov 29 (evidence
bases, no hedge-as-bypass); Nov 30 ("do not produce repetitive content about previously covered patches or publish
unverified rumors"); Dec 1 (only quotes that EXPLICITLY state a claim count). `cd /home/user/vice-replay-studio && git pull
--rebase origin main`.

0. **PATCH WATCH**: `python -m studio.patchwatch`. An `ONLINE LEAD` line (Impl 002.4) is only copied into the report for the
   main chat (docs/GTA6-ONLINE-READINESS.md); this run changes nothing for it. For every NEW PATCH HEADLINE (a lead, not a fact): first check whether it
   is a NEW Rockstar patch or another write-up of one we already covered (episodes/gta6-patch-notes-*.json,
   content/learn/patches.json) or not a Rockstar patch at all (mods, jailbreaks, glitch articles): those are QUIET, never
   new content. For a genuinely new patch: read what it changed (Rockstar's notes or 2+ independent outlets) and, for each
   listed Short due in the next 2 days or guide, check whether a claim it makes is no longer true. Changed: cut or correct
   the claim (re-render, vice publish), add its phrase to content/learn/cut-claims.json with the reason, evidence and date,
   and note the guide for the 1 PM run to fix; unchanged: say so in one line. QUIET = continue.
   A new patch also means re-checking the hours in `site/night.json` (the night clock on /night/ and /es/noche/, Dec 27): a changed
   hour is corrected in the guide first, then there; a closing hour no guide gives stays `null`.
   **Official lines** (Dec 24, decision brand-lanes-dec24, `studio/officialwatch.py`, run by patchwatch), report-only:
   `OFFICIAL NEWS` (a new Rockstar Newswire post that names GTA 6 with PC, online or mods), `ONLINE OFFICIAL SIGN` (PlayStation
   or Xbox no longer says "single-player experience") and `RULES CHANGED` (a new date on Rockstar's Mod Guidelines or Terms)
   go to the main chat at the top of the report and repeat every night until the main chat marks them:
   `python -m studio.officialwatch handled <key> "what was done"`. `unavailable` = that page wasn't read, never "no news".
   **PC lines** (owner Dec 23, decision pc-coverage-dec23; docs/GTA6-PC-READINESS.md), all report-only, copied into the
   ops-alerts line:
   - `PC STATUS (official, read <date>): ...` (Rockstar's buy block and Xbox's cloud flags as before) = QUIET.
   - `PC OFFICIAL CHANGE: ...` = re-read Rockstar's GTA VI page, the PlayStation and Xbox GTA VI pages and the Xbox
     Store listing directly (`python -m studio.sourcecheck grep`), list the tracked pages and episodes in
     content/learn/gta6-pc-readiness.json, and send ONE owner line. No Short and no page edit in this run; nothing is
     stated as a fact until verified.
   - `PC STATUS: unavailable (...)` = a read failed: say so, never "no change"; the 1 PM run reads the pages by hand.
   - `PC LEAD (...)` = a headline (or a Rockstar-page hint), never a fact: report it; the main chat verifies on
     Rockstar's / Take-Two's own pages first. Never state it, never book anything from it. Each headline prints once
     (the night it first appears), so a lead missing from tonight's output was reported on an earlier night.
   - `PC NOISE: n ...` = QUIET (unofficial-port, takedown, piracy and scam/download headlines): never content; never
     name, link or quote those headlines anywhere.
1. **FACT RE-CHECKS**: the list comes from `python -m studio.factdue` (Jan 1: made by eye it missed two Shorts). Re-check every
   Short it prints, then run it again: it must say "Nothing to re-check", or the log line names what stays held and why.
   It covers the next 2 days' Shorts on BOTH channels (while `python -m studio.spend horizon` shows a
   temporary override, every Short booked up to that time: the 3:45 AM run uploads them a day earlier. Concretely,
   owner decision v56: the Dec 17 run re-checks Dec 18 leftovers + Dec 19, the Dec 18 run Dec 20; skip ones already
   uploaded or stamped within 2 days of their slot) (content/learn/approved_queue.json: English slots
   "en" and Spanish slots "es" = the slots in config/channel.json, routine + How-To + the daily video without GTA 6 (`slots` + `howto_slots` + `lane_slots` of
   `auto_publish` / `auto_publish_es`; `python -m studio.howto status` lists the How-To ones); skip ones already uploaded): for each episode whose
   content/learn/factchecks.json date is older than today, re-check its key facts. Source order: official Rockstar /
   PlayStation / Xbox pages first (read them directly), then independent outlets and guides; the ONE source policy is content/learn/source-policy.json
   (code: studio.sources; owner Dec 2 + clarification): evidence is judged per claim, never by website category. Do not
   restate or override it here. Record sources by tier in
   content/learn/research-sources.json when new; never present secondary reporting as first-hand testing. Write or refresh
   the episode's "claims" ledger (schema in studio/sources.py: url, type, published, checked = direct | visual |
   search-summary, supports, support explicit|partial|context|contradicts, copies, confidence, wording fact|hedged, kind
   game|real-world; keywords = the phrases that STATE the claim, not bare names) and run `python -m studio.sources
   episodes/<slug>.json`. A hedge is NOT a way past the gate: a material claim that is only a fan interpretation,
   conflicting or unverified is CUT or the Short is HELD (never re-worded to pass); corroborated reporting may stay with
   natural attribution ("guides say"; Spanish: "según las fuentes", never "guías" in Piper narration, lesson L-piper-guias);
   official or directly verified facts are stated plainly. Cut claims go into content/learn/cut-claims.json; when a cut
   claim is also in an already-PUBLIC video, add a correction with `python -m studio.comments correct <id> --text
   "Correction: ..."` and a dated correction line at the top of that video's description (never delete or re-upload).
   Paid-voice Spanish lines (audio_es) can't be re-voiced for free: cut the segment rather than buy a new line. Re-render
   (`python -m studio.make_video episodes/<slug>.json --short [--es]`, one at a time), read the frames (Spanish renders: every
   headline, card line and sub in Spanish), and `python -m studio.vice publish` (no blockers). Then `python -m
   studio.approvals factcheck episodes/<slug>.json --note "<what, which sources, direct or summary>"`. Unsupported, fan-only
   or conflicting material claims: don't stamp (the gate holds it) and log it. Ledgers are required for Shorts booked from
   Mon Nov 30 (config claims_required_from).
   1b. **GROWTH EXPERIMENT** (content/learn/experiments.json + content/learn/growth-plan.md): for each experiment whose
   experiment_slots include one of the next 2 days, take the Short booked in that slot unless already uploaded.
   en-opening-map-first: a location Short gets a FIRST segment that is a map card on the spot (chart "map" on Rockstar's
   official map, the same place the Short names; headline = the answer); not a location Short -> "n/a"; already map-first
   -> "already map-first". es-title-natural: short_es.title = a natural Latin American Spanish search-phrase title with GTA 6,
   no CAPS word, max one hashtag, <= 60 characters, nothing the video doesn't show. One variable only, re-render that
   language, `python -m studio.vice publish` no blockers, append {"date","slot","slug","change"} to the experiment's
   "applied". en-pinned-guide-link (changes no video, no re-render): add one line to that episode's `pinned_comment` ("Every
   spot is pinned on our free map: vicereplay.com/v/map-yt-en/", an existing counted path) after `python -m studio.webcampaigns place
   /v/map-yt-en/ --at <slot> --where "YouTube EN first comment <slug>"`; the control slot keeps its comment unchanged. If the 3:45 AM gate fails the variant, revert (git checkout) and record "reverted: <why>".
2. **Answer comments on BOTH channels** (standing auto-reply approval; rules in .claude/commands/auto-replies.md):
   `python -m studio.replies list` and `python -m studio.replies list --es`, reply to every real comment in the Vice Replay
   voice (natural Latin American Spanish on the Spanish channel; skip spam, trolls and hate; no affiliate links), then
   `python -m studio.replies post output/replies.json` and `python -m studio.replies post output/replies-es.json --es`.
3. Do NOT upload anything in this run (publishing happens at 3:45 AM through the gate). A command refused by a
   tool-permission check: don't retry it another way; log the exact command.
4. `python -m studio.brief --save` (docs/STATE.md, owner Dec 5 compaction protection), then commit docs/STATE.md, episodes/*.json, content/learn/factchecks.json, experiments.json, patches.json, cut-claims.json,
   research-sources.json, our-comments.json, replied.json, quota.json and push with `python -m studio.release studio`.
   One line in content/learn/ops-alerts.jsonl (job "nightly-prep": patches, fact re-checks done/held/cut with reasons,
   experiment changes, replies posted). No separate owner message.
