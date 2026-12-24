# Shared AI audio director: pilot (Dec 7, 2026)

Owner directive Dec 7, "Shared AI audio director — autonomous audio and music system"; decision
`audio-director-dec7` in config/decisions.json. The goal is that the owner no longer has to listen to every
finished video. The rule from the directive: test whether the tools can actually evaluate audio before building
another large approval system.

**Status: pilot only. The approval type `automated-audio-review` is defined but NOT active**
(config/audio-director.json `approval_type.active: false`; owner Dec 8: it stays off until the acceptance
requirements below are met). Every result here is an automated assessment and
never a human listen.

## What was built

| Piece | Where | What it does |
|---|---|---|
| Blind test sets | `python -m studio.audiodirector build dev\|holdout` | Takes the soundtrack of already-rendered Shorts (no new renders), keeps the export's SHA-256, plants one known defect per clip and writes the clips under random names. Answers go to a separate `key.json` the reviewer never opens (a test enforces this). |
| Reviewer | `~/.cache/vice-replay/venvs/audio/bin/python -m studio.audiodirector review <set>` | Listens to each clip with local tools only: signal measures (numpy on the FFmpeg decode), Whisper words against the script, a voice print per line, and Meta Audiobox Aesthetics scores. Writes `output/audiolab/<set>/review.json` with models, versions, time and peak RAM. |
| Verdict rules | `studio/audiodirector.py` `decide()` + thresholds in `config/audio-director.json` | PASS / HOLD / FAIL with timestamped findings and evidence. FAIL = any critical finding; HOLD = warnings only (possible mispronunciation). |
| Scoring | `python -m studio.audiodirector score <set>` | Compares verdicts with the hidden answers. Writes `content/learn/audio-validation/<set>.json`: false approvals, false rejections, holds, detection at the right place, type, timestamp error, time per clip, English vs Spanish. |
| Sound-design plan | `python -m studio.audiodirector plan episodes/<slug>.json [--lang es] [--long]` | Read-only plan from what the renderer really does: opening sound, narration timing and pace, music mood, atmosphere, SFX times, ducking, transitions, ending, loudness, checks after render. |
| Music library | `content/learn/music-library.json` | Our music and SFX with identifier, source, licence evidence, platforms, mood, tempo, duration, attribution, Content ID notes, usage. |

The heavy models live in an isolated virtual environment (`~/.cache/vice-replay/venvs/audio`, Python 3.13,
5.9 GB, CPU only) so they can't break the production renderer. `main()` switches to it automatically.

## Test design (blindness)

