# Capture + transfer guide: PS5 / PS5 Pro / Xbox Series X|S → Google Drive (Nov 30, 2026)

Read-only research for the gameplay test session (`rights/gameplay-test-session.md`). Goal: the owner records
~20-30 short clips in one 60-90 min session (game audio only, radio/music OFF, no voice), and the **original files**
reach the Google Drive drop folder that `python -m studio.gameplay` pulls from, named by test id
(`T3-garage-capacity.mp4`). Free tools only, no subscriptions.

**Evidence labels**
- **[OFFICIAL]**: read today on the page linked (playstation.com / xbox.com).
- **[UNVERIFIED (search summary)]**: from web-search summaries or third-party guides, NOT from an official page we read.
  Xbox's step-by-step help (support.xbox.com) and Xbox Wire (news.xbox.com) could not be read (see "What we couldn't
  verify"), and Google's help site (support.google.com) is not an allowed host, so **every Xbox menu path and every
  Google Drive step below is unverified**. Do a 1-clip dry run before the real session.
- **[OUR SYSTEM]**: from this repo's code.

---

## 0. What our side accepts [OUR SYSTEM]
- `studio/gameplay.py` pulls `.mp4 .mov .mkv .webm .m4v` (and `.png/.jpg`) from the Drive folder linked in
  `content/owner.md`, including subfolders up to 3 levels. The folder must be shared **"Anyone with the link"**
  (the downloader refuses when Drive returns a web page).
- `studio/footage_intake.py` reads the test id (T1-T7, B1-B7, C1-C7) from the **file name** (`T3-garage-capacity.mp4`,
  `T3-garage-capacity-2.mp4` also works) **or from a folder name** (`T3 garage/clip.webm`). The original is never
  re-encoded or renamed.
- So **WebM and MP4 both work**; renaming each file is optional if clips are dropped into a per-test subfolder.

---

## 1. PS5 and PS5 Pro

