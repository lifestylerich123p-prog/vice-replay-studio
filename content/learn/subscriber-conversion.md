# Subscriber conversion (Nov 29, owner "Original content, commercial protection and audience conversion" #3)

Numbers: YouTube Data + Analytics API via `python -m studio.growth` (content/learn/growth-audit.md, Nov 29 13:17 UTC).
"Engaged views" = the Analytics API's engaged views; lifetime views are never used as a stand-in.

## What the data says
- **12 months, YouTube Analytics API (Nov 29):** English Shorts 17,431 engaged views → 22 subscribers gained (1.3 per
  1,000); English long videos 170 engaged views → 1 subscriber (5.9 per 1,000, too small to trust yet); 10 subscribers
  lost. Spanish: 14 engaged views, 0 subscribers.
- **English:** 15 subscribers. In 28 days, views came 75% from the Shorts feed, 9,733 from YouTube search, 109 from
  subscribers' feeds. Median public Short at 7 days: 779 views, 65% viewed, **0.0 subscribers per 1,000 engaged views**.
- **Spanish:** 0 subscribers; 10 of 12 public Shorts have under 6 views (problem code A = never got distribution).
- **Where views came from:** the 3 most-viewed videos are LACY campaign clips (9,650 / 5,331 / 1,858 views; 2+1+0
  subscribers). Their viewers came for the streamer, so they had no reason to follow Vice Replay. (Owner rule: they
  stay public until the pool pays out.)
- **Search viewers get one answer and leave:** "gta 6 shoe store" alone brought 2,324 search views; the shoe-store
  Short has 1,250 views, 107% viewed, **0 subscribers**.
- **The only category above 0** is tutorial (1.6 per 1,000, n=1, preliminary). Location Shorts (n=5): 0.0, although they
  already end with "SPOT #N NEXT: FOLLOW". A generic "next spot" promise doesn't convert.

## Why a viewer would come back (and why they don't yet)
A one-off answer is complete in 15-25 s: nothing tells the viewer there's a set they're halfway through, the channel
page mixes streamer clips, tier lists and news with the map series, and the channel trailer for non-subscribers is a
tier list (jQbv5GPR3dk), a format we no longer make. The reasons that work for guide channels are a **set** (I'm 4 of
10 through), a **next answer to my next question**, and a **tool** (the map) that remembers progress.

## Tests now running or booked (each measured as subscribers per 1,000 engaged views, matched ages, n ≥ 5 per arm)
1. **Connected tutorial set** (`en-howto-connected-set`, Dec 15-18): fast travel → skip time → photo mode → switch
   characters, each ending on the named next answer ("NEXT: SKIP TIME · FOLLOW"), plus a "GTA 6 How To" playlist once 3
   are public. Control: same-week location Shorts.
2. **Short → long tutorial** (`funnel-related-long`): Related video on Shorts points at the long tutorial on the same
   subject (waiting for the owner to set the rows); compare Shorts with and without it.
3. **Spanish-first question series** (`es-first-questions`, from Nov 30): "¿Se pueden comprar casas en GTA 6?", then
   garages; Spanish channel measured on its own.
Already running and not touched: opening experiment (to Dec 6), Spanish title experiment (to Dec 6), planned length
experiment (location Shorts from Dec 7).

## Channel identity (owner decision: public channel changes aren't in the standing approvals)
- **Trailer for non-subscribers:** today a tier list. Proposed: the map secrets long guide (nbxIU7S67c4), which shows
  what the channel is for. (API: brandingSettings.channel.unsubscribedTrailer.)
- **Description:** says "30+ spots" (the map has 52, 40 trackable) and promises tier lists and streamer stories.
  Proposed text:

> GTA 6 answers, pinned on Rockstar's official map: where to find shops, secrets, cars and animals, and how things work
> (cars, money, controls). Every fact checked in 2+ sources; no story spoilers. 🗺️🌴
>
> 🗺️ Free interactive GTA 6 map (52 spots, tracks what you've found): https://vicereplay.com/guides/gta-6-map-leonida-places/
> 🚗 Keep, register and sell cars: https://vicereplay.com/guides/gta-6-stolen-cars-guide/
> 🔥 All guides: https://vicereplay.com/links
>
> A new GTA 6 Map Spot every morning, how-to tutorials every week.
>
> Español: @vicereplayes
>
> Independent fan channel. Not affiliated with Rockstar Games or Take-Two Interactive. Map: Rockstar Games' official
> Leonida map.

**Applied Nov 29 ~13:54 UTC** (owner: "update channel page"): trailer nbxIU7S67c4 + the description above, read back from
the API. Measured as experiment `en-channel-page` (before/after, 14 days each).