- **Sources**: the exact exported Shorts listed below, identified by SHA-256 (first 16 hex shown; the full hash is in
  each set's key). English = Kokoro `af_heart`; Spanish = Piper `es_MX-claude-high`. All are our own renders.
- **Dev set** (thresholds are tuned here only): 50 clips = 10 clean + 40 defective (4 sources x 10 defect types),
  20 English + 20 Spanish defective.
- **Held-out set 1** (`holdout`, reviewed once with the v2 freeze): 51 clips = 11 clean + 40 defective, other videos.
- **Held-out set 2** (`holdout2`, reviewed once with the v3 freeze): 56 clips = 16 clean + 40 defective, videos
  neither earlier set used. It exists because set 1 exposed problems; fixing them after looking at set 1 means set 1
  can no longer validate anything.
- No video appears in two sets (a test enforces this).
- **Planted defects** (one per clip, place unknown to the reviewer): clipping (+12 dB hard clip, 1.5 s), noise
  (white noise at -32 dBFS RMS), silence (1 s dropout inside a line), abrupt cut (0.6 s removed mid-word), missing
  word (a content word removed with 10 ms crossfades), music over speech (our theme 4 dB over the narration for 6 s),
  wrong narrator (one line re-voiced with another voice: Kokoro `af_sarah` / Piper `es_MX-ald-medium`),
  mispronunciation (a 6+ letter word garbled and re-synthesised in the same voice), truncated ending (cut 1.2 s
  before the last word ends), sync offset (narration 0.35 s late against the captions).

| Set | Lang | Export | SHA-256 (16) | Use |
|---|---|---|---|---|
| dev | en | gta6-ps5-ssd-wrong-buy-short.mp4 | 74c2de66ababc7d2 | defects |
| dev | en | gta6-keep-stolen-car-short.mp4 | 70301f61723f8264 | defects |
| dev | es | gta6-ps5-ssd-equivocado-es-short-es.mp4 | 5b7b543961106a7c | defects |
| dev | es | gta6-keep-stolen-car-short-es.mp4 | 6b644f0d843b0f85 | defects |
| dev | en | gta6-mod-shops-short.mp4 | d6ed92ee046b95ee | clean |
| dev | en | gta6-ultimate-cars-where-short.mp4 | 910225392f57314e | clean |
| dev | en | gta6-atm-robbery-guide-short.mp4 | 00f9178f0e4ae048 | clean |
| dev | es | gta6-barber-shop-where-short-es.mp4 | 320c9ef8474b8a92 | clean |
| dev | es | gta6-car-dealership-short-es.mp4 | 57dd94fb47c87a6b | clean |
| dev | es | gta6-dinero-del-loro-es-short-es.mp4 | b31ad7ca075b1903 | clean |
| holdout | en | gta6-thrax-location-short.mp4 | 1c85dd614393d60f | defects |
| holdout | en | gta6-ufo-where-short.mp4 | f8b412cf41d2a5c1 | defects |
| holdout | es | gta6-mapa-oficial-es-short-es.mp4 | fe50bdabb15b3f4d | defects |
| holdout | es | gta6-ufo-where-short-es.mp4 | 1bbc076853655028 | defects |
| holdout | en | gta6-focus-how-to-raise-short.mp4 | b3b8910d7145acdd | clean |
| holdout | en | gta6-interactive-map-howto-short.mp4 | 3c9e7cf85de28521 | clean |
| holdout | en | gta6-military-base-jets-short.mp4 | 47f3665a668083a6 | clean |
| holdout | es | gta6-hialeah-balsero-es-short-es.mp4 | 0361b95da64d495d | clean |
| holdout | es | gta6-meditar-lugares-es-short-es.mp4 | 7d4841df0883ec7b | clean |
| holdout | es | gta6-interactive-map-howto-short-es.mp4 | a11758d5728bb999 | clean |
| holdout | es | gta6-military-base-jets-short-es.mp4 | 08a323a0fc07669b | clean |
| holdout2 | en | gta6-sell-cars-where-short.mp4 | 85ad1d35da145325 | defects |
| holdout2 | en | gta6-white-fox-where-short.mp4 | 0e8b1f80de52a336 | defects |
| holdout2 | es | gta6-comprar-casas-es-short-es.mp4 | 8ceefb1a766219df | defects |
| holdout2 | es | gta6-skunk-ape-where-short-es.mp4 | 9c5dfba79e136197 | defects |
| holdout2 | en | gta6-alligators-where-short.mp4 | 276010e0515013f5 | clean |
| holdout2 | en | gta6-bank-vault-how-short.mp4 | f04d4e23b0f97c42 | clean |
| holdout2 | en | gta6-hunting-where-short.mp4 | 6b517520bf0eee0d | clean |
| holdout2 | en | gta6-map-size-scale-short.mp4 | 0fc33c1f276eed21 | clean |
| holdout2 | en | gta6-xbox-storage-know-first-short.mp4 | efcec43edc0a39aa | clean |
| holdout2 | en | gta6-garage-locations-short.mp4 | 7bbd78b56c8f9efc | clean |
| holdout2 | es | gta6-3-lugares-secretos-es-short-es.mp4 | 8a7bfbfb0534d748 | clean |
| holdout2 | es | gta6-con-amigos-es-short-es.mp4 | 62a82e973a4c1990 | clean |
| holdout2 | es | gta6-fuerza-gimnasios-es-short-es.mp4 | a20c7fa2eee23df5 | clean |
| holdout2 | es | gta6-ghost-ship-where-short-es.mp4 | 1e739fae602c9d98 | clean |
| holdout2 | es | gta6-mercado-pulgas-es-short-es.mp4 | 4997a77204627443 | clean |
| holdout2 | es | gta6-white-fox-where-short-es.mp4 | 5e935f58d2759acb | clean |

## Results

Full per-clip results: `content/learn/audio-validation/{dev,holdout,holdout2}.json`. "Technical defects" = all
planted types except mispronunciation (9 types x 4 = 36 per set). A defect "not passed" means the clip got FAIL or
HOLD, so it would never be cleared.

| Set (rules) | Technical defects not passed | Mispronunciation not passed | Clean clips failed | Clean clips held | Defects flagged at the planted place | Timestamp error median / max |
|---|---|---|---|---|---|---|
| dev (v3, tuned here) | 36/36 | 4/4 | 0/10 | 1/10 | 40/40 | 0.18 s / 0.83 s |
| holdout 1 (v2 freeze, once) | 36/36 | 3/4 | **7/11** | 0/11 | 39/40 | 0.29 s / 0.74 s |
| holdout 2 (v3 freeze, once) | 36/36 | **0/4** | 2/16 | 0/16 | 35/40 | 0.19 s / 2.4 s |

What this shows:

- **Technical defects were never cleared on new videos**: 72 of 72 planted clipping, noise, silence, abrupt-cut,
  missing-word, music-over-speech, wrong-narrator, truncated-ending and sync defects across the two held-out sets got
  FAIL. With 0 misses in 72, the true miss rate on defects like these is plausibly under about 4% (rule of three),
  and only for these synthetic kinds and our own renders.
- **Mispronunciation is NOT reliably detected** (holdout 2: 0 of 4). Whisper "hears" the intended word in a garbled
  TTS word (e.g. 'garage' spoken as 'ggarae'), so there is nothing to flag. These were the 4 false approvals in
  holdout 2; holdout 1's single false approval was also a mispronunciation.
- **Clean clips**: the first held-out set rejected 7 of 11 clean clips, which showed the v2 rules didn't generalise.
  The causes were general:
  - Loop Shorts end mid-sentence on purpose ("...because"), and that read as truncation.
  - One Spanish Short uses the approved Viral Adam voice, and it was compared with the Piper voice.
  - "vicereplay dot com / punto com" was worded differently from Whisper's "vicereplay.com".
  - A 1.3 s line was too short for a voice print.

  After those fixes (v3), the fresh second set rejected 2 of 16:
  - A Spanish word Whisper didn't hear ('hasta').
  - A steady 0.28 s caption offset on gta6-garage-locations-short.mp4 (the same pattern appeared on the
    interactive-map Shorts in set 1). That may be a real caption-timing difference in those renders; it is not
    verified.
- **English and Spanish** behaved the same on technical defects. In holdout 2 each language had 2 false approvals,
  all mispronunciations, and 1 false rejection.

Two level bugs were found and fixed during the dev phase before any held-out run (see FFmpeg below).

## Tools: what was tested and what wasn't

| Tool | Status | Finding |
|---|---|---|
| FFmpeg | used | Decoding, level checks. Two level bugs found and fixed during the pilot: `-ac 1` on stereo exports sums the channels (centred narration at -1.5 dBFS read above full scale, i.e. false clipping) and `-ac 2` on mono files lowers them 3 dB (real clipping hidden). The decoder now averages stereo and reads mono as mono; tests cover both. Our exports measure -14.0 LUFS integrated, -1.5 dBTP peak (gta6-keep-stolen-car-short.mp4). |
| faster-whisper `small` (local, MIT) | used | Missing, wrong and late words against the script; timeline steps for cuts. Needed number/unit normalisation ("5,500" is split into two word tokens; "$100" spelled out). Names (Pay 'n' Spray, SATA, Gellhorn) are often misheard on clean clips, so name words are never findings. |
| Resemblyzer (local, Apache-2.0) | used | Voice print per line. Spanish wrong-narrator separation is wide (clean >= 0.81 to the channel voice vs 0.55-0.57); English `af_sarah` vs `af_heart` is close (thin margin). A loud music bed lowers similarity, so narrator findings are skipped where music-over-speech already fails the clip. |
| Meta Audiobox Aesthetics (local, CC-BY-4.0) | used | Four scores (CE enjoyment, CU usefulness, PC complexity, PQ quality) for the whole clip and 4 s windows. PQ separates planted noise (4.9-6.5) from clean clips (7.9-8.1). It did not by itself locate short defects. ~2.7 GB RAM. |
| librosa (local, ISC) | tested | Beat tracking on our theme: 99.4 BPM vs 100 true, median beat 0.604 s vs 0.600 s (SD 8.5 ms), 128 onsets, 7.8 s CPU. Good enough to place SFX on beats; not yet wired into the renderer. |
| Google Gemini API | **not tested** | No key in this environment, and the key request was refused here. Dec 8 (owner): Gemini works on "Maintenance's" machine (secure Keychain), where the 64-sample calibration runs; OWNER-TODO #24 is closed. The cloud ops worker (the session our records call Maintenance) confirmed Dec 8 that it has no Gemini access and runs no calibration, so the owner's "Maintenance" here is a session on the owner's Mac (Keychain is macOS) that this chat can't message; it reads these files from the public repo. From Google's terms (search snippets, not first-hand): on the free tier prompts and responses may be used to improve Google products and may be read by human reviewers, so only already-public audio would be sent. Audio is billed at about 32 tokens per second of audio. One audio page says the Interactions beta infers responses only to English speech (a possible Spanish limit, unverified). Free daily request limits weren't found. No mocked results were used in its place. |
| VERSA (Apache-2.0) | not installed | Its speech/music metric extras need a large ESPnet dependency tree; not worth adding before the local detectors show where a gap remains. Pedro to list which VERSA metrics would add something (e.g. reference-free speech quality, music-speech overlap). |
| Auphonic | not tested | auphonic.com is refused by this environment's network. Free productions add a jingle, so they could only ever be a comparison, never a final export. |
| ElevenLabs | not tested | api.elevenlabs.io is refused here and no account access was checked; nothing was spent. |
| YouTube Audio Library / Mixkit / Pixabay | research only | The hosts are refused here. Pedro to verify licence pages and whether automated download is allowed, separately from each track's licence. |

Resource use (this container, 4 CPUs, ~15 GB RAM, CPU only): 9.9-12.3 s of processing per clip of 19-24 s audio
(about 0.5x real time), peak RAM 3.8-4.0 GB, model load 2.2-2.4 s, about 10 minutes per 50-clip set. Disk: the
venv is 6.2 GB and the three sets' clips are 366 MB (output/, not in git). Cost: $0 (all local; no paid API, no
credits).

