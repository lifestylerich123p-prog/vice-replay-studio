# Owner checklist: one prioritized list (updated 2026-12-27: #29 now covers both repositories + 3 account settings, #30 private check list; 2026-12-23: #27 YouTube Reporting API, #28 TikTok file storage, #29 branch protection; 2026-12-13: #25 vehicles guide added; 2026-12-08: #24 shops guide added; #15 Instagram insights: exact steps)

Only things the system can't do (your login, no API, or your decision). Highest revenue impact first. Tell the main chat
"done: <number>" and it is checked and ticked; nothing is marked done until verified. Per-video Studio actions also live in
`content/learn/owner-actions.json` (`python -m studio.owner_actions`). The 1 PM report shows only what changed.
Done since Nov 30: research hosts allowed (Dec 1, verified) · Rakuten profile 3/4 · GameStop application sent · Razer contract reviewed · Impact site verified ·
Razer links live on the gear pages · Amazon payment info · #22 storage video public + Related video (Dec 7, verified).

## Today at a glance (owner Dec 1: AUTO / HOLD / OWNER / URGENT)
- **URGENT** (security / financial / account risk): none.
- **Dec 22, #26 (backup publisher keys): DONE and VERIFIED (Dec 22 9:10 PM ET).** GitHub run backup-keycheck 51225353936 green: repository variable PUBLISH_FALLBACK = on, all 4 YouTube keys open the right channels with upload permission; issue #10 closed itself. The backup publisher can now start on an outage day. Nothing else to do: the check runs daily (10:17 AM ET) and reopens a `backup-keys` issue if anything breaks.
- **PRIORITY:** #24 (Wed Dec 9 after 7:00 AM ET, ~7 min): Related video on 6 shop Shorts -> the new shops guide, and pin
  our comment on the guide (section B, #24). #22 (storage long video + Related video) was DONE Dec 7 ~4:05 PM ET and verified (section D, #22);
  its 24 h / 72 h / 7 d readouts run in the 1:05 PM report. #25 (Tue Dec 15 after 7:00 AM ET, ~7 min): Related video on
  6 car Shorts -> the new vehicles guide (8r0zwaZrGd4), and pin our comment on it (section B, #25).
- **OWNER** (needs your login or decision): #1-#3 (getting paid), #5-#7 (traffic), #9-#15, #29 + #30 (safety settings, Dec 27), decisions #18-#20 (#16 + #17 done Dec 23); #23 PS5 photos for the SSD install Short (Dec 7, optional, only with an SSD at hand; since Dec 8 not needed to publish: the Short runs on our own diagrams, EN + ES reserves; photos would only upgrade it, don't re-ask). (#8 research sites: done Dec 1, verified.)
- **HOLD** (waiting on evidence, not on you): booked Shorts whose sources are being re-read directly now that the hosts are open (Dec 1 audit); anything that still can't be verified stays held with its series number. Candidate list: content/research/2026-12-01/candidates.md.
- **AUTO** (done without you): publishing through the gate, wake-ups (studio.wakeup), Instagram queue, fact audits,
  affiliate scans, site fixes, research, backups check (1:35 PM).

## A. Revenue and getting paid (do first)

### 1. Amazon Associates: sign-up date + report export (5 min), our top revenue priority
**Tell the main chat your sign-up date** (Associates Central; the deadline is that date + 180 days, and we don't know it):
just the date and the qualifying-sales count, no IDs. We searched the connected Gmail read-only on Nov 30: it has **no
Amazon Associates email at all**, so the account was probably opened with another email address. The fastest route is the
"Welcome to Amazon Associates" email in that other inbox (its date = sign-up date). Revenue stays "unavailable" until Amazon's own export is imported;
Amazon reviews the account after 3 shipped sales within 180 days of sign-up (owner-reported: Nov 29 snapshot 40 clicks, 1 ordered,
0 shipped; Nov 30 night 41 clicks; payment info submitted. Verified platform records: none until an Associates export is imported). Plan: content/research/2026-11-30/amazon-qualifying-sales-plan.md. Steps (and what is tracked: clicks, ordered, shipped, returns, commissions, separately):
docs/AMAZON-REPORT-IMPORT.md. Never commit the CSV (public repos). **Dec 7 (owner: "prioritize obtaining the next Amazon Associates report")**: export Earnings + Orders reports for Nov 1, 2026 to the last complete day; we then report Nov, Dec-to-date and the Mon-Sun weeks next to the website weeks.

### 2. Impact payout settings (5 min, in Impact)
Razer commissions can only be paid once these are set: Settings → Finance → **Tax Documents** status, **bank account**
(Autopay needs 2FA), **2FA** on, phone verified, currency **USD** (it can't be changed later). Also decide what to do with
the older second Impact login from Nov 18 (check its To Do "Publisher Applied" and that its balance is $0; keep, link
under one username, or close: your call; an account that can't be paid for 6 months starts a monthly fee).

### 3. (closed Dec 1) Rakuten discontinued permanently by the owner: nothing to watch or do (decision rakuten-discontinued).

### 4. Optional: 3 Razer product links (3 min, in Impact)
Today the Razer links open the store home page (labels say so). Impact → **Create a link** → paste each product page →
copy: https://www.razer.com/console-accessories/razer-quick-charging-stand-for-playstation-5 ,
https://www.razer.com/console-controllers/razer-wolverine-v3-pro ,
https://www.razer.com/console-headsets/razer-blackshark-v3-pro-for-playstation ; paste the three links in the chat (we
check each against the ineligible-SKU list in your contract view, if you tell us it isn't listed). Why manual: Impact
makes product links only through your login (content/research/2026-12-01/impact-deep-links.md).

## B. Traffic to the buying pages

### 5. Search Console: Spanish sitemap + indexing requests (about 15 min; updated Dec 8 after the search audit)
Why: 14 of our 60 English pages had Google impressions in the last 7 days and 0 of the 40 Spanish pages. The audit
found no technical block (all 100 sitemap URLs return 200, canonicals and hreflang valid; the one gap, the two homepages
not naming each other, is fixed in the Dec 8 site release). Only Search Console shows whether Google indexed them.
Open https://search.google.com/search-console and pick vicereplay.com, then:
1. **Indexing → Sitemaps:** check `https://vicereplay.com/sitemap.xml` is listed; add `https://vicereplay.com/sitemap-es.xml` → Submit.
2. **Indexing → Pages**, filter "sitemap-es.xml": screenshot the "Why pages aren't indexed" table and paste it here.
3. **Performance → Search results**, date range 3 months, filter Page → "URLs containing" `/es/`: screenshot (our
   automatic snapshot covers only 7 days).
4. **URL inspection** (search bar at the top): paste each URL below, click "Test live URL", check that
   "User-declared canonical" equals "Google-selected canonical", then **Request indexing**. Google allows only a
   few a day: if it says the quota is used up, continue tomorrow in this order:
   - **Start with these five (Dec 29):** Nov 29 - Dec 27, only 30 of our 159 pages appeared in Google at all, and 15 of the
     24 pages with store links never did. The reason Google shows for the first one is what we need most.
     https://vicereplay.com/guides/gta-6-best-ssd/ , https://vicereplay.com/guides/gta-6-xbox-storage-size/ ,
     https://vicereplay.com/guides/gta-6-ultimate-edition/ , https://vicereplay.com/es/guias/mejor-ssd-gta-6/ ,
     https://vicereplay.com/es/guias/precio-gta-6/
   1. https://vicereplay.com/guides/gta-6-map-leonida-places/ (our map: no Google views in 28 days to Dec 22; Dec 24 check: nothing on
      our side blocks it, 31 of our pages link to it, so the reason Google shows here is what we need)
   2. https://vicereplay.com/guides/gta-6-character-customization/ (160 views, 1 click; rewritten Dec 24)
   3. https://vicereplay.com/guides/gta-6-shopping-guide/ (updated Dec 24)
   4. https://vicereplay.com/es/guias/mapa-gta-6/
   5. https://vicereplay.com/es/
   6. https://vicereplay.com/guides/gta-6-ghost-ship/
   7. https://vicereplay.com/guides/gta-6-patch-notes/
   8. https://vicereplay.com/es/guias/gta-6-notas-del-parche/
   9. https://vicereplay.com/es/guias/
   10. https://vicereplay.com/guides/gta-6-ps5-pro-worth-it/
5. Tell the main chat "done: 5" with the screenshots; we read the reasons and fix what is ours. Background:
   docs/SEARCH-CONSOLE-STEPS.md.

### 6. Related video on the 5 highest-opportunity Shorts (1 minute each)
Links under a Short aren't clickable; "Related video" is the only tap from a Short (79 of 137 link hits so far were
scanners, 0 likely human). Open each link → Details → **Related video** → search the title → Save.

| # | Short (views) | Open | Select this Related video | Why |
|---|---|---|---|---|
| 1 | Shoe store (1,258) | ~~https://studio.youtube.com/video/CGAd-LB82d4/edit~~ | replaced by #24 (pick the shops guide instead) | the guide answers the whole shopping cluster |
| 2 | Backrooms (1,046) | https://studio.youtube.com/video/yBc7KGUJWsc/edit | "GTA 6 Map: Every Secret and Exactly Where..." (long, nbxIU7S67c4) | long video: its description link to the map guide IS clickable |
| 3 | Not enough space (981) | https://studio.youtube.com/video/Wl6K3f5FtVU/edit | "GTA 6 vs GTA 5 on PS5: 30 FPS vs 60" (sEg8EWL2XPA) | same hardware question cluster |
| 4 | Don't grind money in Chapter 1 (580) | https://studio.youtube.com/video/vkvg5KPqb70/edit | "GTA 6 ATM Robbery Guide..." (long, n78uk6y2gKE) | long video with a clickable link to the ATM guide |
| 5 | Easiest early money is underwater (403) | https://studio.youtube.com/video/Ocu-HYE9Ygw/edit | "GTA 6 ATM Robbery Guide..." (long, n78uk6y2gKE) | same money cluster, clickable long video |
The rest (content/learn/related-videos.md, incl. the two tracker promos) can wait.

### 24. Shops guide: Related video on 6 Shorts + pin our comment (Wed Dec 9 after 7:00 AM ET, ~7 min)
The guide "GTA 6 Shoe Store, Clothes and Masks: Where to Buy Them" (bE_jtmXjhaY) goes public at 7:00 AM ET Dec 9; before
that it doesn't appear in the Related video picker. Signed in as Vice Replay (@ViceReplayTV-q8s):

| # | Short | Open | Do |
|---|---|---|---|
| 1 | Shoe store | https://studio.youtube.com/video/CGAd-LB82d4/edit | Details → Related video → pick the shops guide (bE_jtmXjhaY) → Save |
| 2 | Clothing store | https://studio.youtube.com/video/kKtexV69F-Q/edit | same |
| 3 | Mask | https://studio.youtube.com/video/YlVyesTxTZg/edit | same |
| 4 | Barber | https://studio.youtube.com/video/WvHbn0jE1Ms/edit | same |
| 5 | Tattoo shops | https://studio.youtube.com/video/3BaP7cJUbNI/edit | same |
| 6 | Sell jewelry | https://studio.youtube.com/video/tvpqPOgIyJY/edit | same |
| 7 | Pin | https://studio.youtube.com/video/bE_jtmXjhaY/comments | find our comment "Which shop do you need first? Reply 👟 shoes, 🎭 masks or 🖋 tattoos…" (posted by the system ~7:25 AM ET) → ⋮ → Pin |

Reply "done: 24" (or the numbers you did). The API can't read either setting back, so your reply is the record; the
readout then confirms the Related videos indirectly when the guide shows RELATED_VIDEO traffic from these Shorts. Why manual: YouTube's API has no Related-video field
and no pin call (docs/LONGFORM-GUIDE-SHOPS.md, automation table). Queue keys: related:shops-guide-6, pin:bE_jtmXjhaY.

### 25. Vehicles guide: Related video on 6 car Shorts + pin our comment (Tue Dec 15 after 7:00 AM ET, ~7 min)
The guide "GTA 6 Advanced Tracker: How to Keep, Register and Sell Cars" (8r0zwaZrGd4) goes public at 7:00 AM ET Dec 15;
before that it doesn't appear in the Related video picker. Signed in as Vice Replay (@ViceReplayTV-q8s):

| # | Short | Open | Do |
|---|---|---|---|
| 1 | How to keep a stolen car | https://studio.youtube.com/video/ICl4UfUd3eg/edit | Details → Related video → pick the vehicles guide (8r0zwaZrGd4) → Save |
| 2 | Ultimate Edition cars | https://studio.youtube.com/video/3ZnShxwD4vQ/edit | same |
| 3 | Mod shop locations | https://studio.youtube.com/video/EhUFepOB3EA/edit | same |
| 4 | Paul Walker's car | https://studio.youtube.com/video/ChmiOLulOvo/edit | same |
| 5 | Car dealership | https://studio.youtube.com/video/6j7fonCRcvc/edit | same |
| 6 | Can you buy houses | https://studio.youtube.com/video/8oPQBaq1BQQ/edit | same |
| 7 | Pin | https://studio.youtube.com/video/8r0zwaZrGd4/comments | find our comment "Which car are you keeping first? Reply 🚗 with its name…" (posted by the system ~7:25 AM ET) → ⋮ → Pin |

Reply "done: 25" (or the numbers you did). The API can't read either setting back, so your reply is the record; the
readout then confirms the Related videos indirectly when the guide shows RELATED_VIDEO traffic from these Shorts.
Queue keys: related:vehicles-guide-6, pin:8r0zwaZrGd4.
Can this be automated? Checked again Dec 13 against YouTube's official API definition (Dec 10, 2026 revision): no.
It has no field for a Short's Related video and no way to pin a comment, and scripting YouTube Studio would break
YouTube's terms. This step stays manual (owner confirmed Dec 13: keep #25 manual, no unofficial Studio automation, no
further resources on it); only the read-only check is repeated each time a new guide is uploaded. Details:
docs/LONGFORM-GUIDE-SHOPS.md, "Re-checked Dec 13".

### 7. Channel links on both YouTube channels (3 min)
Clickable route for people who tap the channel name. English: https://studio.youtube.com/channel/UCzk9Wts3WFynOHZQJRWOQIw/editing/details
→ Links → "Guides + interactive map" = https://vicereplay.com/v/channel-map/ → Publish. Spanish:
https://studio.youtube.com/channel/UCWPnqYqYu9_CLsJ8Bk1MPgQ/editing/details → Enlaces → "Guías y mapa" = https://vicereplay.com/es/ → Publicar.

(#8 "Allow the research sites" was DONE by the owner on Dec 1 and verified the same morning: 13 of the 19 hosts load; 6 answer with their own bot check and are replaced by other sources. Record: content/learn/research-access.json.)

## C. Quality and reach

| # | Task | Why it matters | Exact steps | Time |
|---|---|---|---|---|
| 9 | **Verify the Spanish channel by phone** | Custom thumbnails are blocked on Vice Replay en Español (the Spanish tutorial has none) | Sign in as the Spanish channel → https://www.youtube.com/verify → phone number → code. The system re-tries the blocked thumbnails by itself | 3 min |
| 10 | **Pin our 5 comments** (incl. the Dec 1 trivia correction) | The pinned comment carries the one-tap prompt; the API can post it but not pin it | https://studio.youtube.com/video/cz0qm5w73AE/comments , https://studio.youtube.com/video/i8oDacRQUK8/comments , https://studio.youtube.com/video/2W1-Kq9EaXc/comments , https://studio.youtube.com/video/dsulSfhR5TY/comments , https://studio.youtube.com/video/kSufP4pt08I/comments (the "📌 Correction" comment on the trivia video) → our comment → ⋮ → Pin | 2 min |
| 11 | **TikTok website link (only if the field exists)** | The Instagram bio link is already set (/v/ig/ since Nov 29, done); TikTok has no clickable route to the site yet | TikTok → Edit profile → look for a "Website" field → https://vicereplay.com/v/tt/ . If the field isn't there, leave it (switching to a Business account limits sounds) | 1 min |
| 12 | **One gameplay test session (the one list, Nov 30)** | Turns the 24 claims that still rest on search summaries (garage capacity, outfit storage, property, shop mechanics, cheats) into "gameplay-verified" or corrected ones, and gives us original footage for Shorts, guides and map pins | Drive → Vice Replay Gameplay → "✅ Gameplay TEST session (the one list, Nov 30)": https://docs.google.com/document/d/1M83whhpxtq01yqcOVDrJAh4TlTIva5PiRLbvd4Ml35A/edit (same as rights/gameplay-test-session.md). Part A first (garages, property, outfits, shops); cheats only in a separate save after the story. NEW Part D (Dec 1, ~5 min): fishing payout, Photo Studio, Randy's Wish List count: unlocks the 3 Shorts the audit had to hold. NEW Part E (Dec 6, ~5 min): the settings captures #17-21 in rights/gameplay-shot-list.md (subtitle size, minimap, Auto Drive, high contrast/color, GPS voice; effect off → menu → effect on; console in Español (Latinoamérica) if possible): gives the exact menu labels and unlocks 5 Spanish settings Shorts | 65-95 min |
| 13 | **Post the long map walkthrough (EN + ES), ready since Nov 29** | A long video's description links ARE clickable (Shorts' aren't); it's the natural "Related video" target for our map/location Shorts | Upload output/gta6-map-walkthrough/gta6-map-walkthrough-en.mp4 to the English channel and -es.mp4 to the Spanish one as normal (long) videos, title/description from the matching .txt; tell the main chat the time so the link placement is recorded | 10 min |
| 14 | **Instagram → Facebook sharing: check one setting** | Facebook sent 12 visits last week, most likely from Instagram posts shared there (Facebook captions are clickable) | Instagram → Settings → Accounts Center → Sharing across profiles: note whether posts are shared to Facebook; tell the main chat (don't change anything unless you want to) | 1 min |
| 15 | **Instagram insights permission: exact steps (Dec 8 directive; confirmed missing Dec 2, API error #10)** | Without it Reel views, reach, saves and shares read "unavailable", so we can't tell whether 4 posts a day earn their effort; posting itself keeps working either way | 1) https://developers.facebook.com/apps → open the app that posts for @vice.replaytv → left menu **Instagram** → **API setup with unified login** (the same screen used on Nov 19). 2) Edit the existing settings (or **Create new settings** with the same choices: login variation General, token type **System User Access Token**, asset = vice.replaytv) and tick **instagram_manage_insights** next to the ones already ticked (instagram_basic, instagram_content_publish, instagram_manage_comments) → Save. If Meta says the permission needs access first: App Dashboard → **App Review → Permissions and Features** → instagram_manage_insights → request the access it offers for your own account, then repeat step 2. 3) **Generate access tokens** → copy the new token (don't paste it in chat). 4) Tell the main chat "done: 15": it opens the secure form for **graph.facebook.com** where you paste the token (it replaces the old one; it is never written to files or chat), then runs `python -m studio.instagram_upload --check` (posting still works) and `python -m studio.ig_stats` (views/reach appear). Nothing else changes: same account, same cap (4 a day, 60 min apart) | 5 min |
| 23 | **6 phone photos of your own PS5 for the SSD install Short (only if you have an M.2 SSD to fit; never buy one for this)** | Owner Dec 7 #3: the PS5 SSD install Short must use authentic hardware pictures; ours are the only clean source (Wikimedia is blocked here; product/press photos aren't ours to use). It's our first "proof demo" Short: every card is one of your photos | Console OFF and unplugged, well lit, vertical photos, no serial-number sticker, receipt, face or room details in frame. Name them exactly: ps5-spacer.jpg (open expansion slot: spacer + screw visible), ps5-unplugged.jpg (console off, cables out), ps5-cover-off.jpg (cover off, slot cover + its screw), ps5-spacer-moved.jpg (spacer in the hole for your SSD's length), ps5-ssd-in.jpg (SSD with heatsink tilted in or screwed down), ps5-format-screen.jpg (TV showing the formatting guide at first power-on; if the SSD was already installed, a photo of Settings → Storage instead and we re-source that step). Follow PlayStation's own steps for your model and never power on with the cover off. Drop them in the Drive "Gameplay Drop Zone" and tell the main chat "done: 23" + the model group on the back sticker (CFI-1xxx or CFI-2xxx/7xxx). Script, claims (12 official quotes verified) and format are ready: episodes/gta6-ps5-ssd-install.json | 15 min |
| 27 | **Turn on the YouTube Reporting API (free, Dec 23 GitHub scan)** | Gives impressions and click-through per Short for both channels every day (how often YouTube shows each Short and how often people tap), which the Analytics API we use today doesn't give per video. Without it reach stays 'not available yet', never 0 | 1) https://console.cloud.google.com → pick the project of the Google app you published on Nov 22 (the one that uploads our videos) → **APIs & Services → Library** → search **YouTube Reporting API** → **Enable**. Nothing else: no new key, no billing, the sign-in we already have covers it. 2) Tell the main chat "done: 27": it runs `python -m studio.reach setup` (one report job per channel, Spanish through the Spanish-channel guard) and from then on `python -m studio.reach fetch` in the 1:05 PM report. YouTube makes the first daily report some time after the job exists; until then it says 'not available yet' | 2 min |
| 29 | **GitHub safety settings in one sitting (free; Dec 23, extended Dec 27 to both repositories)** | Stops a force-push or deletion of `main` by any tool or chat by mistake, keeps your sign-in and email safe, and tells us about vulnerable packages early. Our releases use normal pushes, so nothing else changes | **1) Rule on both repositories** (vice-replay-studio, then the same on vicereplay-site): GitHub → the repository → **Settings → Rules → Rulesets → New ruleset → New branch ruleset** → name "protect main", Enforcement **Active**, Target branches **Include default branch**, tick only **Restrict deletions** and **Block force pushes** → Create. Leave "Require a pull request" and "Require status checks" off: they would stop our releases and the backup publisher. (If you ever approve #18, the history rewrite needs this paused for that one push.) **2) Email privacy**: https://github.com/settings/emails → tick **Keep my email addresses private** and **Block command line pushes that expose my email**. **3) Sign-in check**: https://github.com/settings/security → two-factor authentication is **on** and you have the recovery codes saved somewhere safe. **4) Package alerts**: vice-replay-studio → **Settings → Advanced Security** → enable **Dependabot alerts** only (not security updates or version updates: packages change only through our tested lock file). Then tell the main chat "done: 29": it reads the two rules back | 8 min |
| 30 | **Private check list for our safety scan (one time, Dec 27)** | Before every save our scan can also look for your exact private numbers (account or offer numbers without a label next to them); the list lives only in private settings, never in the repository or in chat | 1) claude.ai/code → environment menu → edit your **personal** environment → **Environment variables** → add `VR_PRIVATE_DENYLIST_VALUES` = the numbers separated by commas → Save (new sessions use it). 2) GitHub → vice-replay-studio → **Settings → Environments → publishing → Add environment secret** → same name, same value. Only identifiers of 7 or more characters (a shorter one could match harmless text and stop a daily save); never passwords, keys or tokens. Keep the master copy in your private Drive record. Tell the main chat "done: 30" without the values: it checks that the scan reports the number of entries | 5 min |
| 26 | **Backup publisher keys (one time, Dec 22; you said "Do what you think best")**: DONE and VERIFIED Dec 22 9:10 PM ET (backup-keycheck run 51225353936 green: repository variable on, 4 keys work for both channels; issue #10 closed). Daily automatic check keeps it verified |
| 24 | ~~Free Gemini API key for the audio director test~~ **DONE (owner Dec 7-8): Gemini API connectivity and secure Keychain retrieval work on Maintenance's machine** | Gemini runs there (the 64-sample EN/ES calibration). That is a session on the owner's Mac; the cloud ops worker confirmed Dec 8 it has no Gemini access; this container still has no key and doesn't need one. Nothing for the owner to do | - | - |

## D. Decisions (reply with one line)

| # | Decision | Context |
|---|---|---|
| 16 | ~~"retitle trivia"~~ **DONE Dec 23 ~9:42 PM ET (owner "APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL", decision approve-helpful-changes-dec23), read back** | kSufP4pt08I is now "GTA 6 Trivia: 50 Facts (Quiz)" (was "...50 Facts, Leaks & Spoilers (Quiz)"): only the words "Leaks & Spoilers" removed. The suggested "50 Questions" was NOT used: the video has 20 questions plus bonus questions and 50 facts (its chapter list: "Intro: 50 facts, 20 questions"). Description, tags, category and languages unchanged (read back); logged in content/learn/title-changes.jsonl (`python -m studio.title_swap --video ...`). Thumbnail replaced Dec 24 12:15 AM ET (thumbnails.set SUCCESS, content/learn/thumbnail-ops.jsonl): now "GTA 6 QUIZ / 20 QUESTIONS / HOW MANY DO YOU GET?" on our own Vice set, no SPOILERS / LEAKS. Nothing left for you here |
| 17 | ~~"actualiza el canal"~~ **DONE Dec 23 9:39-9:41 PM ET (same approval), read back** | Spanish channel: new description (what the channel answers: dónde está / cómo se hace / secretos; "Shorts nuevos casi todos los días"; same 3 counted site links; English channel; "no afiliado a Rockstar Games" line) and trailer for non-subscribers fLmdQepmNpw -> _JbXp_B8p1g "GTA 6: dónde comprar ROPA" (most views at matched age: 280 in its first 7 days vs next best 149). English description: stale "52 spots" -> the site's current count. Logged in content/learn/channel-branding.json "history"; details docs/CHANNEL-PAGE-PROPOSAL.md. Nothing for you to do |
| 18 | Repository history cleanup | The Nov 29 confidentiality incident: approve the tested history rewrite + force-push, or leave it (details only in your private Drive record) |
| 19 | Where the two tracker demo videos go + the map-directory submission | From the Nov 29 acquisition plan (docs/ACQUISITION-PLAN-2026-11-29.md section 3): decide whether the EN/ES tracker demo clips go on Instagram/TikTok, and whether to file the map-directory listing (draft in your private Drive record). Nothing is posted or submitted for you |
| 20 | Impact login alert (security) | Impact emailed an "unusual login" alert for Nov 30, 7:51 PM ET (Fort Lauderdale, Mac desktop). Reply "it was me", or, if it wasn't, change your Impact password and sign out other sessions yourself. Location alone proves nothing either way. Details are in your private Drive record (Security log); no link in the email was opened. |
| 22 | ~~"storage video public"~~ **DONE Dec 7 ~4:05 PM ET (owner), verified** | VERIFIED Dec 7 4:06 PM ET (YouTube Data API, our English channel): MIvka1jBpJ0 "GTA 6 Not Enough Space? Free Fixes + the Right SSD Upgrade" is PUBLIC; description read back (dated correction first, PlayStation 'at least 212 GB' source, storage-guide link + affiliate disclosure, no Amazon links); our comment now starts with the same correction (studio.comments correct, read back). Related video: Wl6K3f5FtVU (NOT ENOUGH SPACE) and Z8jQK8nZ1cQ (PS5 vs PS5 Pro) OWNER-REPORTED (the API has no field for a Short's Related video and youtube.com is refused from the cloud, so evidence comes later from the long video's RELATED_VIDEO traffic detail); the optional wrong-SSD Short yqlYG-kIQgI: UNKNOWN, recorded separately (tell the main chat "wrong-SSD linked: yes/no" if you know). Activation time = your report (YouTube doesn't expose when a private video went public). Readouts started: content/learn/guide-launches.json batch hardware-bridge-en2-2026-12 (storage-guide baseline 0 page views; long-video views, watch time, sources, subscribers via studio.videoroute; money site-wide only, never attributed) at 24 h / 72 h / 7 d in the 1:05 PM report; experiment hardware-bridge-2026-12 arm EN-2 running. Related-video taps are Studio-only: a screenshot of the long video's traffic sources at 7 d helps but is optional |
| 28 | TikTok file storage (Dec 23 GitHub scan) | Old TikTok MP4s live in the history of 3 branches (tiktok-files, upload-lucia, upload-2026-11-17): 280 video files, about 2.2 GB, that every fresh cloud session downloads before it can work. Option A (default): keep as is. Option B: reply "move tiktok files": the TikTok chat's files move to one rolling GitHub release (same files, a download link per video), and after you confirm the TikTok chat works with it, the 3 old branches are deleted (that deletion can't be undone; nothing published is touched) |

Closed Dec 5: #21 helicopter. Owner reply "Do what you think best": booked Sun Dec 20 8:00 AM (first free English slot, nothing displaced) as map spot #28. The series now numbers in airing order: held Shorts no longer keep placeholder numbers unless a later spot is already uploaded, so tonight's "SPOT #14 NEXT" is the Dec 7 jets Short. The website pin now carries the verified dock wording (PC Gamer + VICE).

## Optional

- **Impact read-only API token (optional, 3 min)**: lets the system import Razer/Impact clicks and commissions itself instead of waiting for an export (in Impact, the account's API settings; choose read-only access if Impact offers it; menu names not checked from here). Add it as a network secret for api.impact.com when a session asks (never paste it in chat). Until then Impact earnings show as "not imported", never 0.


- **Search Console index check (optional)**: a read-only Search Console permission for the system would let it check every Sunday which of our guides Google has indexed (URL inspection), instead of you checking by hand (#5). It needs a credential added as a network secret when a session asks (never pasted in chat); skip it if #5 by hand is fine.

- GitHub email privacy: now part 2 of #29 (Dec 27).
- Cloudflare proxy in front of vicereplay.com for security headers (HSTS, CSP): a free DNS change, only if you want it (HTTPS is already enforced).
- Bing Webmaster Tools (docs/BING-WEBMASTER-STEPS.md); Test & Compare on the English tutorial thumbnail; Miami landmark filming (docs/COMPETITOR-AUDIT.md section 5).

- **Razer contract re-check (optional, 3 min, in Impact)**: the Razer links switch themselves off on Jan 4 because the contract was last
  checked on Nov 30. Open the Razer contract in Impact, check it is still active with the same terms and tell the main chat; the
  links come back with the next site build. Doing nothing is fine: the gear pages work without them.
  Dec 28: the owner's Impact screenshot matches the private record (rate range and referral period); still to see: the
  contract marked Active under "View All" (one screenshot is enough), then the date moves.

- **Switch off tools no project uses (optional, 5 min, saves a few percent of every call)**: on claude.ai, Customize. Their lists load in
  every chat and every helper, and this chat never used them: plugins geoai, docker-skills, megapowers, superpowers, ruflo-ai-team,
  watchgoose, cellcog, audiopod, virlo, tubealfred, Abracadabrax and AI avatar; connectors Ample, Gumroad, and the second copies of
  Gmail and Google Drive. Keep anything another of your projects uses. Nothing here breaks if you skip it.

## Waiting, nothing to do

Take-Two licensing reply (sent Nov 29; a follow-up draft around Dec 17, never sent for you) · Newegg eligibility (on hold) ·
SteelSeries (applications closed) · Windsor free trial (data shows "unavailable" if it stops) · HTTPS (verified on Nov 30).

Not owner tasks (automatic): publishing through the gate, comments, Instagram queue, TikTok files, site updates, fact
re-checks, research, playlists.
