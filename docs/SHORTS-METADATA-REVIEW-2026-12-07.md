# Shorts metadata review: every future Short (Dec 7, 2026)

**Owner request:** Dec 7, "Successful release and growth phase", Phase 2: "Review the title, description, keywords,
hashtags, thumbnail frame and relevant website destination for every future Short", and "Investigate supported
clickable pathways between YouTube Shorts and the website."

**Scope:** every Short booked from Dec 7, 12:39 PM ET.
- **English:** 27 Shorts, Dec 7-22. Three are already scheduled on YouTube.
- **Spanish:** 26 Shorts, Dec 7-22. Three are already scheduled on YouTube.

**Sources read:** the episode records, `approved_queue.json` and the upload registries.

**Rules applied:**
- `CLAUDE.md`;
- the owner's Nov 28 title rules;
- `title-change-evidence`;
- counts from `site/map-pins.json`;
- the `affiliate-scan-gate`.

**Changes made:**
- **Scheduled uploads:** not changed.
- **Spanish fixes:** handed to the Spanish director. Spanish metadata is its job.
- **English record gaps:** went to the same worklist.

## What "thumbnail frame" means for our Shorts
- YouTube doesn't take a custom thumbnail for a Short through the API. The image people see is a frame of the video,
  so the first frame is our thumbnail.
- The record for it is `first_frame` + `hook_type` on each episode (owner Phase 6-7).
- 11 English Shorts and several Spanish ones don't have that record yet.

## English (27 Shorts): clean, with three record gaps
- **Titles**
  - All 27 mention "GTA 6", none is over 60 characters, and every map/how-to title opens with its search phrase.
  - **Early helicopter (Dec 20):** "Where to Find a Helicopter Early in GTA 6" is the exception. It's a natural search
    question, which the owner's Nov 28 rule allows, so it is **unchanged**.
  - **Hashtags:** every title ends with `#GTA6 #Shorts`. There is no rule against it and no evidence for or against it,
    so nothing changes (title-change-evidence).
  - **Repetition:** three titles open with "GTA 6 how to": bank vault (Dec 9), skip time (Dec 16) and switch characters
    (Dec 18). They're spread across 10 days. Future how-to titles should vary their opening.
- **Descriptions**
  - **Military base (tonight, scheduled):** no "Sources:" line in the local text. The episode keeps 4 sources and its
    claims ledger, and it passed the gate. It is scheduled, so it is unchanged.
  - **Early helicopter (Dec 20):** also no "Sources:" line in the local text. The episode keeps 2 direct-read sources.
  - **Gift and storage experiments** (Xbox storage, PlayStation Portal, digital gift): the description doesn't open with
    "GTA 6". That's acceptable for commercial experiments.
- **First frame and hook records:** missing on 11 unuploaded English Shorts, Dec 9-17. They're now a `METADATA_ONLY`
  item in `content/learn/semantic-fixes.json`, to be filled from the real `check.jpg` before each upload, never from
  the script.
- **Website destination**
  - 18 Shorts point to their map pin (`#anchor`) or their guide.
  - Five tutorials have no matching guide: Focus, bank vault, fast travel, skip time and switch characters. They point
    nowhere, which is correct; we never link an unrelated page.
  - The three commercial experiments have relevant pages (`/guides/gta-6-xbox-storage-size/`,
    `/guides/gta-6-gift-guide/`). Those pages carry affiliate links, so any link to them needs the disclosure line
    (owner Dec 6), and Shorts description links aren't clickable anyway. **No change.**

## Spanish (26 Shorts): 13 title fixes handed to the Spanish director
- **1 scheduled Short with an unsupported claim:** `gta6-interactive-map-howto`, Dec 8, 12:30 PM, KYdaOJ_yEQA.
  - **The problem:** the title says "con **todos** los lugares", but the map has 52 verified places. The description
    already says "más de 50 lugares", which is correct.
  - **Suggested title:** "Mapa interactivo de GTA 6: más de 50 lugares 🗺️ #GTA6".
  - **Fix by:** Dec 8 before noon. If it can't be done safely, it stays and is reported.
- **12 unuploaded Shorts (Dec 9-22) with the old style:** a CAPS word, two hashtags, or both.
  - **Why they change:** the `es-title-natural` experiment window ran Nov 30-Dec 6. These slots fall outside it, so they
    follow the owner's Nov 28 default: a natural Latin American search phrase that mentions GTA 6, no CAPS word, at most
    one hashtag. They are not counted as experiment arms.
  - **How:** each item has the current title and a suggested starting point, for example "Dónde vender carros robados en
    GTA 6 🚗 #GTA6". The director writes the final Spanish title and runs the gate again.
  - **Not changed:** narration, video and slot.
- **Claim wording:**
  - The Skunk Ape title "el PIE GRANDE **existe**" claims more than it needs to.
  - "y es a propósito" (no Spanish dub) stays only if the claims ledger has it from a direct read.
- **False positives (not issues):**
  - "English in ES description": the words were source names ("The Click") and URL slugs.
  - "Not rendered": the render files aren't in this container. The gate checks the real files at upload.
- **Descriptions:** native Spanish, and they link `/es/` pages.

## Clickable pathways from a Short to the website
- **Not clickable:** links in Shorts descriptions and in comments on Shorts (YouTube, since Aug 31, 2023). We don't
  rely on them.
  - Our `/v/` paths in descriptions stay, because they're counted when someone types or copies them.
  - Spoken and on-screen typed paths (`/map`, `/mapa`) work the same way.

**Supported and clickable:**
1. **Related video on each Short** (Studio only; the API can't set it).
   - It links the Short to another public or unlisted video. A long video's description links are clickable.
   - The checklist is `content/learn/related-videos.md`: 16 English and 9 Spanish rows, all NEW.
   - Five rows point to the long guides: map secrets `nbxIU7S67c4` → the map guide; ATM `n78uk6y2gKE` → the ATM guide.
   - It is already the measured experiment `funnel-related-long` (experiments.json): /v/ arrivals at 24 h/72 h/7 d
     against before. It is waiting only for the owner (OWNER-TODO #4, about a minute per row).
2. **Channel profile links:** clickable on the channel page and under the channel name. Still an owner step in
   Studio (OWNER-TODO #7, 3 min): English → `/v/channel-map/`, Spanish → `/es/`.
3. **Long videos:** description links are clickable. External links in cards and end screens need YPP, which is on hold
   under the licensing rule.

**Recommendation:**
- **Do the Related-video rows and the channel links** (OWNER-TODO #4 and #7), top rows first. They are the only clickable route from a Short that YouTube supports
  today.
- **Spanish Shorts:** 9 rows, all NEW, and every one points to another Short. The Spanish long tutorial (progress
  tracker, uploaded Nov 30) isn't in their subject clusters, so `studio.related` doesn't suggest it.
- **No new tooling or analytics.**
