# Can we use GTA 6 footage? (researched Nov 18, 2026)

**Short answer: yes, the owner's own gameplay can be used, with care.** It's how thousands of GTA channels work.

1. **Rockstar's policy** ("Policy on posting copyrighted Rockstar Games material", support.rockstargames.com, last
   updated Jan 10, 2025; no GTA 6-specific policy as of launch) lets fans post in-game footage for occasional,
   non-commercial use and doesn't object as long as plot isn't intentionally spoiled. Monetized videos are not
   explicitly licensed: big monetized GTA channels have been tolerated for 10+ years, but Take-Two "reserves the right"
   to take material down at any time. Our protection: real commentary/transformation in every video (our voice,
   captions, graphics, an angle), which is also what YouTube's "reused content" rule wants for monetization.
2. **Rockstar takes down**: footage from leaked copies (before release), isolated cutscenes, endings / story
   spoilers, and standalone in-game TV or comedy shows. Never post those.
3. **Music**: the policy doesn't cover in-game radio/score. Licensed songs trigger Content ID claims (revenue goes to
   the label, or the video gets blocked in some countries). Record with radio + music OFF; our synthwave is ours.
4. **YouTube ads (Sept 2026 update for GTA 6)**: graphic violence in the **first 7 seconds** limits ads; after 7-15 s
   it's broadly OK; compilations whose focus is gratuitous violence (e.g. NPC killing montages) can be demonetized.
   The machine now keeps every video's opening calm automatically.
5. **Campaign clips** (streamer footage): allowed only because the campaign grants it, per its rules.

Sources: Rockstar policy (support.rockstargames.com/articles/7bNaeoMFTV0iUDGhStTXvz), Dexerto on YouTube's violence
rules (dexerto.com/gta/youtube-updates-gaming-violence-monetization-rules-ahead-of-gta-6-launch-3405945),
openworlddaily.com/guides/gta-6-footage-streaming-policy, bo3.gg GTA 6 content creator rules,
mubert.com/blog/gta-6-dmca-radio-streaming-content-id. Not legal advice; if Take-Two ever sends a notice, stop and ask.

## Rights scope by asset (Nov 29 re-check; owner: "Do not assume the fan policy is a commercial license")

Re-read via search summaries (support.rockstargames.com and support.google.com are blocked from our environment): the
Rockstar policy is still dated Jan 10, 2025; it tolerates **non-commercial** fan use and defines non-commercial as not
making money from the posted material or using it to promote a product or service; it neither permits nor bans
monetized videos; isolated cinematics, spoilers and leaked footage are removed; commercial licensing is case by case
(press coverage names copyright@take2games.com; not verified on the live page). **This is not a legal opinion.**

| Asset | What we do now | Permission we can point to | Status |
|---|---|---|---|
| Owner's own gameplay (commentary over it) | Shorts/long videos, radio off | fan policy tolerance; not a license; monetization tolerated in practice, not granted | OK for non-monetized; **open question once monetized** |
| Official screenshots (press pack, media/official) | backgrounds under our cards, site cards | published by Rockstar for media/fan use; no written commercial terms found | **open question on monetized pages** (site has affiliate links) |
| Official Leonida map (map tiles, pins) | interactive map + map cards | same as screenshots | **open question** (the map is our most-used commercial asset) |
| Trailers / promotional clips | silent short clips only where already approved; the gate blocks non-card footage | fan policy (no whole trailers) | keep minimal |
| Game cinematics | never isolated | policy: isolated cinematics are removed | never |
| Licensed music / in-game radio | never (our synthwave only) | none | never |
| Logos / branding | none; "not affiliated" line everywhere | none | never |
| Affiliate-supported website | uses official screenshots + map | none specific | **open question** |

Nov 29 (second search): the policy also says it "does not apply to" advertisements or digital publishing, and that
licensing requests go to copyright@take2games.com with "a detailed description of the content in question and specific
proposed use". A website with affiliate links using official screenshots/map is therefore outside the fan policy, not
merely "unclear".

**Licensing request: SENT, AWAITING RESPONSE** (record: rights/licensing-requests.json). Sent Nov 29, 2026 by the owner
from the Vice Replay business Gmail to copyright@take2games.com, subject "Licensing inquiry — GTA VI fan guides, videos,
screenshots and interactive map" (owner confirmation; message ID and delivery not inspected here). Response: none yet.
**Permission granted: NO.** Silence is not approval. Follow-up draft for owner review if nothing arrives by about Dec 17
(14 business days). Never send a duplicate request.

**Until a written answer is saved here:** no NEW commercial use of official artwork, screenshots or the Leonida map
(no affiliate links added to pages built on official imagery or the official map; no YPP/monetization application;
no sponsored or paid posts with official assets); existing content is reviewed case by case, not taken down; owner
gameplay is preferred but doesn't settle every licensing question on its own (see the table above).

**Earlier escalation note (owner decision, OWNER-TODO 7d, now done):** whether to email Take-Two for written
clarification on (1) monetized YouTube videos with original commentary over the owner's gameplay, (2) official press
screenshots and the official map on an ad/affiliate-supported fan site. Draft in docs/TAKE-TWO-PERMISSION-DRAFT.md; nothing
is sent without the owner. Until then: no new monetized uses of official images beyond what's live, keep commentary
substantial, keep the "not affiliated" line.

## What the licensing hold affects (audit, Nov 29)
| Item | Uses | Commercial today? | Decision while awaiting Take-Two |
|---|---|---|---|
| 52 booked Shorts (EN + ES) | our cards on official screenshots + the official map; our narration | No: neither channel is in YPP (15 and 0 subscribers), no ads, no sponsorships | **Keep publishing** (existing practice, non-commercial today); nothing new added |
| Website: 24 pages with Amazon links (baseline in rights/licensing-requests.json) | **since Nov 29 evening: their own share/lead cards use our AI illustrations (assets/ai-backgrounds), not Rockstar screenshots** (`shop_bg` in tools/site_guides.py; 20 guide cards rebuilt; /gear/ + /es/equipo/ already used one). Since Nov 29 later run: the 32 related-guide thumbnails on these pages are swapped for the same cards on our own illustrations (og/t/o-<slug>.webp, `plain_thumbs_on_shop_pages`), and the site-wide default share card uses our own illustration; recount: 0 Rockstar-screenshot thumbnails on affiliate pages. Original illustrations are AI-generated on the owner's Everygen plan (rights/provenance.json `ai-backgrounds`): an original picture is not automatically free of other rights questions | Yes (affiliate links) | **Keep as is**, reviewed case by case; no new affiliate pages, no official map next to affiliate links (`studio.sitecheck` errors on either) |
| Interactive map pages (EN/ES) | official Leonida map | No affiliate links on them (checked Nov 29) | keep; affiliate links stay off these pages |
| Monday gift-guide refresh | existing affiliate page (in the baseline) | Yes | allowed as an update; no new official images added to it |
| Vehicle-ownership long-form pilot | official car screenshot thumbnail + cards; owner gameplay later | Not while unmonetized | stays on hold (Dec 4 review + gameplay); **monetizing it waits for Take-Two** |
| YPP / ad revenue application, YouTube Shopping, sponsorships, paid posts | all official-asset content | would be | **BLOCKED until a written answer** (not reachable before Feb 2027 anyway) |
| Instagram / TikTok reposts | same Shorts, no paid promotion | No | continue |
| Owner gameplay captures | gameplay under commentary | not while unmonetized | preferred going forward; still part of the licensing question for monetized use |
