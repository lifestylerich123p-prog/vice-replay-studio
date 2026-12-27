# 2026 web design trends: what fits vicereplay.com

Owner request, Dec 27: "make the app more modern ... truly interactive", with the Figma article
"Top Web design trends for 2026" (13 design trends + 3 AI trends) pasted as the reference.
This is a plan, not a release; increments ship through `python -m studio.release site` from the
main chat (decision companion-app-dec6: preserve URLs and localStorage keys, bilingual, tests,
receipt and rollback per increment).

Filters applied to every trend: $0 spending (no paid APIs), licensing hold (no new commercial use
of official images/map), no tracking of people, accessible (keyboard, reduced motion, contrast),
fast on phones, and our own design (no copying other sites).

## Do (ranked)

1. **Gamified progress: "Leonida Passport"** (trend 7, gamified design). One page that adds up what
   a visitor already does on the site, stored only in their browser: locations found on the map,
   cheats tried in the cheat finder, guides finished. Earned stamps (badges), a level, a daily
   streak and a "next one to find" pointer. No accounts, no leaderboard, no fake urgency (trend 13:
   no dark patterns). Reuses the existing map progress and cheat-finder keys; a new key only for
   the stamps. Biggest fit: it turns the guides into a game that matches the channel.
2. **Quick jump (Ctrl/⌘-K and a search button)** (trend 2, experimental navigation; AI trend 1
   without AI). A command bar that searches every guide title, FAQ answer, map pin and cheat
   offline from a small JSON index built at release time. Answers questions from our own verified
   FAQ text; no chatbot, no API cost, no invented answers.
3. **Motion that guides, not distracts** (trends 4 + 6). CSS view transitions between pages
   (`@view-transition`, no JS), a kinetic Anton headline on guide heroes, tap/press feedback on
   buttons, scroll-revealed steps on how-to guides. Everything off under
   `prefers-reduced-motion`.
4. **Sustainable + accessible by default** (trend 13). Performance budget checked in
   `studio.monitor` (page weight, image size, no layout shift), AVIF/WebP images, full keyboard
   paths and visible focus on every interactive tool, a high-contrast option instead of a light
   theme (trend 5: the brand is dark already).
5. **Retrofuturist polish** (trends 3 + 9). We already are neon synthwave; add small touches only:
   a chrome/scanline accent on stamps and level-ups, arcade-style "stamp earned" moment.

## Maybe later

- **Light 3D** (trend 1): CSS 3D tilt on cards or a tilted map intro; WebGL is too heavy for the
  phone budget and the official map is under the licensing hold for new commercial use.
- **Voice cheat entry** (AI trend 2): "up, right, down" spoken into the finder. Browser speech
  recognition can send audio to a third party, so only as opt-in with a privacy note.

## Skip

- Neumorphism (8): low contrast on our dark/neon look.
- Maximalism, collage, neo-brutalism (10-12): fight the clean lettering-card brand; at most for
  one-off social graphics.
- Progressive lead nurturing (AI 3): we collect no personal data and run no forms.