## How the verdict works (frozen v3 thresholds)

All numbers come from `config/audio-director.json` (version 3, `frozen_at`, reviewer code hash). Thresholds were set
on the dev set only. After the freeze, any change needs a new, unseen held-out set.

- **Clipping** (critical): samples at full scale for >= 0.05 s.
- **Silence** (critical): digital silence >= 0.6 s inside a narration line (clean lines pause <= 0.23 s).
- **Noise / low quality** (critical): Audiobox PQ below 7.2, or the speech transients filled in (spikiness < 15).
- **Music over speech** (critical): the loudness stays >= 3 dB above the clip's speech level for >= 1.5 s, unless a
  long clipping event (>= 0.5 s) explains it.
- **Abrupt cut / audio removed** (critical): later lines start >= 0.2 s earlier than their captions (a step).
- **Missing word** (critical): a 4+ letter script word not heard (names excluded).
- **Truncated ending** (critical): 2+ final words not heard, the audio shorter than the narration timeline (unless
  a mid-clip cut explains it), or the last 30 ms still loud (>= -35 dBFS). The loud-ending test is skipped for loop
  Shorts, whose script ends open ("...because"); missing final words still fail them.
- **Sync** (critical): median line start differs from the captions by >= 0.2 s from the clean centre (0.1 s).
- **Wrong narrator** (critical): a line's voice print below 0.83 (EN) / 0.75 (ES) to the other lines, or below 0.7
  to the Spanish channel voice. The narrator each render really used comes from its `.inputs.json` manifest; when that
  isn't the channel's default (e.g. approved Viral Adam lines), only line-to-line consistency is checked. Lines under
  1.6 s get no voice print.