### 1a. Recording (Create button)
Source: [Capture gameplay and screenshots on PS5](https://www.playstation.com/en-us/support/games/capture-ps5-gameplay-screenshots/) [OFFICIAL]
- **Create button → create menu** with: Take Screenshot, **Start New Recording** (stop with Create → **Stop
  Recording**; "You can record up to 1 hour of gameplay"), **Save Recent Gameplay** ("anywhere from the last 15
  seconds up to 1 hour").
- "Some content can't be captured. Some scenes are blocked and won't be included in your video clips." Check each
  clip right after recording.
- **Capture Options** in the create menu: change format and resolution; include mic / voice chat audio or not;
  "If you have a compatible display, you can also enable 4K recording."
- **Settings > Captures and Broadcasts > Captures**:
  - *Shortcuts for Create Button*: Standard / Easy Screenshots / Easy Video Clips.
  - *Video Clip Format*: "Change the file type and resolution for when you record a video clip."
  - *Audio sharing*: "Select Video Clip format and then select whether to include your microphone or voice chat
    audio." → **turn both OFF** for our footage.
- PS5 Pro: 8K is screenshots only (8K game + 8K screen + Settings > Captures and Broadcasts > Captures > 8K Resolution
  Screenshot); "Screenshots uploaded to Cloud Media Gallery will be uploaded at a lower resolution." Not relevant to
  video.
- PS5 Pro at 8K output: "If you start Share Screen, Share Play, broadcasting, or Remote Play during 8K video output,
  gameplay recording stops." [OFFICIAL: [Change PS5 console resolution](https://www.playstation.com/en-us/support/hardware/ps5-4k-resolution-guide/)]
  → don't use Remote Play / Share Screen while recording.
- Default double-tap of Create saves the last 30 s; the saved length can be changed in Settings > Captures and
  Broadcasts > Shortcuts for Create Button ("15 seconds, 3, 5, 15 or 30 minutes, or 1 hour" as the page words it).
  [OFFICIAL editorial: [The PlayStation guide to sharing](https://www.playstation.com/en-us/editorial/the-playstation-guide-to-sharing/)]
- **WebM vs MP4**: official pages only say you can change "the file type". The labels "WebM = most efficient, MP4 =
  most compatible", "1080p default, up to 60 fps", and the resolution list are **[UNVERIFIED (search summary of a
  2020 PlayStation Blog post; blog.playstation.com not read)]**. The PS5's own playback list shows the two codecs:
  MP4 = H.264 + AAC, WEBM = VP9 + Opus, max 3840x2160
  [OFFICIAL: [Play video from USB drives](https://www.playstation.com/en-us/support/hardware/play-video-music-discs-usb-drives/)].
  **Pick MP4** (our pipeline takes both; MP4 is the safer bet for phone/Drive previews: unverified).
- Exact toggle names inside Video Clip Format (e.g. "Include Your Microphone Audio", "Include Party Audio") are
  [UNVERIFIED]; the official page only says mic / voice chat audio can be included or not.

### 1b. PS App "Captures" (auto-upload to phone)
Source: [How to access PS5 game captures on PS App](https://www.playstation.com/en-us/support/games/ps5-game-captures-ps-app/) [OFFICIAL]
- Setup: PS5 linked to PS App; PS5 **left in rest mode** with **Stay Connected to the Internet** on.
  PS App → **Library → Captures → Enable**. On the PS5: **Settings > Captures and Broadcasts > Captures → Auto-Upload ON**
  (or accept the pop-up in Media Gallery).
- **Limits**: only "gameplay videos under 3 minutes long that are non-4K" / "up to 1920x1080 in resolution and up to
  3 minutes in duration… Video clips saved in a higher resolution will not be uploaded." Trophy and Activity
  auto-captures aren't uploaded. Only captures made **after** enabling.
- **Retention**: available in PS App **for 14 days** after creation; stored on SIE servers; **no PS Plus needed**.
  Deleting on the console does not delete the app copy.
- **Manual upload**: Media Gallery → highlight capture → options button → **Upload to PlayStation App**.
- **To the phone**: PS App → Library → Captures → open a capture → **Download** (saves to the device).
- **Audio**: "video clips include audio from your microphone or from party voice chat, if enabled" → keep both off.
- **Quality**: the page does not say whether the downloaded file is the original or a re-encode → **[UNVERIFIED]**.
  Treat PS App as the convenient path, USB as the "guaranteed original" path.
- **Our test list clash**: T3 is "about 2-4 min" → over the 3-minute cap. On the PS App path, stop and restart the
  recording before 3:00 (`T3-garage-capacity-1`, `-2`).

### 1c. Copy to a USB drive (Media Gallery)
Sources: [View screenshots and video clips on PS5](https://www.playstation.com/en-us/support/games/ps5-media-gallery-view-screenshots/),
[Manage PS5 storage](https://www.playstation.com/en-us/support/hardware/ps5-manage-storage-space/),
[Play video from USB drives](https://www.playstation.com/en-us/support/hardware/play-video-music-discs-usb-drives/) [OFFICIAL]
- Drive format: "a commercially available USB drive that's formatted to FAT or exFAT (but **not as USB extended
  storage**)"; "Make sure the USB drive is formatted with either the exFAT or FAT32 file system."
- Copy: games home → **Media Gallery** → select a capture → **… More > Copy to USB Drive**. **Select Multiple**
  "Apply the same action to multiple captures" (ticking many clips and copying them in one go is how third-party
  guides describe it: the multi-copy wording itself is [UNVERIFIED]).
- One-way: "You can only copy screenshots and video clips to a USB drive. Media can't be copied from the USB drive to
  your console storage."
- **Rename on the console**: Media Gallery → capture → More → **Information**: "You can rename the capture from here."
  [OFFICIAL]. Whether that name becomes the file name on the USB drive is [UNVERIFIED]: test with 1 clip.
- Folder layout on the drive (reported as `PS5/CREATE/…`) and the default file names are [UNVERIFIED (search summary)].
- FAT32 can't hold a single file over 4 GB (general file-system fact, not on a Sony page) → **use exFAT** so a long 4K
  recording never fails.
- No expiry on console storage is stated on the pages read; clips stay until deleted.

### 1d. From phone / USB / PC to Google Drive  [ALL UNVERIFIED (search summary): support.google.com not readable here]
- **Computer (fewest steps for 20-30 files)**: plug in the USB drive → rename files → drive.google.com → open the drop
  folder → drag the files (or a whole folder) in, or **New → File upload / Folder upload**.
- **Phone, Drive app**: **+ (New) → Upload** → pick the videos (multi-select) → choose the folder. Google's iPhone help
  reportedly lets you change the **file name on the upload screen** before tapping Upload; on Android, rename after
  upload (⋮ → Rename). Android has a "Transfer files only over Wi-Fi" setting.
- **Storage**: a free Google account has **15 GB shared across Drive, Gmail and Photos**; a file counts against the
  **uploader's** quota, even inside someone else's shared folder. If the player isn't the folder owner, they need edit
  access to the folder and enough free space. Check the size of one clip × 25 before the session.

---

## 2. Xbox Series X|S  [EVERY STEP UNVERIFIED (search summary) unless marked OFFICIAL]
Official, read: the controller has a **dedicated Share button** ("capture a screenshot and video clip by tapping or
holding the dedicated share button") [OFFICIAL: [Xbox getting started](https://www.xbox.com/en-US/consoles/getting-started)];
the **Xbox mobile app** shows "your game captures all in one place" and shares them to other apps
[OFFICIAL: [Xbox app on mobile](https://www.xbox.com/en-US/apps/xbox-app-on-mobile)]. Nothing else was readable.

- **Win+G is the Windows PC Game Bar shortcut, not the console.** `rights/gameplay-test-session.md` step 3 says
  "Xbox: Win+G / capture": on the console use the **Share button** / guide instead (worth correcting in that file).
- **Settings**: Settings → Preferences → **Capture & share**: Allow game captures, game clip resolution (720p / 1080p
  SDR / 4K / 4K HDR), "Record what happened" length, **Capture location** (internal / external drive), **Automatically
  upload** (to the Xbox network), Share button mapping.
- **Recording**: Share button press = screenshot, hold = clip of what just happened (defaults; remappable). Longer
  takes: Xbox button → **Capture & share → Start recording**; stop the same way.
- **Length limits** (sources conflict): reportedly up to ~10 min to internal storage and up to 1 hour to external
  storage, depending on resolution and free space; **4K HDR clips to internal storage max ~30 s**, and some games are
  locked to 4K HDR capture (turning off HDR10 allows longer clips). → For our 1-4 min tests: **1080p SDR**, or capture
  to an external drive.
- **Cloud**: captures uploaded to the Xbox network **are deleted after 90 days** (Xbox Wire, Sept 2023).
  Captures saved to an external drive can't be uploaded to the Xbox network from the console, but can go to OneDrive.
- **Mobile app**: Xbox app → Library → **Captures** → open clip → save/download to the phone. Only clips already
  uploaded to the Xbox network appear.
- **OneDrive**: console **Captures** app (My games & apps → See all → Apps → Captures): select captures → **Upload to
  OneDrive** or **Copy to external storage**; an option to back up future captures to OneDrive automatically exists.
  OneDrive's free tier is small (5 GB, general knowledge, unverified): 25 clips may not fit.
- **USB**: guides say an **NTFS**-formatted USB 3.0 drive; Captures app → select → **Copy to external storage**; or set
  Capture location to the external drive so clips land there directly.
- Then to Google Drive exactly as in 1d (PC: drag into drive.google.com; phone: Drive app → + → Upload).
- **Audio**: whether Xbox clips can include mic/party chat and where that toggle is: [UNVERIFIED]. Leave any party
  and mute the headset mic.

---

## 3. Recommended single workflow (20-30 short clips, one 60-90 min session)

**Choice: record each test as its own recording → batch-copy to a USB stick (exFAT on PS5) → rename on a computer →
drag into the Drive drop folder.** It keeps the original files, has no 3-min / 1080p / 14-day limits, copies all clips
in one pass, and renaming 25 files on a PC takes ~2 min. **Fallback without a computer (PS5)**: PS App auto-upload at
1080p, every clip under 3:00, then Drive app; more taps per clip and original quality not confirmed.

**Naming without effort**: keep the one-line notes per test in order (the checklist already asks for this). After
copying, sort the files by time and rename in that order (`T1-property-app.mp4`, `T2-garage-prices.mp4`,
`T3-garage-capacity-1.mp4`…). Alternative: make Drive subfolders `T1`, `T2`… and drop files in unrenamed: the intake
reads the test id from the folder name [OUR SYSTEM].

### PS5 / PS5 Pro (6-8 steps)
1. **Settings > Captures and Broadcasts > Captures > Video Clip Format**: file type **MP4**, resolution **2160p** if the
   TV is 4K, else 1080p; **mic audio OFF, voice chat audio OFF**.
   [OFFICIAL](https://www.playstation.com/en-us/support/games/capture-ps5-gameplay-screenshots/) (MP4 label/resolution
   list: unverified)
2. **PS button → control center → Notifications → Do Not Disturb ON** (lasts until you turn it off, log out or
   restart). Optional permanent: **Settings > Notifications** → per type, turn pop-ups off "while you're playing
   games". Leave any party. [OFFICIAL](https://www.playstation.com/en-us/support/account/manage-notifications-ps5/)
3. In GTA 6: radio and music volume to 0, story mode, HUD on (game menu names: unverified, no Rockstar page read).
4. Per test: **Create → Start New Recording** → do the test → **Create → Stop Recording** (max 1 h each). Glance at the
   clip (blocked scenes are left out). [OFFICIAL](https://www.playstation.com/en-us/support/games/capture-ps5-gameplay-screenshots/)
5. After the session: plug in an **exFAT** USB stick → **Media Gallery → Select Multiple** → tick the session's clips
   → **Copy to USB Drive** (single clip: **… More > Copy to USB Drive**).
   [OFFICIAL](https://www.playstation.com/en-us/support/games/ps5-media-gallery-view-screenshots/) +
   [exFAT/FAT32](https://www.playstation.com/en-us/support/hardware/ps5-manage-storage-space/)
6. On a computer: open the stick, sort by time, rename each file with its test id (keep `.mp4`). (Unverified: folder
   layout on the stick.)
7. **drive.google.com** → open the drop folder → drag the files in → wait until every upload finishes; check the count
   and that sizes match the stick. (Google steps unverified here.)
8. Tell the main chat; it runs `python -m studio.gameplay && python -m studio.footage_intake`. Delete clips from the
   console only after the intake confirms them.
   *No computer?* Steps 5-7 become: Auto-Upload ON + PS App Library → Captures → Enable
   ([OFFICIAL](https://www.playstation.com/en-us/support/games/ps5-game-captures-ps-app/)), 1080p clips < 3:00, PS5 in
   rest mode with Stay Connected to the Internet, PS App → Captures → Download each within 14 days → Drive app → + →
   Upload (rename on the upload screen on iPhone / ⋮ → Rename on Android).

### Xbox Series X|S (6-8 steps; all unverified except the Share button and mobile app's existence)
1. Format a USB drive on a PC as **NTFS** and plug it in (unverified).
2. **Settings → Preferences → Capture & share**: game clip resolution **1080p SDR** (4K HDR clips stop at ~30 s on
   internal storage), **Capture location = external drive**, Automatically upload OFF (not needed on this path).
3. **Settings → Preferences → Notifications**: turn off pop-ups (Xbox help reportedly warns that on-screen
   notifications can end up in clips). Leave any party, mute the mic.
4. In GTA 6: radio/music volume 0 (unverified).
5. Per test: **Xbox button → Capture & share → Start recording** → test → stop the same way. (Share button on the
   controller = quick screenshot / recent clip: [OFFICIAL](https://www.xbox.com/en-US/consoles/getting-started).)
6. Plug the drive into a computer → rename by test id → **drive.google.com** → drag into the drop folder.
   (If clips went to internal storage instead: Captures app → select → **Copy to external storage**.)
7. Main chat runs the pull + intake; delete from the Xbox only after it confirms.
   *No computer?* Captures → **Upload** to the Xbox network → Xbox mobile app → Captures → save to phone
   ([app exists, OFFICIAL](https://www.xbox.com/en-US/apps/xbox-app-on-mobile); steps unverified) → Drive app → Upload.
   Xbox network copies are deleted after 90 days.

---

## 4. Privacy / safety
- **No voices**: mic and voice-chat audio off in capture settings (PS5 OFFICIAL above), leave parties, mute the mic.
  The PS App FAQ confirms clips carry mic/party audio "if enabled".
- **Notifications**: PS5 Do Not Disturb for the session (OFFICIAL). Whether PS5 pop-ups appear in recorded clips isn't
  stated on any page we read; Xbox reportedly can capture them. Turn them off on both and scrub each clip.
- **Names on screen**: stay in story mode; don't record online lobbies, friends lists, messages, the console home
  screen or sign-in screens that show the PSN ID / gamertag or Rockstar account. Start recording only once in-game.
  PlayStation's own advice: never show "anything that could identify you or where you live" and don't share anyone
  else's "voice, real name or PSN name" without permission.
  [OFFICIAL editorial](https://www.playstation.com/en-us/editorial/the-playstation-guide-to-sharing/)
- **Game version note**: write it down, don't film a settings page that also shows the account name.
- **Don't share from the console** (Share → party/social): our channel rules say only the main chat posts.
- **Story rules** (CLAUDE.md): no cutscenes, endings or big story moments in what you record.

---

## 5. What we couldn't verify
- **All Xbox menu paths and limits**: support.xbox.com loads its article text from content.support.xboxlive.com (not an
  allowed host, not worked around); news.xbox.com returned **403 (Cloudflare block)**; www.xbox.com has only marketing
  text. Clip-length table, NTFS requirement, OneDrive steps, mobile-app download steps and the 90-day rule are search
  summaries.
- **All Google Drive steps and storage limits**: support.google.com is not an allowed host here.
- PS5: WebM vs MP4 labels and the resolution list (2020 PlayStation Blog, not read); exact audio toggle names; whether
  PS App downloads are the original file; whether multi-select includes Copy to USB Drive; USB folder layout and file
  names; whether a console rename carries over to the USB file name; whether notification pop-ups get recorded;
  whether GTA 6 blocks capture in specific scenes.
- GTA 6 in-game audio menu names (no Rockstar page read).
- File sizes per minute (not stated officially): measure the first clip.

## Sources read today (Nov 30, 2026)
| Page | Result |
|---|---|
| https://www.playstation.com/en-us/support/games/capture-ps5-gameplay-screenshots/ | 200, read |
| https://www.playstation.com/en-us/support/games/ps5-game-captures-ps-app/ | 200, read |
| https://www.playstation.com/en-us/support/games/ps5-media-gallery-view-screenshots/ | 200, read |
| https://www.playstation.com/en-us/support/games/ps5-edit-share-screenshots-clips/ | 200, read |
| https://www.playstation.com/en-us/support/hardware/play-video-music-discs-usb-drives/ | 200, read |
| https://www.playstation.com/en-us/support/hardware/ps5-manage-storage-space/ | 200, read |
| https://www.playstation.com/en-us/support/hardware/ps5-4k-resolution-guide/ | 200, read |
| https://www.playstation.com/en-us/support/account/manage-notifications-ps5/ | 200, read |
| https://www.playstation.com/en-us/editorial/the-playstation-guide-to-sharing/ | 200, read |
| en-gb versions of the capture + PS App pages | 200, same text as en-us |
| https://www.xbox.com/en-US/consoles/getting-started | 200, read (marketing level) |
| https://www.xbox.com/en-US/apps/xbox-app-on-mobile | 200, read (marketing level) |
| https://support.xbox.com/en-US/help/friends-social-activity/share-socialize/capture-game-clips-and-screenshots | JS shell, no text |
| https://news.xbox.com/en-us/2023/09/27/bonus-xbox-update-for-september/ | 403 Cloudflare |
