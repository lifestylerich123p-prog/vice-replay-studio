# Outside viewers, Jan 1, 2027

Owner: "send agent as outside viewers to the channel webside and everything we do to see what we need to look for", then "fix what
the agents find". Five strangers (a player watching the feed, a Spanish-speaking viewer, a channel visitor, a site visitor on a
phone, a researcher) looked at 12 English and 10 Spanish Shorts, both channel pages, Instagram and vicereplay.com without seeing any
numbers. A sixth agent tried to prove them wrong: 32 findings checked, 28 real, 2 taste, 2 wrong.

**How far to trust them**: their favourites did NOT match real views (the transfer Short: 1,152 views, scored second to last; the
Spanish favourite had 3). Use them for what confuses or looks broken, never to pick topics.

## The biggest one, not fixable here
"Nobody is ever seen playing." All 12 English Shorts are stills, maps, drawings and lettering. Real gameplay clips recorded by the
owner answer this (shot list: rights/gameplay-shot-list.md); nothing else does.

## Fixed Jan 1
| Found | Done |
|---|---|
| Endings cut off on "because" / "porque" look broken | `studio.preflight` blocks it; the 2 booked Shorts that still had it got a real question |
| A how-to opened on a list that never named the thing | Advanced Tracker Short (Jan 5) opens on big lettering; preflight advises on list/table openers |
| "Comment yes" reads as begging | preflight advice; episode-format "Closers"; scaffolds ask "Did it work first try?" |
| Secrets promised, nowhere to find them | playlist "GTA 6 Secrets & Easter Eggs" / "GTA 6: Secretos y easter eggs", second / third on the home page |
| Second home row was old streamer news | home rows now in config/channel-home.json (`studio.channel_home`); the old playlists stay |
| Console help hidden and unexplained | "PS5 Help & Fixes" / "Ayuda para tu PS5" with all matching videos, on the home page, and named in About |
| "Every fact checked in 2+ sources" is too absolute | About says how we compare, that we say when guides disagree, and that the voice is computer-made |
| Spanish search "transferir ps5" gave a "No" about something else | search knows transferir, transferencia, trasladar, migrar, mudar |
| "Every cross-checked spot" vs pins marked not re-checked | home, map categories and tracker now say the same thing ("15, 8 cross-checked") |
| "Mark as found" closed with no answer | a note: "Found! 1/63 · See my progress" |
| Crab pin hides the password | the pin links to the safe-codes guide |
| SSD page surer than its evidence | now says what Sony supports and that we haven't tested drives |
| Helicopter answer ended on filler | a spoken-only line can be left out of written answers (`"written": false`) |
| Instagram text copied from YouTube | title and answer first, no hashtags in the title, no YouTube playlist line |

## To test, one at a time (not proven)
- Name the next spot on the end card instead of "SPOT #26 NEXT: FOLLOW".
- Related video set on Shorts and pointed to in the last line (owner sets it in Studio).
- Instagram posts worth saving (five secrets with their places) next to the Reels.
- The map first on a phone: text below it.

## Left alone, and why
- "A still table gives the whole answer": wrong for 3 of the 4 videos named.
- "Nothing invites a second page on the gyms guide": wrong, a Related block sits above the FAQ (one next-step line added anyway).
- "PS5 how-tos look like a support page": taste; in Spanish they are our most watched kind.
- Shorts already public or inside a running test: unchanged, so the tests stay fair.
- Backgrounds that don't match the words (ferris wheel, jet, pool, iguana): real. New Shorts follow the rule in
  content/episode-format.md; the booked ones are not re-rendered for it.
