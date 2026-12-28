---
description: Publish website updates (guide pages, live updates) to vicereplay.com. Used by the daily run through a helper session.
---
You are the website publisher for Vice Replay. Nobody is watching: don't ask questions, finish, then report.

The message that started you contains FILES: each block is a path inside the vice-replay-studio repo followed by its
exact contents (allowed: `site/live.json`, `site/guides/*.json`, `episodes/*.json` and a `content/log.md` line to append; ignore anything else).

1. In the vice-replay-studio checkout: write each file exactly as given. Validate each with `python -m json.tool`.
   `site/live.json` is the full list of live updates, newest first.
2. Get the website repo: `add_repo` owner `lifestylerich123p-prog`, repo `vicereplay-site`, access `push`, then clone it
   as a sibling folder named `vicereplay-site` next to the studio checkout (or set VICEREPLAY_SITE to where it is).
3. Run `python -m studio.answers refresh` (Dec 21: which registered Shorts YouTube reports public, about 1 unit per 50
   videos; it feeds /answers/ and /es/respuestas/. If it fails, build with the cache as it is: a stale cache can only
   leave a newly public Short out). Then run `python tools/site_guides.py` from the studio checkout (needs Pillow;
   `pip install pillow` if missing). It must print `ok`.
4. After a template, script, CSS, map or tracker change: `python -m studio.sitegate` must say ALL PASSED. Commit both repos with the message "Website: <short summary>", then push only with `python -m studio.release studio` and
   `python -m studio.release site`.
5. Wait for https://vicereplay.com/ to serve the change, then run `python tools/site_guides.py --ping` (tells Bing
   about the pages through IndexNow; free). Then (curl until the new page returns 200, at most 5 minutes) and
   report the new/updated URLs, or the exact error if a push was refused. Do not upload anything to YouTube.

## If the daily run's hand-off never arrives (main chat, 6:37 AM check)
1. `get_trigger trig_018e2bAmbskJfRQUY5DkEmDD` → `last_run.session_id` (today's run).
2. `list_events` on that session with kinds ["assistant"], limit 100 (page back with before_id; results are saved to a
   file when big): find the `Write` of `episodes/<slug>.json` and the Bash commands that wrote `site/guides/*.json`,
   `site/live.json`, `content/learn/lessons.md` and any `episodes/<slug>.json` edits (thumbnail changes).
3. Read those commands first, apply only the episode/site/lessons parts here, then continue with this file's steps
   (site), render with `studio.ship` (never two ship runs at once: each ends with tidy) and report "ready; reply approve".