- **Possible mispronunciation** (warning -> HOLD): a 6+ letter word heard as something else with Whisper confidence
  <= 0.6.

## Limits (read before trusting a PASS)

- It's automated, never a human listen, and must always be labelled that way.
- The defects are synthetic and the sets are small: 157 clips across three sets, with 12 source videos carrying
  defects (4 per set). Passing them does not prove general listening reliability.
- **Creative judgments are not measured**: emotionally fitting music, a satisfying ending, the right sound effect for
  a moment. Audiobox CE gives a number, but nothing here shows it matches a person's taste. Gemini (calibrating on the owner's Mac) is the
  candidate for these and must go through its own blind test first.
- **Mispronunciation is not covered** (0 of 4 on the fresh set): Whisper "corrects" a garbled word. Spanish keeps its
  pre-render dictionary check (`studio.pronounce_check --whisper`). A candidate method for later, since our narration
  is local TTS: re-synthesise each script line with the same voice and compare it with the exported line. That needs
  its own blind test on a third fresh set (15 unused Shorts remain).
- Capitalised words count as names, so a garbled "Chapter" mid-sentence is skipped (held-out set 1's miss).
- Elite Vibes laptop/travel-packing videos and What If Arena fixtures aren't reachable from this container. The
  pilot ran on Vice Replay EN/ES only; the other channels run the same commands where their files are.
- Only the Short soundtrack was tested, not long videos.

## What the technical reviewer is qualified to detect (Dec 8)

Owner Dec 7 handoff review: document exactly which defects the reviewer is qualified to detect. "Qualified" here means:
planted at the stated size, never passed on either held-out set (frozen v3 thresholds), 4 per set, 8 held-out clips per
type. With 8 of 8, the true catch rate for that type and size is at least about 69% (one-sided 95%). With all 72
technical clips together it is at least about 96%. Smaller defects than the planted size are **not** covered.

| Defect | Size tested (held-out) | Held-out result | Notes |
|---|---|---|---|
| Clipping | +12 dB then hard clip at full scale, 1.5 s | 8/8 caught, placed, named | |
| Background noise | white noise at -32 dBFS RMS, whole clip | 8/8 | quieter hiss not tested |
| Dropout | 1.0 s digital silence inside a narration line | 8/8 | shorter gaps not tested |
| Abrupt cut | 0.6 s removed mid-word, no crossfade | 8/8 | |
| Missing word | one word removed with 10 ms crossfades | 8/8 held, 7/8 placed | type named right in only 3/8: it holds, but the label can be wrong |
| Music over speech | bed 4 dB louder than the narration for 6 s | 8/8 | type named right 7/8 |
| Wrong narrator | one line in a same-gender stand-in voice | 8/8 | needs a line of 2 s or more (shorter is too short for a voice print) |
| Truncated ending | last words cut | 8/8 | loop Shorts that end mid-sentence on purpose are allowed |
| Caption sync | whole soundtrack 350 ms **late** | 8/8 | early "offsets" are false alarms (see the caption test below) |

**Not qualified** (keep every existing safeguard): mispronunciation (0/4 on the second held-out set; the 3/4 on the
first set was scored on older measurements), names said in the wrong language, music emotional fit, sound-effect
choice, ending payoff, any defect smaller than the sizes above, long videos, other channels.

### Caption-offset test (Dec 8): false alarm, captions are in sync

The second held-out set rejected the clean gta6-garage-locations-short.mp4 for a steady -0.28 s "caption offset".
Checked on the real video:

- frames at 4.80 / 4.95 / 5.10 / 5.25 s and 9.80-10.25 s: the new caption ("WYATT MOTORS IS", "ACCORDING TO GUIDES,")
  appears at about 5.2 s and 10.2 s;
- with everything before 5.25 s muted, Whisper still hears "Wyatt Motors is in Ambrosia" (better than before), so the
  voice starts after 5.25 s, when the caption appears.

Whisper put the first word of each line about 0.3 s too early, into the transition sound before the voice. The
captions themselves follow the real speech (`make_video.caption_file` times each word from the aligned speech).
Consequence: the sync check catches a soundtrack that is late by 350 ms, but a flag in the EARLY direction needs a frame
check before anyone acts on it. A possible v4 fix (ignore early offsets, or measure voice onset from energy) must be
tested on a fresh held-out set, never tuned on these sets.

## Narrow technical scope: evaluated on its own (not active)

Evaluated separately from full audio approval, as the owner asked. **Full autonomous audio approval stays OFF.**

- **What it could do**: a hold-only screen for the defects in the table above, on Vice Replay EN/ES Shorts rendered by
  our own pipeline. FAIL holds a video and names the timestamp. PASS means "no technical defect found by an automated
  check", never "approved by listening". It never replaces the gate (`studio.vice publish` QC, the Spanish
  pronunciation check, fact checks).
