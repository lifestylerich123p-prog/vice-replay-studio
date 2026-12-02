# Cross-platform learnings (TikTok → YouTube → website)

One shared record for every chat and worker (owner Dec 2, "Learn from TikTok performance"). Read it before choosing a
topic (inventory, es-director, nightly prep, website guides). Update it in the 1:05 PM report on Mondays and Thursdays
from the day's `content/learn/tiktok-<date>.json` and `content/learn/growth-audit.json`. Numbers are what the platforms
reported, at the ages shown; they are not matched-age comparisons unless a row says so. n is small: these are
patterns to test, not proven laws (lesson: one video never proves a format).

## 1. What the winners are (data pulled Dec 2, ~1:30 PM ET)

Same video file on both platforms (the owner posts TikTok by hand from the tiktok-files branch):

| Short | TikTok views (age) | TikTok avg watch / length | TikTok new followers | YouTube views (age) | YouTube stayed / % viewed |
|---|---|---|---|---|---|
| Shoe store (EN) | 25,834 (7 d) | 6.3 s / 11.3 s (56%) | 8 | 1,265 (7 d) | 45% / 105% |
| Sahara Arena (EN) | 7,249 (3 d) | 10.5 s / 16.9 s (62%) | 2 | 205 (~30 h) | n/a yet |
| Sell jewelry (EN) | 4,440 (3 d) | 12.0 s / 20.2 s (59%) | 0 | 199 (~20 h) | n/a yet |
| Vender joyas (ES) | 2,262 (3 d) | 13.3 s / 26.7 s (50%) | 3 | not on YouTube ES yet (booked Dec 16) | |
| First mask (EN) | 1,776 (4 d) | 8.4 s / 16.1 s (52%) | 0 | 447 (4 d) | 32% / 85% |
| White fox (EN) | 825 (2 d) | 9.8 s / 15.2 s (64%) | 0 | not yet 48 h in the audit | |
| Backrooms (EN) | 662 (4 d) | 6.2 s / 13.9 s (45%) | 0 | 1,070 (4 d) | 42% / 89% |
| Primera máscara (ES) | 525 (4 d) | 6.5 s / 17.8 s (37%) | 2 | | |

Lower on TikTok: tool/promo posts (progress tracker EN 132, ES 23; map checklist EN 157; easter-eggs map 147/111;
official map ES 37 after 1 day), news/fact posts from Nov 17-19 (46-919), carousels (2-332).

## 2. What the winners have in common (observed, not proven)

1. **One concrete in-game question, answered with a named place in the first line.** "Your first GTA 6 mask is next
   to Jason's house"; "the best place to sell jewelry is Little Cuba". The opening card states the thing (SHOE STORE,
   SELL YOUR JEWELRY HERE, SAHARA ARENA on the map) and the first spoken line gives the answer. No teaser, no "wait for it".
2. **Shopping and money utility beats trivia.** Where to buy (shoes, mask, clothes) and where to sell (jewelry) are 4 of
   the top 6. Sahara Arena is the exception that proves the second pattern: a real-Miami landmark people recognize.
3. **Short.** Winners run 11-20 s on TikTok; people watch 6-13 s of them (50-64%). The 26.7 s Spanish jewelry cut held
   the longest absolute watch (13.3 s) but the lowest share (50%): longer Spanish cuts aren't penalised, but there is
   room to trim.
4. **Search phrase first in the caption/title.** "GTA 6 shoe store: where to buy shoes", "GTA 6 Sahara Arena
   location", "GTA 6: where to sell jewelry". The same phrase people type.
5. **Timing.** The big three were posted Nov 25-29, launch week, when "where do I buy X" questions peak. Expect
   smaller numbers for the same format as the game ages; compare at matched ages only.
6. **Not winners: tools and promos.** Our map/tracker promos underperform concrete answers on every platform. Keep
   them as the follow-up (pinned comment, end card, website), not as the Short's subject.

## 3. Platform differences that matter

- **TikTok gives these answers far more reach than YouTube does.** Shoe store is the matched-age pair (7 days on
  both): 20× the YouTube views. Sahara (35×) and jewelry (22×) compare 3 TikTok days with about one YouTube day, so
  re-read them at 72 h on Dec 4. YouTube's long tail comes from search instead: "gta 6 shoe store" alone sent 2,324 YouTube search views
  in 28 days. So: TikTok = fast reach test; YouTube = search-phrase title that keeps earning; website = the guide
  that answers the next question.
- **Spanish works on TikTok and not (yet) on YouTube ES.** The same Piper-voiced Spanish files reach 300-2,262 views
  on TikTok, while YouTube ES gets 212 search views and 6 Shorts-feed views in 28 days. The Spanish audience exists;
  the YouTube ES channel isn't being tested in the feed yet (0 subscribers, new channel). See docs/ES-RECOVERY.md
  "Dec 2 Spanish-first plan".
- **Followers per 1,000 views on TikTok are higher in Spanish** (máscara ES 3.8, joyas ES 1.3, shoe EN 0.3).

## 4. What to make next (original related content, every claim verified first)

Never a remake of a winner. A new spot or a new question in the same need. Each line below is a LEAD to research
under content/learn/source-policy.json, not a fact:

| Proven need | Next original angles to research (check `studio.oppscore` / map-candidates.json for duplicates first) |
|---|---|
| Where to buy clothes/shoes/masks | hats, sunglasses or watches (if a store sells them); a suit/tailor shop; barber/hair; "how to change your outfit" |
| Where to sell (jewelry) | pawn shop for collectible cards (Hamlet Pawn, READY in map-candidates); what each fence buys, only if a source states it |
| Vehicle customization | the first mod shop you can reach (mod-shops Short is booked Dec 4, so follow-ups only after it posts); paint/wrap; dealership location |
| Hidden businesses | businesses you can enter that aren't on the map legend, from 2+ direct reads |
| Real-Miami landmarks | the next Kaseya-Center-style pair (airport, stadium, beach, causeway) with the official-map pin |
| Character-specific | spoiler-free only: a character's home neighbourhood as shown on the official map; nothing past Chapter 1 in titles |
| Practical questions | gym (READY), garage purchase (READY), "can you ...?" questions from `studio.topicscan` with 2+ sources |

Never: guns as the subject, story spoilers, leaks, other creators' footage, invented counts.

## 5. Production rules that follow (apply now, test one variable at a time)

- Opening card = the noun people search for; first spoken line = the answer with the place name.
- Target 12-20 s for English location answers; Spanish may run to ~22 s but test a trimmed cut.
- Caption/title starts with the search phrase (EN "GTA 6 <thing> location"; ES "Dónde <verb> <thing> en GTA 6").
- Every location answer gets the official-map pin (map card) when the place is printed on Rockstar's map.
- The website guide for the same need is the follow-up link (pinned comment), not the Short's subject.

## 6. Open questions to measure (Saturday report)

- Do TikTok-proven topics also beat the YouTube channel median at 72 h? (pairs: shoe 1,229 vs median 267 = yes;
  mask 447 vs 267 = yes; Sahara and jewelry read at 72 h on Dec 4.)
- Do Spanish TikTok winners lift YouTube ES when posted there first in Spanish? (joyas ES is booked Dec 16; test
  whether moving a proven Spanish winner earlier changes ES feed views; any swap goes through `studio.schedule swap`.)
- TikTok comments aren't in the Windsor TikTok fields we read; YouTube comment themes come from
  `studio.comment_insights` (Mon + Thu).
