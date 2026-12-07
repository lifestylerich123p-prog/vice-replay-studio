# Companion increment 2: search answers questions (released Dec 7, live read-back PASS)

**Status:** owner, Dec 6, "COMPANION APP EXPANSION" #6: a bilingual assistant grounded only in verified Vice Replay
content, "free search-based functionality before introducing paid AI calls". This is a separate release after
companion 1 (`companion-1-RECEIPT.md`) has passed its live read-back, on Monday Dec 7 or later. It needs companion 1
first, because the answer count runs in `/js/vr-app.js`.

**Patch:** `docs/proposals/companion-2.patch` (on top of companion 1). Files:
- `tools/site_guides.py`: index, search script and labels;
- `studio/siteapp.py`: one count;
- `studio/sitelinks.py`;
- `tests/test_search_index.py` and `tests/test_siteapp.py`;
- `docs/PRIVACY-FEATURE-COUNTS.md`.

## What visitors get
- **Answers in search:** the search on `/`, `/es/`, `/guides/` and `/es/guias/` also returns the quick answers
  already published on our guide pages. Each result shows:
  - the question and a short answer;
  - "Answers · <page> · updated <date>";
  - a link to that page's Quick answers section (`#faq`, now the heading's id).
- **Answers chip:** a new "Answers / Respuestas" chip. Without it, at most 4 answers show among the 12 results.
- **Placeholder:** "Ask or search: how much space, crab, garage, cheats…" / "Pregunta o busca: cuánto pesa,
  cangrejo, cochera, trucos…".

## What answers can contain
No new text is written; the index only copies what our pages already publish. It never includes:
- a page with a pre-launch update note (`NOTICES`);
- a canonical duplicate;
- an answer containing a phrase from `content/learn/cut-claims.json`.

At build time this gives 151 English answers from 41 pages and 116 Spanish answers from 29 pages.

**Tests:** every answer must match its page's FAQ data word for word and link to `#faq` on a page without an update
note. The index stays small: everything except answers is under 60 KB as before, and the whole file is under 30 KB
gzipped (built: about 18 KB EN, 14 KB ES; GitHub Pages sends it gzipped). It loads only when the search box is used.

## Count
`answer`: an answer opened from search.
- **How:** the click leaves a one-time `sessionStorage` note, and the next page's app script counts it, so leaving the
  page can't lose it.
- **Limits:** once per visit; off with "don't count my visits". The query is never sent or stored.
- **Disclosed:** on `/privacy/` and `/es/privacidad/`.
- **Reported by:** `studio.webstats` (`/e/answer/`).

## Tested Dec 6
- **Companion branch:** full suite 826 passed, 8 skipped.
- **Order test:** origin/main → buying-pages → editorial v3 → companion 1 → companion 2, built with `VR_MAP_V2=1`:
  - 100 targeted tests passed;
  - the app check passed 14/14;
  - answers found on EN home, ES home and the EN hub;
  - an answer link lands on Quick answers;
  - `/e/answer/` is requested once, and not again on reload;
  - map pages: 104 markers, 0 errors;
  - sitecheck: only editorial v3's 10 Dec 7 dates.

## Steps
1. Check the gate: companion 1 is live and its read-back passed; the site checkout is clean; `git apply --check --3way`
   is clean.
2. Apply the patch, run the full tests, and commit.
3. Build (`ok 48`), then `python -m studio.sitecheck` (0 problems).
4. `python -m studio.release studio`, then `python -m studio.release site`.
5. **Live read-backs:**
   - `/js/search-en.json` and `/js/search-es.json` contain `"answer"` items;
   - `/e/answer/` returns 200;
   - on a phone-sized browser, searching "how much space" on `/` shows the 212 GB answer and opens
     `/guides/gta-6-storage/#faq`;
   - `python -m studio.sitecheck --live` shows 0 problems.

**Applied Mon Dec 7** after companion 1's live read-back passed (ops-alerts `companion-1-live`). Patch applied cleanly
with `--3way`; build `ok 48`; 153 EN answers from 41 pages; `test_search_index` + `test_siteapp` 20 passed; sitecheck 0
problems (same warnings as live); affiliate destinations identical on all 83 changed pages (111 links); local 390 px check
PASS ("how much space" -> 212 GB answer -> `/guides/gta-6-storage/#faq`; ES "cuánto pesa" -> 212 GB; `/e/answer/` once;
0 JS errors). The 212 GB answers use the corrected wording (PlayStation says to clear at least 212 GB; Rockstar hasn't
published a size).

**Live, Mon Dec 7:** studio `4dd46ed`, site `9bd383b` (844 passed). Every step-5 read-back passed: 153 EN / 118 ES
answers live, `/e/answer/` 200, the phone search check (212 GB -> storage `#faq`, counted once, 0 JS errors), `sitecheck --live`
0 problems; the companion 1 app check still passes. Record: ops-alerts `companion-2-live`.

## Rollback
`git revert` the companion-2 commit, then build and release studio + site. The worker is unchanged in kind (the app
shell version changes), so there is nothing extra to switch off.