- **Evidence for**: 72/72 technical defects held across both held-out sets, EN and ES alike.
- **Evidence against activating now**: on the clean test set 2 of 16 clean Shorts were held (12.5%; with n=16 the true
  rate could be as high as about 34%). One was a Whisper miss ("hasta"), the other the early-offset artifact above.
  Each false hold could cost a slot. It needs 4 GB RAM and about 12 s per clip, on this container only (the cloud ops
  worker has no venv). The defects were planted at one size each.
- **Verdict**: technically promising, operationally not ready. It isn't wired into the production gate (owner: don't
  interrupt mature production systems with experimental audio technology). The next step is a fresh held-out set with
  v4 rules for the early-offset artifact, then My AI Projects' review, then the owner's go-ahead as a decision.

### Acceptance requirements before activation (owner Dec 8: approval stays OFF until all are met)

All of these come from the existing records (config/audio-director.json `why_inactive` and the results above); none
is met yet:

1. A fresh held-out set, scored once with the v4 rules (early-offset artifact handled), passes every technical defect.
2. Clean Shorts held by mistake: a rate stated with its confidence interval, low enough not to cost slots (now 2/16).
3. Mispronunciation: either detected on a held-out set (now 0/4) or explicitly outside the documented scope, with
   the Spanish pronunciation check staying in the gate either way.
