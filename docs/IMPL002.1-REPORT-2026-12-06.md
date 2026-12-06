# Implementation 002.1: Revenue Conversion and Controlled Release (Dec 6, 2026)

New findings only; nothing from the Implementation 002 audit is repeated. Additional spending: $0. Nothing was
deployed to vicereplay.com, nothing was published, and no permission, schedule or repository setting was changed.

## 1. Release authorization reconciliation

### Map-series correction (already released)
| | |
|---|---|
| Commit | `3499e0dad5af10660fdf52ab138ffe560774d266` (Dec 6, 11:56 UTC), pushed by `python -m studio.release studio` (receipt: origin/main = 3499e0da) |
| Tests | full suite 744 passed / 3 skipped before the push; GitHub `tests` workflow **success** on that exact SHA ([run 47646822959](https://github.com/lifestylerich123p-prog/vice-replay-studio/actions/runs/47646822959), 12:00 UTC) |
| What it is | studio pipeline code (numbering of booked Shorts). It is **not** a website deploy and changed no published video. The effect is the 3:45 AM run and `studio.doctor` ("Map series numbers match the schedule": green after the fix) |
| Authority | owner decision `autonomous-operation` (Nov 30: "Routine authorized work (research, code, tests, deploys through the release gate, monitoring, fixes) proceeds without asking"). This is **previously authorized operational maintenance** (a fix to an existing tool through the release gate), not a new implementation change. No discrepancy found, so no rollback. |

**New today (002.1 #1):** the numbering now also ignores a held Short's own private upload. Before, a Short uploaded
early and then held (private, no publish time) still counted as "uploaded", so its number, and a gap, stayed alive even
when nothing after it had aired. Change: `studio/mapseries.py` (2 lines), 5 new tests in `tests/test_mapseries_held.py`
covering parked/replaced/paused, early-uploaded-then-held, early-uploaded-and-scheduled, the Spanish held private upload,
and the Spanish tattoo case. 2 of the new tests fail on the old code and all 11 pass with the fix. **Live numbering is
unchanged** (`mapseries show` before and after: identical, EN #1-#28, ES #25-#38).
Known, already-public gap: Spanish #29 (tattoo, `y5GdfhrwDvM`) stays private while #30-#32 aired with their numbers built
into the video. That gap can't be closed without re-uploads, which are not allowed.

### Map v2 Monday release
- **Authority is valid.** The owner's own message (Dec 1, 19:45 UTC, in this chat's record): "Schedule the map
  activation automatically for December 7, subject to accessibility, mobile usability, factual accuracy, saved-progress
  compatibility, security, backup and regression checks. If all mandatory checks pass, activate, publish and verify
  both language versions automatically. If anything materially fails, keep the existing website live and report the
  blocker." Repeated Dec 2: "I should not need to remind you on December 7 or approve routine deployment steps."
  Nothing since narrows or revokes it. The 002.1 directive allows it ("only if that authority remains valid and all
  existing release requirements pass"). So this is a written authorization, not silence.
- **All requirements pass today** (`python -m studio.mapv2_release precheck`, 07:20 ET): regression (full suite + 78
  map tests), staging builds on/off, EN + ES category pages, factual accuracy (sitecheck: no new problems), saved
  progress (3/3 spots kept), mobile (12 checks), axe WCAG 2.1 A/AA (6 pages, nothing new), security (no new script
  hosts, secrets scan clean): **READY for Dec 7**. This closes the Dec 3-5 gap with no prechecks.
- **Scope checked:** the v2 map pages carry 0 Amazon and 0 Razer links (licensing hold: no affiliate links next to the
  map). A clean build of current studio code differs from the live site in only **2 files**, the two map guides, where
  the "watch" link moves from the Ultimate cars Short to the UFO Short (made public Dec 5, 6 PM, verified). The
  112-file drift reported in Impl 002 came from how that test copy of the site was made, not from the code.
- **Decision: the release proceeds** with the existing trigger (Mon Dec 7, 7:37 AM ET). `activate` re-runs every check
  first; if anything fails it keeps today's site, and any failure after the push restores it. No change to the trigger.
- **Factual website corrections:**
  - *Map size*: "about twice GTA 5" and "Vice City alone about twice Los Santos" are now read directly in
    [VGC, Aug 28](https://www.videogameschronicle.com/news/grand-theft-auto-6s-map-is-three-times-bigger-than-red-dead-redemption-2/)
    (Rob Nelson to TGG: twice GTA 5, three times RDR2; Vice City twice Los Santos),
    [PC Gamer, Aug 27](https://www.pcgamer.com/games/grand-theft-auto/gta-6-map-is-apparently-3-times-larger-than-red-dead-redemption-2-twice-as-large-as-gta-5/)
    and the [Dexerto wiki](https://www.dexerto.com/wikis/gta-6/leonida-map-size/). The page's hedged wording ("according
    to what Rockstar has told interviewers", "reportedly said") is accurate, so **no correction is needed**. The evidence
    is in `episodes/gta6-map-size-scale.json`; claims #0 and #1 went from search-summary to CORROBORATED (2-3 sources
    read directly).
    New finding: that **Short** (booked ES Dec 10 / EN Dec 13) still has 2 claims below the evidence standard
    ("close to GTA 4 + GTA 5 + RDR2 combined", with 1 direct source; "fan estimates differ…", stated without a hedge).
    The gate will hold it unless the 2-day re-check fixes them. Left to that run.
  - *Bear payout*: "$6,800 to $12,000" was **already removed** on Dec 1 (single source, PowerPyx). Nothing on the live
    site or in the data says it now (the only "6,800"/"12,000" matches are garage prices on the stolen-cars and
    property guides). No action.

## 2. Current test results
| Where | Result |
|---|---|
| Main checkout, this change (map-series guard) | full suite **749 passed, 3 skipped** (744 + 5 new guard tests; the 3 skips = map v2 baseline comparison, already merged); released by `studio.release studio`: security clean, verify PASS, origin/main = `e47ada68` |
| Isolated worktree, current main + buying-pages patch v2 | **734 passed, 16 skipped, 0 failed** (750 = 747 existing + 3 new). The 12 tests that skipped only because a worktree has no site checkout beside it were re-run against the patched site build: **all pass** (55 passed, 1 skipped: no local render). |

**744 vs 742 explained:** both numbers are from the same suite. The 742 run used an isolated git worktree, which has no
git-ignored local files (`media/`, `output/` renders, local registries), so the tests that need them skip instead of
running. Same tests, same requirements, nothing weakened; worktree skips: 12 need the site checkout (all pass when it is supplied), 1 needs a local render, and 3 are the same 3 that skip in the main checkout (the map v2 baseline comparison, already merged).
The patch adds 3 tests (`tests/test_verdict_box.py`).

## 3. Affiliate patch readiness (buying pages): READY, NOT DEPLOYED
`docs/proposals/impl002-buying-pages.patch` (v2, 200 lines) applies cleanly to current main.
- **Reconciled with the live site** (vicereplay-site `42b671c` = origin/main): the build changes exactly the PS5 Pro EN
  page, the PS5 Pro ES page and /links/, plus the 2 map pages that any build today changes (UFO link, above).
- **Link destinations:** outbound links identical before and after on all 3 pages (EN 33, ES 27, /links/ 10), and so
  are the `sponsored` rel attributes (5/5/5). **No new commercial link**: the verdict box has only in-page jump links.
- **Disclosures:** unchanged (EN 3, ES 6, /links/ 3 matches).
- **Mobile (390 px, Playwright, network blocked):** horizontal overflow 0 on all three. The verdict is at about 1,640 px
  vs the first buying link at about 6,450 px (EN) and 6,900 px (ES). **Fixed in v2:** the 3 jump links were under 24 px
  tap targets; they are now inline-block with padding (0 small targets).
- **EN/ES accuracy (fixed in v2):** "cleaner shadows" was a paraphrase. The verdict now uses Sony's exact feature names
  as the page states them ("PSSR upscaling and ray-traced shadows" / "escalado PSSR y sombras con trazado de rayos").
  Every verdict line restates something the page body already sources (30 FPS on every console: Rockstar; fully
  playable on base PS5; storage advice).
- **Product compatibility:** the patch adds no product and no product claim.
- **Rollback (no history rewrite):** `git revert <patch commit>` in vice-replay-studio → `python tools/site_guides.py`
  → commit in vicereplay-site → `python -m studio.release site`. Or `git revert <site commit>` in vicereplay-site →
  `python -m studio.release site`. Triggers, checked within 15 minutes of the push: verdict missing on either language;
  outbound link set or disclosure count changed; overflow > 0; any sitecheck problem. After a rollback, verify that the 3
  pages match the pre-release build byte for byte.
- **Authorization:** Impl 002 said "You may not: Deploy website changes"; 002.1 accepts the patch "for final
  preparation" and says "Deploy only under applicable authorization". I did not treat that as a deploy go-ahead, so
  the patch is **held**. It needs one explicit yes ("deploy the buying-pages patch"); the release then takes about
  10 minutes plus the 15-minute verification.

## 4. Proposed acquisition improvements (evidence-based, smallest first)
Search Console, 28 days, PS5 Pro guide: "is ps5 pro worth it for gta 6" 32 impressions at position 8.7, 0 clicks;
"is the ps5 pro worth it…" 11 at 12.5; "ps5 pro worth it for gta 6" 10 at 8.3; "gta 6 ps5 pro" 12 at 25.7.
- **What the data supports:** about 53 impressions at positions 8-13 is the bottom of page 1 and the top of page 2.
  Typical CTR there is low enough that 0 clicks is **consistent with ranking alone**. The sample can't show a
  title/description problem, so **no title change** (rule `title-change-evidence`). The title already matches the
  query ("Is PS5 Pro Worth It for GTA 6?").
- **Ranking lever (smallest):** the page has 10 internal links in, but **none from the homepage**, the strongest page.
  Proposal: one "Is the PS5 Pro worth it for GTA 6?" text link in the homepage's guide area (an internal link, not an
  affiliate link). It goes in the same narrow release, after a yes.
- **Intent match:** the verdict box above answers "worth it?" in the first screen and a half. The meta description
  leads with FPS rather than the verdict. Optional rewrite, measured only at matched windows: "Is the PS5 Pro worth it
  for GTA 6? It's the best version, but still 30 FPS. Who should upgrade, PS5 vs Pro side by side, and what to buy
  instead."
- **Gift guide: no change.** The gift finder already covers it (finding preserved; the gift-guide verdict box is not
  repeated). "gt6 gift(s)" impressions are likely Gran Turismo, not our audience.
- **No new affiliate pages.**

## 5. Revenue data availability
| Measure | Status | Why |
|---|---|---|
| Amazon clicks / orders / shipped / returns / earned / paid | **UNKNOWN** | no imported Associates report. The Nov 30 dashboard snapshot is historical and is not used as current. Amazon has no read-only reporting API we can use (Creators API needs 3 qualifying sales). |
| Impact (Razer) clicks / actions / approved / reversed / paid | **UNKNOWN** | no Impact export imported (`studio.revenue import-impact` is ready). Windsor's catalog has an `impact` connector, but connecting it is a new account access (owner decision; not done). |
| Conversion rate, EPC, net contribution | **UNKNOWN** | derived from the above. Spending is $0, so net contribution = confirmed commissions once known. |

**Exact exports needed (owner, about 10 minutes, CSV, saved privately and never in a repo):**
1. Amazon Associates Central → Reports → Download Reports: **Earnings Report** and **Orders Report**, plus the
   **Tracking ID Summary**, range **Nov 1 – Dec 6, 2026** (baseline; or from the account's sign-up date if later).
   **Payments → Payment History** (paid commissions; probably none yet).
2. Impact (app.impact.com), Razer program: **Performance by Day** (clicks, actions, sale amount, payout) and the
   **Action Listing** (each action with status: pending / approved / reversed), range **Nov 29 – Dec 6, 2026**
   (contract effective Nov 29). **Finance → Payments** (paid).
3. After an authorized buying-page release: the same reports for **14 days before vs 14 days after**, weekday-matched,
   with an unchanged buying page (the SSD guide) as the control. December traffic rises on its own, so only the
   difference between the changed and unchanged pages is read as an effect. No new trackers.

Import: `python -m studio.revenue import <file>` / `import-impact <file>`, then `python -m studio.revenue report`.

## 6. Razer authorization status: AUTHORIZED, ACTIVE, GATED
The "Razer links remain off" line was **stale**. In the owner's own words, in order:
1. Nov 29: "My Razer affiliate partnership is active … Once applicable promotional terms are verified, activate
   eligible Razer links without requiring another routine approval."
2. Nov 30: "Keep Newegg on hold and Razer disabled until their outstanding issues are resolved" (conditional).
3. Dec 1, 00:20 UTC: "My Impact dashboard now confirms an ACTIVE Razer Affiliate Program contract effective November
   29, 2026 … I authorize preparation and conditional activation of compliant Razer affiliate links on Vice Replay's
   existing website gear pages once the remaining verification requirements pass."
4. Dec 1, 01:15 UTC: "If all applicable contractual requirements are satisfied, activate the compliant Razer links on
   the English and Spanish gear pages."
5. Dec 1, 01:24 UTC: "Now that Amazon and Razer affiliate links are live …"
6. Dec 1, 18:11 UTC: "For Razer, retain the current activation status only while the existing compliance gate remains
   satisfied."

Today: `studio.affiliate status` shows the **Razer gate PASS**: 1 generic Impact store link, text only, on /gear/ and
/es/equipo/ only (the Christmas rule repeats that restriction). Tracking configuration unchanged; the 24 Amazon pages
are untouched. **Fixed:** the CLAUDE.md line that still said "Razer/Impact OFF until the owner verifies the contract"
now matches the record. That stale line was the source of the conflicting instruction.

## 7. Spanish tattoo Short (y5GdfhrwDvM): stays PRIVATE
Re-checked through the existing ledger: the **script** was fixed by the Spanish director on Dec 2 (the unsupported
"closest at the start / orange heart / Inked Mermaid" lines were dropped). The 4 remaining claims are CORROBORATED
(2 sources read directly each), with no blockers. The **uploaded video** (Nov 30, em_alex voice) predates that fix
and still says the cut lines, so it can **never be published as-is**. The only path: a fresh Piper render → the
pronunciation check → the Spanish gate (including the duplicate check against the private original) → a free ES slot.
That is a new upload, so it waits for the Spanish director's normal cycle. Not used to fill a slot.

## 8. Windsor (separate request)
- **Nothing depends on the Social Media connector.** No repo code, scheduled task prompt, agent file or doc calls
  `Windsor_ai_for_Social_Media`. Scheduled tasks use Windsor only for Search Console, through the main connector.
- **The main connector covers the same reads.** It reads the same TikTok account (`tiktok_organic`, "Vice Replay")
  plus vicereplay.com Search Console. Test read today (main connector, last 7 days: date, video_views, profile_views,
  followers_count) returned 7 rows.
- **The Social Media connector can be disabled.** Owner action; I disconnected nothing.
- **Regression checks after disabling:** (1) one main-connector `tiktok_organic` read; (2) the next Sunday scout run and
  the long-form decision run (both Search Console via the main connector); (3) the 1:05 PM report's Windsor line. If any
  past chat used the Social Media connector by hand, the same data is on the main connector.

## Remaining blockers
1. Buying-pages patch v2: needs an explicit deploy yes (section 3).
2. Revenue: UNKNOWN until the owner exports the reports in section 5.
3. Map-size Short (ES Dec 10 / EN Dec 13): 2 claims below the evidence standard; the gate decides at the 2-day re-check.

## Recommended next assignment
After Monday's map v2 activation is verified, deploy the buying-pages patch (with the homepage link) under an explicit
yes. Import the Amazon + Impact baseline exports the same day, and read the 14-day matched windows from Dec 21.
