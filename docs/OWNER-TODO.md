# Owner checklist: one list, highest impact first (updated 2026-11-30, 2:45 PM ET)

Only things the system can't do (owner login, no API, or a decision). Each item says why it matters with today's
numbers. Tell the main chat "done: <number>" and it is checked and ticked; nothing is marked done until verified.
Per-video Studio actions (pins, Related video) also live in `content/learn/owner-actions.json`
(`python -m studio.owner_actions`). The 1 PM report shows only what changed; the full list is here.

## Do first (traffic and revenue; about 30 minutes in total)

| # | Task | Why it matters (evidence) | Exact steps | Time |
|---|---|---|---|---|
| 1 | **Set "Related video" on our public Shorts** | It's the only clickable link a Short has. Links in Shorts descriptions and comments are not clickable, which is the main reason our tracked video links got **0 likely-human clicks** (79 of 137 link hits were automated scanners; content/research/2026-11-30/zero-click-diagnosis.md) | Open https://studio.youtube.com → Content → Shorts → the Short → Details → **Related video** → pick the video named in `content/learn/related-videos.md` → Save. Start with the two tracker promos: https://studio.youtube.com/video/nfn91uxsX2k/edit (→ "How to Track Your GTA 6 Progress") and https://studio.youtube.com/video/hW1sv8E97RU/edit (→ "Cómo llevar el control de tu progreso en GTA 6"), then the rows marked NEW from the top | 1 min per Short |
| 2 | **Channel links on both YouTube channels** | A clickable route for Shorts viewers who tap the channel name | English: https://studio.youtube.com/channel/UCzk9Wts3WFynOHZQJRWOQIw/editing/details → Links → add "Guides + interactive map" = https://vicereplay.com/v/channel-map/ → Publish. Spanish: https://studio.youtube.com/channel/UCWPnqYqYu9_CLsJ8Bk1MPgQ/editing/details → Enlaces → "Guías y mapa" = https://vicereplay.com/es/ → Publicar | 3 min |
| 3 | **Search Console: Spanish sitemap + indexing requests** | 0 Spanish pages had search impressions in 28 days (not proof they aren't indexed: only you can check). The new Spanish hub and 2 new Spanish guides went live today | https://search.google.com/search-console → property vicereplay.com → Indexing → Sitemaps → add `sitemap-es.xml`. Then URL inspection → "Request indexing" for: https://vicereplay.com/es/guias/ , https://vicereplay.com/es/guias/donde-se-puede-jugar-gta-6/ , https://vicereplay.com/guides/gta-6-shopping-guide/ , https://vicereplay.com/es/ (a few per day). Screenshot the Pages report filtered by sitemap-es.xml (docs/SEARCH-CONSOLE-STEPS.md) | 10 min |
| 4 | **Rakuten: activate the login before about Dec 1, 9:30 AM ET** (time-limited) | The 48-hour activation link from Rakuten's Nov 29 email expires; without it nobody can see which advertisers approved Vice Replay | Open Rakuten's Nov 29 email → activation link. Then note: account status, partnered/pending advertisers, tax form (W-9) status, payment method; tell the main chat. Don't apply to Newegg there | 5 min |
| 5 | **Allow the independent gaming sites (one change)** | Today you approved 6 official sites (Xbox, PlayStation, Amazon, Rockstar's article server). The second part of the request, 12 independent publications, was rejected by the environments service (not by you), so 23 gameplay claims (cheats, garages, outfits, shops) can only be checked through search summaries | Cloud environment menu in this session's title bar → **vice-replay-studio** → Edit → Network access → Allowed domains, add: `www.gamespot.com`, `www.ign.com`, `www.eurogamer.net`, `www.pcgamer.com`, `www.windowscentral.com`, `www.videogameschronicle.com`, `www.shacknews.com`, `kotaku.com`, `gamerant.com`, `insider-gaming.com`, `game8.co`, `www.powerpyx.com` (keep "Allow package managers" ticked). Docs: https://code.claude.com/docs/en/cloud-environments#network-access | 2 min |
| 6 | **Amazon Associates: sign-up date + report export** | Without an exported report every revenue number stays "unavailable"; Amazon reviews the account after 3 shipped sales within 180 days of sign-up (dashboard: 1 ordered, 0 shipped) | https://affiliate-program.amazon.com/home/reports → download the Earnings and Orders reports (CSV) for the last 30 days → put them in the Drive "Creator HQ" folder or attach them here; note the sign-up date. Never buy through our own links | 5 min |

## Then (quality and reach)

| # | Task | Why it matters | Exact steps | Time |
|---|---|---|---|---|
| 7 | **Verify the Spanish channel by phone** | Custom thumbnails are blocked on Vice Replay en Español (the Spanish tutorial has none) | Sign in as the Spanish channel → https://www.youtube.com/verify → phone number → code. The system re-tries the blocked thumbnails by itself | 3 min |
| 8 | **Pin our 4 comments** | The pinned comment carries the one-tap prompt; the API can post it but not pin it | https://studio.youtube.com/video/cz0qm5w73AE/comments , https://studio.youtube.com/video/i8oDacRQUK8/comments , https://studio.youtube.com/video/2W1-Kq9EaXc/comments , https://studio.youtube.com/video/dsulSfhR5TY/comments → our comment → ⋮ → Pin | 2 min |
| 9 | **TikTok website link (only if the field exists)** | The Instagram bio link is already set (/v/ig/ since Nov 29, done); TikTok has no clickable route to the site yet | TikTok → Edit profile → look for a "Website" field → https://vicereplay.com/v/tt/ . If the field isn't there, leave it (switching to a Business account limits sounds) | 1 min |
| 10 | **One short gameplay capture session** | The strongest fix for the evidence audit: a recorded test turns a claim into "gameplay-verified" (cheat steps, garage slots, outfits in the trunk, shop menus) and upgrades booked Shorts with real footage | Drive "Gameplay Drop Zone" → "Gameplay capture plan (the one list, Nov 29)"; the 15-minute version is enough to start. Radio/music off; one line per clip: console, game version, what you did, what happened | 15-60 min |

## Decisions (reply with one line)

| # | Decision | Context |
|---|---|---|
| 11 | "retitle trivia" | The long video kSufP4pt08I is titled "...Leaks & Spoilers..."; that breaks our no-spoilers/no-leaks rule. Suggested: "GTA 6 Trivia: 50 Questions (Quiz)". Only the title changes |
| 12 | "actualiza el canal" | Spanish channel page update (trailer + description), proposal in docs/CHANNEL-PAGE-PROPOSAL.md; English was done Nov 29 |
| 13 | Razer terms | Links stay off until you send Impact → Razer contract/terms (website allowed? disclosure wording? countries?) |
| 14 | Repository history cleanup | The Nov 29 confidentiality incident: approve the tested history rewrite + force-push, or leave it (details only in your private Drive record) |

## Optional

- GitHub → https://github.com/settings/emails → "Keep my email addresses private".
- Bing Webmaster Tools (docs/BING-WEBMASTER-STEPS.md); Test & Compare on the English tutorial thumbnail; Miami landmark filming (docs/COMPETITOR-AUDIT.md section 5).

## Waiting, nothing to do

Take-Two licensing reply (sent Nov 29; a follow-up draft around Dec 17, never sent for you) · Newegg eligibility (on hold) ·
SteelSeries (applications closed) · Windsor free trial (data shows "unavailable" if it stops) · HTTPS (verified on Nov 30).

Not owner tasks (automatic): publishing through the gate, comments, Instagram queue, TikTok files, site updates, fact
re-checks, research, playlists.