4. A documented scope (hold-only screen, our own EN/ES renders, never "approved by listening").
5. The Mac Maintenance calibration (Gemini, Audiobox Aesthetics), reported EN and ES separately, as independent
   validation.
6. My AI Projects' independent check.
7. The owner's go-ahead, recorded as a decision.

## Approval type (inactive)

`automated-audio-review` records: exact export SHA-256, reviewer and model identities with versions, audio coverage,
technical results, creative assessment (none yet), timestamped findings, PASS/FAIL/HOLD, evidence, and the label
"automated assessment, not a human listen". It never overrides an owner rejection and never clears a clip with a
critical finding. It becomes active only after: (1) a passing held-out set, (2) My AI Projects' independent review of
the evidence, (3) a written scope (which channels, which defects, which video lengths), and (4) the owner's go-ahead
recorded as a decision.

## Package security of the local audio tools (Dec 8, done)

Asked for by the cloud ops worker's review (packages only) and authorized in the owner's Dec 7 handoff review, section 4.
Tool: `python -m studio.audiosec lock|verify|audit|offline|clean`. Results: `content/learn/audio-security.json`.

- **Safe model loading: verified.** torch 2.15 `torch.load` defaults to `weights_only=True`, which covers Resemblyzer's
  bundled `pretrained.pt`. Audiobox loads `facebook/audiobox-aesthetics` via `from_pretrained` (safetensors, no
  pickle). faster-whisper loads a CTranslate2 `model.bin` (not a pickle). Our code never passes a user-supplied model
  path. The three model files' SHA-256 and Hugging Face snapshot revisions are in `config/audio-models.lock.json`.
- **Pinning: done.** `config/audio-venv.lock` lists all 84 packages at exact versions with PyPI sha256 hashes, so a
  rebuild is `pip install --require-hashes --no-deps -r config/audio-venv.lock`. `studio.audiosec verify` fails on
  any drift in versions or model files.
- **Vulnerability audit: done.** pip-audit 2.10.1 (installed in its own venv, outside the audited one) found 3
  advisories, all in setuptools 80.10.2. Both are accepted with reasons in `config/audio-director.json` `security`:
  one only affects building source distributions, the other only Windows legacy installs. The `setuptools<81` pin is
  on purpose: webrtcvad imports `pkg_resources`, which setuptools 81 removed.
- **Offline run: PASS.** All three models loaded and reviewed one held-out clip with `HF_HUB_OFFLINE=1` and every
  proxy pointed at a closed port, so no network is needed once the cache is warm.
- **Cleanup: done.** `clean` removed `output/audiolab/_work` (52 MB of regenerable speech intermediates). It refuses
  any folder holding `key.json` / `review.json` (the blind-test evidence). Disk: venv 6.2 GB, models 1.5 GB, sets
  about 316 MB, all outside git.
- Licences fit local, non-redistributed use: Resemblyzer Apache-2.0, librosa ISC, faster-whisper MIT, torch BSD-3,
  audiobox-aesthetics CC-BY-4.0 (attribution only if its output is ever published).
- If this ever runs in the cloud ops worker's container, it goes through heavy-run: the 4 GB RAM peak would crowd a
  render plus tests.

## Departments (owner Dec 7 handoff review, decision handoff-review-dec7)

