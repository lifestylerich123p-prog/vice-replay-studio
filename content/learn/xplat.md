# Cross-platform performance (2026-12-06T13:59 UTC, `python -m studio.xplat`)

Each platform is compared only with itself (rel = views / that platform's median; YouTube at 24 h, after launch week; Instagram by likes until views are connected).

## Baselines
- youtube/en: median 115.5
- youtube-es/es: median 6
- tiktok/en: median 314
- tiktok/es: median 255.0
- instagram/en: median 12

## Formats (median rel per platform, n)
| Format | YouTube | TikTok | Instagram | Works on |
|---|---|---|---|---|
| map/location | 0.9 (13) | 1.75 (2) | 2.62 (2) | youtube-es, tiktok, instagram ✅ consistent |
| streamer | 6.8 (1) | - | 1.29 (4) | instagram |
| secret/easter egg | - | - | - | youtube-es |
| tier list | 3.65 (6) | - | 0.96 (6) | youtube |
| versus | 3.0 (1) | - | 2.83 (1) | - |
| news/facts | 0.4 (15) | 1.0 (7) | 0.79 (30) | youtube-es |
| tutorial/how-to | 0.05 (2) | - | - | - |

## Hooks (YouTube, median rel, n; n < 5 = preliminary)
- location-info: 1.95 (n=6)
- immediate-answer: 0.9 (n=30)
- comparison: 0.8 (n=1, preliminary)
- myth-reality: 0.2 (n=1, preliminary)

## Spanish hooks: median % viewed by hook structure (n; first frames; n < 5 = preliminary)
- myth-reality: 72.0% viewed, 20.5 views (n=2, preliminary; first frames: PS4: NO · XBOX ONE: SÍ, POR LA NUBE (kinetic answer card on the official Vice City sign picture, 'GTA 6' sub line), kinetic)
- immediate-answer: 54.3% viewed, 10.0 views (n=14; first frames: footage, kinetic, kinetic answer card 'EL MAPA OFICIAL DE GTA 6 · gratis y en HD' on the official map; first line says Rockstar published it free in HD (12 words), kinetic on photo, map-pin (zoom): Little Cuba pinned on Rockstar's official map, payoff frame: 'NO PHONE VERSION / STREAM IT' lettering over the finished WHERE GTA 6 RUNS list (PS5 YES · Xbox Series X|S YES · Phone app / APK NO) on the official Vice City sign photo, text on photo, unknown)
- location-info: 53.3% viewed, 20.0 views (n=6; first frames: a real spot being marked found on the tracker: the counter climbs 11 -> 12 / 40 in the first half-second, footage, kinetic, the interactive map zooming in within the first second)

## YouTube views by age (median, n)
- 1h: 3 (n=3, preliminary)
- 24h: 115.5 (n=38)
- 72h: 189 (n=31)
- 7d: 233 (n=25)
- 28d: None (n=0, preliminary)

## Spanish YouTube: average % viewed by voice (28 days)
- piper:es_MX-claude-high: 53.3% (n=12)
- unknown (before Nov 26): 90.9% (n=9)
- recorded:everygen-viral-adam: 50.9% (n=1, preliminary)

## Top posts per platform
- youtube: GTA 6 tier list: Vice City is only B tier #GTA6 #S (9.7x); The first person to finish GTA 6 wasn't IShowSpeed (6.8x); GTA maps ranked: Los Santos is only B tier 😬 #GTA6 (6.0x)
- youtube-es: GTA 6: dónde comprar ROPA 👕 #GTA6 #Shorts (35.33x); GTA 6: los BACKROOMS existen y así se entra 😨 #GTA (10.5x); GTA 6 tienda de ZAPATOS: dónde está 👟 #GTA6 #Short (8.83x)
- tiktok: GTA 6 white fox location 🦊 near Howe Dairy, east o (2.64x); GTA 6: pescar NO da dinero 🎣 #GTA6 #gtavi #gta6esp (1.25x); GTA 6: tu LISTA de lugares encontrados ✅ #GTA6 #gt (1.14x)
- instagram: 📌 Save this for when you play. (6.33x); Don't grind money in GTA 6 Chapter 1 (here's the c (5.75x); Every way to make money in GTA 6, ranked 💰 #GTA6 (5.33x)

Not available yet: YouTube engaged views (not in our pull); TikTok likes/comments/shares (not requested from Windsor yet); Instagram views/reach/saves (not through Windsor: the Social Media connector was disabled account-wide Dec 6 and is not re-added; only the Meta insights permission could add them)