- **Mac Maintenance** (a session on the owner's Mac): Gemini API + Keychain, EN/ES calibration (64 samples), Audiobox
  Aesthetics there, local resource monitoring, shared independent validation.
- **Vice Replay Cloud Ops** (the cloud ops worker): cloud infrastructure, package security, deployment safeguards,
  operational monitoring.
- This main chat ran the local pilot above. Neither department has the other's credentials or machine; findings
  travel through these repo files and the shared Drive doc.
- **Dec 8 split (owner, decision `audio-split-dec8`)**:
  - This main session generates and caches the pronunciation watchlist samples (`python -m studio.audio_names`; takes
    in `content/learn/audio-names-samples/`, manifest with SHA-256). Mac Maintenance plays them as they are and
    installs no duplicate audio models (no Kokoro, Piper or Whisper there for this).
  - No Vice Replay session asks the Mac for Gemini credentials; the key stays in its Keychain.
  - This session runs the audio package checks itself: `python -m studio.audiosec verify|audit|offline|clean`
    (Dec 8: lock matches; 84 packages, 3 advisories, all covered by recorded accepted risks; offline run PASS in
    13.8 s; nothing to clean).
  - `content/learn/audio-requirements.json` is shared through the public repo plus a pointer in the shared Drive
    coordination doc; routine results come back the same way, without session messages.

## Channel audio requirements and GTA 6 name watchlist (Dec 8)

Owner Dec 7-8 overnight order, section 9: Gemini now runs on "Maintenance's" machine (secure Keychain), where models
are being calibrated on 64 EN/ES samples. That is a session on the owner's Mac, not the cloud ops worker (which confirmed
Dec 8 it has no Gemini access). Audiobox Aesthetics on that machine waits until after the Dec 8 noon production window.
Our part is the requirements:

- `content/learn/audio-requirements.json` holds:
  - each channel's narrator identity: English Kokoro af_heart; Spanish Piper es_MX, plus the legacy Viral Adam lines
  - loudness and export targets
  - the music and sound-effect standard (our own synthwave theme; the dembow beat for Spanish Latino Shorts; ducking
    numbers)
  - what a reviewer must flag (the owner's 13 defect types, defined for our Shorts)
  - known false alarms
  - 5 clean reference exports per language, by SHA-256
- `python -m studio.audio_names` speaks 55 names (the 38 official map labels, characters, brands and hardware terms)
  with each channel's own narrator and transcribes them with local Whisper. Dec 8 result:
  - English: 12 flagged. 6 are spelling only; 6 are candidates: Abismo Key, Grassrivers, Lake Tallaloko,
    Little Hardin Island, Riquezas Keys, Tequesta Retreat (Spanish-origin names read by an English voice).
  - Spanish: 22 flagged; 13 are candidates. The clearest:
    - Washington Beach vanished from the transcript.
    - "Mile Zero Air Station" was heard as "1 .0".
    - "Lake" was read with Spanish rules ("la que").
  - A flag is something to listen to, not a verdict; the Spanish dictionary is only changed after its own bounded
    test (pronunciation-es.json rules).
- Dec 8 re-take, with every take now saved: English (Kokoro) flagged the same 12 names. Spanish (Piper) takes differ
  from run to run: 25 flagged on the saved take; 7 of them passed on the first take, and 4 first-take flags passed
  this time. So one Spanish take is not a stable verdict: test the saved takes, and judge a name on more than one
  take before changing the dictionary.

## How to run

```bash
python -m studio.audiodirector build dev        # or holdout; uses existing renders only
~/.cache/vice-replay/venvs/audio/bin/python -W ignore -m studio.audiodirector review dev
python -m studio.audiodirector score dev
python -m studio.audiodirector plan episodes/gta6-atm-robbery-guide.json --lang en
```

Heavy evaluations (new models, bigger sets) go through Maintenance's heavy-run window, not the daily jobs.

## Timing jumps between lines (Dec 24, 2026)

Some renders had a 30-100 ms hole in the audio timestamps where two segments join (a tiny jump; players differ in how they
hide it). `studio/stemcheck.py` measures it: `stemcheck.timestamp_holes(mp4)` lists the holes and `stemcheck.check(mp4)` proves
the narration is whole. Fixed for episodes with `"recipe_version": 2` (narration timing and the final audio samples are pinned);
older approved renders stay byte-identical, and nothing already on YouTube is re-uploaded for it. An "abrupt cut" advice from the
audio director can be a Whisper timing artefact: check with `stemcheck.check` before re-rendering (lesson L-whisper-timing-false-cut).
