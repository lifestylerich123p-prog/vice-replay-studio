"""Patch watch (owner Nov 28: "automatically monitor GTA 6 patches that could invalidate existing guides or scheduled
videos"). Free and deterministic: Google News RSS headlines about GTA 6 patches / title updates / hotfixes from the
last 7 days (Rockstar's support site isn't reachable from here; headlines are a lead, never the fact itself).

    python -m studio.patchwatch          # prints NEW PATCH lines + the booked Shorts and guides that may be affected

New version numbers (e.g. 1.003.000) are stored in content/learn/patches.json. For each new patch headline, booked
Shorts (next 21 days) and site guides that share topic words with it are listed: the 2:04 AM run re-checks those
facts against the patch notes before the gate (a changed mechanic = cut or hedge the claim; cut claims also go into
content/learn/cut-claims.json). Exit 0 always; "QUIET" when nothing new.

Impl 002.4 (Dec 6): the same feed also watches for a GTA VI Online announcement. A headline that names GTA 6/VI +
online/multiplayer + an announcement word prints an "ONLINE LEAD" line: a lead, never a fact. The launch response
(docs/GTA6-ONLINE-READINESS.md) starts only after Rockstar Newswire or Take-Two is read directly; until then every area in
content/learn/gta6-online-readiness.json stays "unconfirmed".

Dec 23 (owner: "start checking computer GTA 6", decision pc-coverage-dec23): one more free query ('"GTA 6" PC') and
three PC outputs, all report-only (docs/GTA6-PC-READINESS.md, docs/NIGHTLY-PREP.md step 0):
- `PC STATUS` / `PC OFFICIAL CHANGE`: Rockstar's GTA VI page (the platform names in its buy block, whole words) and
  GTA VI's own `availableOn` flags in the Xbox Store's embedded product data (never the page text: the store's menus
  and the Xbox FAQ page carry "Windows" and "XBOX on PC" on every game) are read fresh each night and saved to
  patches.json["pc"]. A read that fails is "unavailable", never "no change".
- `PC LEAD (headline only, not a fact)`: GTA 6 + PC + a news word, like ONLINE LEAD. Rumours land here, never as facts.
  Each headline prints once (the store keeps titles in the order first seen); tonight's are also saved as
  patches.json["pc"]["headline_leads"] for studio.brief's count. An announcement (STRONG words) is never noise.
- `PC NOISE`: unofficial-port / takedown / piracy / scam-download headlines (and, while Rockstar lists no PC version,
  any "GTA 6 on PC" patch headline or one about running it on PC hardware, which can only be about an unofficial
  build; never a Rockstar-format 1.00x patch or a "memory leak" fix): ONE count line, checked before the patch branch
  so they never show as NEW PATCH HEADLINE. Their titles are never printed, named, linked or stored.

Dec 24 (owner: "computer ... when it goes online tips and mods", decision brand-lanes-dec24): Spanish headlines too, and
studio.officialwatch reads Rockstar's own Newswire, its mod rules and the console makers' "single-player" line
(OFFICIAL NEWS / ONLINE OFFICIAL SIGN / RULES CHANGED); each alert repeats nightly until it is marked handled.
"""
import datetime as dt
import json
import re
import sys
import urllib.parse
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "patches.json"
QUERIES = ['"GTA 6" patch notes', '"GTA 6" title update', '"GTA 6" hotfix', '"GTA VI" update patch',
           '"GTA 6 Online" OR "GTA VI Online"', '"GTA 6" PC']  # Dec 23: + the PC watch (one more free RSS call)
# Dec 24 (owner: "computer ... when it goes online"): Spanish outlets often run the news first for our Spanish viewers
QUERIES_ES = ['"GTA 6" PC fecha OR anuncia OR llega', '"GTA 6 Online" OR "GTA VI Online" OR "GTA 6" multijugador']
VERSION = re.compile(r"\b0?1\.\d{2,3}(?:\.\d{2,3})?\b|\btitle update \d+\b", re.I)
GAME = re.compile(r"gta ?(6|vi)\b|grand theft auto (6|vi)\b", re.I)
PATCHY = re.compile(r"patch|title update|hotfix|update \d|\bfix(es|ed)?\b|nerf|buff", re.I)
ONLINE = re.compile(r"\bonline\b|multiplayer|multijugador", re.I)
ANNOUNCE = re.compile(r"announc|reveal|confirm|release date|trailer|launch|newswire|out now|available|"
                      # Dec 24: "Introducing Grand Theft Auto VI Online", "GTA 6 Online beta starts ...", Spanish headlines
                      r"\bintroduc|\bbeta\b|\bstarts?\b|now live|goes live|\banunci|\brevela|\bpresenta\b|\bfecha\b|"
                      r"tr[aá]iler|\blanzamiento\b|\bllega(?:r[aá])?\b|ya disponible", re.I)
READINESS = "docs/GTA6-ONLINE-READINESS.md"
PC_READINESS = "docs/GTA6-PC-READINESS.md"
ET = ZoneInfo("America/New_York")


def online_lead(title):
    """A possible GTA VI Online announcement: a lead for the main chat to verify at the official source, never a fact."""
    return bool(GAME.search(title) and ONLINE.search(title) and ANNOUNCE.search(title))


# Dec 23 (decision pc-coverage-dec23): the PC watch. Headlines are leads; the platform lists below are the facts.
PC = re.compile(r"\bpcs?\b|\bsteam\b|epic games store|\bepic store\b|\bon epic\b|\bwindows\b|system requirements",
                re.I)  # not a bare "Epic Games": its executives talk about everything
# (a 0.x version number is never Rockstar's: GTA 6's own updates are 1.00x. Dec 23 review: not inside Rockstar's dotted
# versions ("1.0.4" holds "0.4", "1.0.3.1" holds "0.3.1"), and a patch that fixes a "memory leak" is not a leak)
# Scam / download / giveaway / key headlines (plan section 5 intents) count as noise too. UNOFFICIAL is only reached for
# GTA 6 + PC titles (pc_noise, pc_lead and the stored-headline prune), so in-game "free car" or "key location" patch
# headlines are unaffected; "pre-download" and "download size" (official preload wording) are not scam words.
UNOFFICIAL = re.compile(r"vodka|unofficial|fan.?made|recomp|emulat|dmca|take-?downs?|takes? down|taken down|github|"
                        r"\bcrack|pirat|torrent|repack|(?<!memory )leak|\bprojects?\b|(?<![\d.])v?0\.\d+(?:\.\d+)*\b|"
                        r"(?<!pre-)\bdownload(?!s? size)|\bfor free\b|\bfree download\b|giveaway|\bapk\b|installer|"
                        r"\b(?:cd|steam|activation|pc) keys?\b|"
                        # Dec 24, Spanish: the same unofficial / leak / download words
                        r"no oficial|filtra(?:d|ci)|\bdescarg(?:a|ar|as|ue)\b(?! anticipada)|\bgratis\b|hecho por fans|"
                        r"\bemulador|\bclaves? (?:de|para)\b", re.I)
PORT = re.compile(r"\bports?\b", re.I)  # a bare "port": unofficial unless Rockstar / Take-Two / "official" says it
OFFICIAL_ACTOR = re.compile(r"rockstar|take-?two|\bofficial(?:ly)?\b", re.I)
ON_PC = re.compile(r"\b(?:on|for) pc\b|\bpc (?:build|version|port)s?\b", re.I)
# While Rockstar lists no PC version, a headline about RUNNING GTA 6 on a PC (frame rates, GPUs, launchers, mods,
# installs, builds) is about an unofficial build; Remote Play / cloud headlines are the official way and stay out
RUNS_ON_PC = re.compile(r"\bfps\b|benchmark|launcher|\bmod(?:s|ding|ded)?\b|\binstall|\bdlss\b|\bfsr\b|\brtx\b|"
                        r"\bgpus?\b|\bvram\b|graphics card|nvidia|radeon|\bamd\b|\bbuild\b|"
                        r"(?:runs?|running|launched|playable) on (?:a )?pc\b",
                        re.I)
REMOTE = re.compile(r"remote play|uso a distancia|\bcloud\b|\bnube\b|stream|xbox app|app de xbox", re.I)
# Dec 23 review: an announcement never becomes noise, even with hardware words ("PC release date announced ... DLSS 4",
# "system requirements revealed: RTX 4070"): the Newswire is a JavaScript shell, so such a headline can come days before
# Rockstar's buy block changes
# "unannounced" is about NO announcement: never a strong word, never a lead (Dec 23 cross-check)
STRONG = re.compile(r"(?<!un)announc|reveal|confirm|release date|trailer|pre-?order|coming to pc|system requirements|"
                    r"steam page|store page|officially", re.I)
PC_NEWS = re.compile(r"(?<!un)" + ANNOUNCE.pattern + r"|insider|report|rumou?r|coming|releas|arriv|delay|pre-?order|"
                     r"requirement|\bspecs?\b|listing|(?:store|steam) page|goes live|\b20[23]\d\b", re.I)
# Rockstar's dotted patch spelling (1.0.4, 1.0.3.1), which VERSION doesn't extract: enough to exempt an official
# console patch headline that mentions PC from the noise rule (Dec 23 cross-check); 0.x builds stay noise (unofficial()
# runs first)
DOTTED_VERSION = re.compile(r"\b1\.0\.\d+(?:\.\d+)?\b")


def unofficial(title):
    return bool(UNOFFICIAL.search(title) or (PORT.search(title) and not OFFICIAL_ACTOR.search(title)))


def pc_noise(title, pc_official=False):
    """An unofficial-port / takedown / piracy headline about GTA 6 on PC: counted, never content, never named or linked.
    While Rockstar lists no PC version (pc_official False), a "GTA 6 on PC" patch/fixes headline can only be about an
    unofficial build, and so is one about running it on PC hardware (frame rates, GPUs, launchers, mods, installs, 0.x
    builds), unless it is about Remote Play / cloud, Rockstar / Take-Two say it, it announces something (STRONG) or it
    names a Rockstar-format 1.00x version (an official console patch). Checked before the patch branch: never a NEW
    PATCH HEADLINE."""
    if not (GAME.search(title) and PC.search(title)):
        return False
    if unofficial(title):
        return True
    if pc_official or REMOTE.search(title) or OFFICIAL_ACTOR.search(title) or STRONG.search(title) \
            or VERSION.search(title) or DOTTED_VERSION.search(title):
        return False  # an official PC version, the Remote Play / cloud route, Rockstar / Take-Two speaking, an
        # announcement (a lead, never noise) or an official 1.00x patch that merely mentions PC
    return bool((PATCHY.search(title) and ON_PC.search(title)) or RUNS_ON_PC.search(title))


def pc_lead(title):
    """A possible PC announcement or a PC rumour: a lead for the main chat to verify on Rockstar's / Take-Two's own
    pages (docs/GTA6-PC-READINESS.md), never a fact. Mirrors online_lead()."""
    return bool(GAME.search(title) and PC.search(title) and PC_NEWS.search(title) and not unofficial(title))


ROCKSTAR_VI = "https://www.rockstargames.com/VI"
XBOX_STORE = "https://www.xbox.com/en-US/games/store/grand-theft-auto-vi/9P3H4968GRSM/0017"
XBOX_PRODUCT = "9P3H4968GRSM"
# Whole words only, inside Rockstar's buy block ("Buy Now PlayStation 5 Xbox Series X|S Plays Best On PlayStation 5")
PLATFORM_NAMES = (("PlayStation 5", r"\bplaystation 5\b"), ("Xbox Series X|S", r"\bxbox series x\s*\|\s*s\b"),
                  ("PC", r"\bpc\b"), ("Windows", r"\bwindows\b"), ("Steam", r"\bsteam\b"), ("Epic", r"\bepic\b"))
PC_PLATFORMS = {"PC", "Windows", "Steam", "Epic"}
# Outside the buy block only unambiguous words count, and only as a lead ("epic" alone is an ordinary English word)
PC_ELSEWHERE = re.compile(r"\bpc\b|\bwindows\b|\bsteam\b|epic games", re.I)
# Xbox Store availableOn flags that would put GTA VI's cloud play on PCs, browsers or handhelds (plan S6, Dec 23: other
# cloud games carry "XCloud", usually with "PC" and "Handheld"; GTA VI has CloudStreamableOnSamsungTV,
# CloudStreamableOnConsole, XboxSeriesX)
PC_CLOUD_FLAGS = {"XCloud", "PC", "Handheld"}
PLAY_WITH = re.compile(r"\bPlay with (.{3,240}?) Capabilities\b")
PC_PLAY_WITH = re.compile(r"\bpc\b|\bwindows\b|handheld|browser", re.I)


def buy_block(text):
    """The text of Rockstar's GTA VI buy section: from the first "Buy Now" to "Scroll for more content" (or the first
    trailer button), at most 800 characters. None when the page has no "Buy Now" (layout changed: unavailable)."""
    m = re.search(r"\bbuy now\b", text or "", re.I)
    if not m:
        return None
    rest = text[m.start():m.start() + 800]
    end = re.search(r"scroll for more content|\bwatch\b", rest, re.I)
    return rest[:end.start()] if end else rest


def platforms_in(block):
    return [name for name, rx in PLATFORM_NAMES if re.search(rx, block or "", re.I)]


def xbox_flags(html, product=XBOX_PRODUCT):
    """GTA VI's own availableOn list from the store page's embedded product data (window.__PRELOADED_STATE__ ->
    core2.products.productSummaries[product]). None when it can't be found: never guessed from the page text, which
    lists other games' cards and the site's own "Windows" / "XBOX on PC" menus."""
    m = re.search(r"window\.__PRELOADED_STATE__\s*=\s*", html or "")
    if not m:
        return None
    try:
        state, _ = json.JSONDecoder().raw_decode(html, m.end())
        flags = state["core2"]["products"]["productSummaries"][product]["availableOn"]
    except (ValueError, KeyError, TypeError):
        return None
    return [str(f) for f in flags] if isinstance(flags, list) else None


def _read(url):
    """(text, read day, problem): a fresh read through sourcecheck (logged like every source read)."""
    from . import sourcecheck
    try:
        rec, txt = sourcecheck.page_text(url, refresh=True)
    except Exception as e:  # noqa: BLE001 - a failed read is "unavailable", never a crash or "no change"
        return "", None, type(e).__name__
    if not txt:
        return "", None, rec.get("status") or "no text"
    return txt, sourcecheck.read_day(rec), None


def _raw(url):
    """(html, problem): the raw page for the store's embedded product data (page_text keeps only the visible text)."""
    from . import sourcecheck
    try:
        code, body, rc = sourcecheck.fetch_raw(url)
    except Exception as e:  # noqa: BLE001
        return "", type(e).__name__
    status = sourcecheck.classify(code, body, rc)
    return (body, None) if status == "readable" else ("", status)


def pc_status(prev=None, now=None):
    """Read Rockstar's GTA VI page and the Xbox Store's GTA VI listing; compare with "no PC version".
    Returns the record saved as patches.json["pc"]: {checked, rockstar_platforms, xbox_cloud_flags, status, ...}.
    status: "no change" (both read, no PC anywhere), "change" (PC / Windows / Steam / Epic in Rockstar's buy block, a
    PC/handheld/browser cloud flag or play-with entry at Xbox) or "unavailable" (a read failed: never "no change")."""
    prev = prev if isinstance(prev, dict) else {}
    now = (now or dt.datetime.now(ET)).astimezone(ET)
    rec = {"checked": now.isoformat(timespec="minutes"), "rockstar_platforms": None, "xbox_cloud_flags": None,
           "xbox_play_with": None, "status": "unavailable", "changes": [], "leads": [], "problems": []}
    text, r_day, why = _read(ROCKSTAR_VI)
    block = buy_block(text) if text else None
    if why:
        rec["problems"].append(f"Rockstar GTA VI page not read ({why})")
    elif block is None:
        rec["problems"].append("Rockstar GTA VI page has no 'Buy Now' block (layout changed: read it)")
    else:
        names = platforms_in(block)
        if not names:
            rec["problems"].append("Rockstar buy block names no platform (layout changed: read it)")
        else:
            rec["rockstar_platforms"], rec["rockstar_read"] = names, r_day
            pc = [n for n in names if n in PC_PLATFORMS]
            if pc:
                rec["changes"].append(f"Rockstar's GTA VI buy block now names {', '.join(pc)} ({ROCKSTAR_VI})")
        other = PC_ELSEWHERE.findall(text.replace(block, " "))
        if other:
            rec["leads"].append(f"Rockstar's GTA VI page mentions {sorted({o.lower() for o in other})} outside the "
                                f"buy block ({ROCKSTAR_VI}): read it")
    xtext, x_day, why = _read(XBOX_STORE)
    if why:
        rec["problems"].append(f"Xbox Store GTA VI page not read ({why})")
    else:
        m = PLAY_WITH.search(xtext)
        if m:
            rec["xbox_play_with"] = m.group(1).strip()
            if PC_PLAY_WITH.search(rec["xbox_play_with"]):
                rec["changes"].append(f"Xbox Store 'Play with' list now reads: {rec['xbox_play_with']} ({XBOX_STORE})")
    html, why = _raw(XBOX_STORE)
    flags = xbox_flags(html) if html else None
    if why:
        rec["problems"].append(f"Xbox Store product data not read ({why})")
    elif flags is None:
        rec["problems"].append("Xbox Store product data has no availableOn list for GTA VI (layout changed: read it)")
    else:
        rec["xbox_cloud_flags"], rec["xbox_read"] = flags, x_day or now.date().isoformat()
        pc = sorted(set(flags) & PC_CLOUD_FLAGS)
        if pc:
            rec["changes"].append(f"Xbox Store now flags GTA VI for {', '.join(pc)} (cloud play beyond TVs and consoles?) "
                                  f"({XBOX_STORE})")
    last = prev.get("last_ok") if isinstance(prev.get("last_ok"), dict) else {}
    if rec["changes"]:
        rec["status"] = "change"
        rec["change_since"] = prev.get("change_since") if prev.get("status") == "change" else now.date().isoformat()
    elif not rec["problems"]:
        rec["status"] = "no change"
    if not rec["problems"]:  # a complete read (every page and the store data): the new "last complete read"
        if last.get("xbox_cloud_flags") and last["xbox_cloud_flags"] != rec["xbox_cloud_flags"]:
            plus = sorted(set(rec["xbox_cloud_flags"]) - set(last["xbox_cloud_flags"]))
            minus = sorted(set(last["xbox_cloud_flags"]) - set(rec["xbox_cloud_flags"]))
            rec["leads"].append(f"Xbox cloud flags changed since {last.get('date')}: "
                                + ", ".join([f"+{f}" for f in plus] + [f"-{f}" for f in minus])
                                + " (the cloud lines on the PC and where-to-play pages may need an update after a re-read)")
        rec["last_ok"] = {"date": now.date().isoformat(), "status": rec["status"],
                          "rockstar_platforms": rec["rockstar_platforms"], "xbox_cloud_flags": rec["xbox_cloud_flags"]}
    elif last:
        rec["last_ok"] = last  # the last complete read, kept with its own date (never shown as today's)
    return rec


def pc_listed(rec):
    """True when the newest complete read had a PC name in Rockstar's buy block (an official PC version exists)."""
    rec = rec if isinstance(rec, dict) else {}
    names = rec.get("rockstar_platforms") or (rec.get("last_ok") or {}).get("rockstar_platforms") or []
    return bool(set(names) & PC_PLATFORMS)


def pc_lines(rec, handled=None):
    """The PC STATUS / PC OFFICIAL CHANGE / PC STATUS unavailable lines for one pc_status() record. handled: the "pc" row
    saved by `python -m studio.officialwatch handled pc "what was done"`; only a change it doesn't list speaks up again."""
    out, known = [], set((handled or {}).get("changes") or [])
    if known and rec.get("changes") and set(rec["changes"]) <= known:
        out.append(f"PC STATUS: the official change is handled since {handled.get('date')} ({handled.get('note')})")
    for c in [c for c in rec.get("changes") or [] if c not in known]:
        out.append(f"PC OFFICIAL CHANGE: {c} -> re-read Rockstar, PlayStation and the Xbox Store directly, list the "
                   f"tracked pages and episodes ({PC_READINESS}); no Short until verified")
    if rec.get("status") == "no change":
        out.append(f"PC STATUS (official, read {rec.get('rockstar_read') or rec['checked'][:10]}): Rockstar lists "
                   f"{', '.join(rec['rockstar_platforms'])}; Xbox cloud flags: {', '.join(rec['xbox_cloud_flags'])}"
                   " -> QUIET")
    elif rec.get("status") == "unavailable":
        last = rec.get("last_ok") or {}
        out.append("PC STATUS: unavailable (" + "; ".join(rec.get("problems") or ["read failed"]) + ")"
                   + (f"; last complete read {last.get('date')}: {last.get('status')}" if last else "")
                   + " -> not 'no change': re-run or read the pages by hand")
    if rec.get("status") == "change":
        out += [f"  (also unavailable: {p})" for p in rec.get("problems") or []]
    for ld in rec.get("leads") or []:
        out.append(f"PC LEAD (official page, read it): {ld}")
    return out
STOP = {"gta", "the", "and", "for", "with", "new", "patch", "update", "updates", "notes", "title", "hotfix", "fixes",
        "fixed", "rockstar", "games", "game", "after", "from", "this", "that", "your", "what", "how", "now", "out", "vi",
        "first", "live", "address", "fans", "complaints", "players", "issues", "issue", "bugs", "changes", "latest",
        "here", "every", "more", "list", "full", "today", "week", "release", "version", "console", "consoles", "where",
        "there", "about", "finally", "major", "official", "releases", "patchnotes", "xbox", "series", "ps5", "small", "biggest", "brings", "adds", "removes", "officially"}


def fetch(q, lang="en"):
    """Google News RSS, last 7 days (same feed as studio.radar, longer window). lang "es" = the Mexico edition."""
    import email.utils
    import urllib.request
    import xml.etree.ElementTree as ET
    url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
        {"q": f"{q} when:7d", **({"hl": "es-419", "gl": "MX", "ceid": "MX:es-419"} if lang == "es" else
                                 {"hl": "en-US", "gl": "US", "ceid": "US:en"})})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
        root = ET.fromstring(r.read())
    out = []
    for it in root.iter("item"):
        title = it.findtext("title") or ""
        out.append({"title": title.rsplit(" - ", 1)[0], "link": it.findtext("link"),
                    "source": it.findtext("source") or (title.rsplit(" - ", 1)[-1] if " - " in title else ""),
                    "when": email.utils.parsedate_to_datetime(it.findtext("pubDate")) if it.findtext("pubDate") else None})
    return out


def topic_words(t):
    return {w for w in re.findall(r"[a-z0-9']+", t.lower()) if len(w) > 4 and w not in STOP}


def booked(days=21, now=None):
    now = now or dt.date.today()
    q = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text()).get("items", [])
    out = []
    for it in q:
        for lang in ("en", "es"):
            s = it.get(lang)
            if isinstance(s, list) and now.isoformat() <= s[0] <= (now + dt.timedelta(days=days)).isoformat():
                out.append((s[0], s[1], lang, it["slug"]))
    return sorted(set(out))


def affected(headline, items, guides):
    w = topic_words(headline)
    hits = []
    for date, time, lang, slug in items:
        try:
            ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
        except (OSError, ValueError):
            continue
        text = " ".join([slug.replace("-", " "), ep.get("short_title") or "", json.dumps(ep.get("short") or [])])
        if w & topic_words(text):
            hits.append(f"Short {slug} ({lang} {date} {time})")
    for g in guides:
        if w & topic_words(g.stem.replace("-", " ")):
            hits.append(f"guide {g.stem}")
    return hits


def main(argv=None):
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in argv or ()):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in argv) else 2)
    store = json.loads(STORE.read_text()) if STORE.exists() else {"versions": [], "headlines": []}
    try:  # Dec 23: first, so the noise rule knows whether an official PC version exists
        pc = pc_status(store.get("pc"))
    except Exception as e:  # noqa: BLE001 - the PC check must never stop the patch watch
        prev = store.get("pc") if isinstance(store.get("pc"), dict) else {}
        pc = {"checked": dt.datetime.now(ET).isoformat(timespec="minutes"), "rockstar_platforms": None,
              "xbox_cloud_flags": None, "status": "unavailable", "changes": [], "leads": [],
              "problems": [f"PC check failed ({type(e).__name__})"],
              **({"last_ok": prev["last_ok"]} if isinstance(prev.get("last_ok"), dict) else {})}
    official_pc = pc_listed(pc)
    seen_v = set(store["versions"])
    # Dec 23: noise titles are never stored (they can name unofficial projects or people); older stored ones go.
    # Dec 23 review: the store keeps the order titles were first seen (old ones, then tonight's in feed order; the
    # newest 600). The old alphabetical cut (sorted(...)[-300:]) dropped a new title that sorts before "GTA 6 Update..."
    # the moment it was saved, so the same PC LEAD printed every night it stayed in the 7-day feed. Accepted by the main
    # chat: this also stops repeat NEW PATCH HEADLINE lines for early-sorting patch titles (each title prints once).
    old_h = list(dict.fromkeys(h for h in store["headlines"] if not pc_noise(h, official_pc)))
    seen_h, added_h = set(old_h), []

    def remember(title):
        if title not in seen_h:
            seen_h.add(title)
            added_h.append(title)
    items, guides = booked(), sorted((ROOT / "site" / "guides").glob("*.json"))
    new, leads, pc_leads, noise = [], [], [], set()
    for q, lang in [(q, "en") for q in QUERIES] + [(q, "es") for q in QUERIES_ES]:
        try:
            rows = fetch(q, lang) if lang != "en" else fetch(q)
        except Exception as e:  # noqa: BLE001 - a failed feed must not stop the nightly run
            print(f"patchwatch: feed '{q}' failed ({type(e).__name__})")
            continue
        for r in rows:
            t = r["title"]
            if t in seen_h or not GAME.search(t):
                continue
            if pc_noise(t, official_pc):  # Dec 23: before the patch branch; counted only, never printed or stored
                noise.add(t)
                continue
            lead_pc = pc_lead(t)
            if lead_pc and t not in {x[0] for x in pc_leads}:
                pc_leads.append((t, r.get("source"), r.get("when")))
            if online_lead(t):
                remember(t)
                leads.append((t, r.get("source"), r.get("when")))
                continue
            if lead_pc and not PATCHY.search(t):
                remember(t)
                continue
            if not PATCHY.search(t):
                continue
            remember(t)
            vs = {v.lower().lstrip("0") for v in VERSION.findall(t)}
            fresh = vs - seen_v
            seen_v |= vs
            new.append((t, r.get("source"), r.get("link"), sorted(fresh), r.get("when")))
    for t, src, link, fresh, when in new:
        hits = affected(t, items, guides)
        print(f"NEW PATCH HEADLINE{' ' + ', '.join(fresh) if fresh else ''}: {t} ({src}, "
              f"{when.date() if when else 'date ?'})")
        for h in hits[:12]:
            print(f"  re-check: {h}")
    for t, src, when in leads[:5]:
        print(f"ONLINE LEAD (headline only, not a fact): {t} ({src}, {when.date() if when else 'date ?'}) -> report only; "
              f"the main chat reads Rockstar Newswire / Take-Two directly before anything changes ({READINESS})")
    if len(leads) > 5:
        print(f"  ... {len(leads) - 5} more online headlines")
    handled = store.get("handled") if isinstance(store.get("handled"), dict) else {}
    for line in pc_lines(pc, handled.get("pc")):  # Dec 23 (decision pc-coverage-dec23)
        print(line)
    from . import officialwatch  # Dec 24 (decision brand-lanes-dec24): Rockstar's Newswire + rules, the single-player line
    try:
        official = officialwatch.status(store.get("official"))
        for line in officialwatch.lines(official, handled):
            print(line)
        store["official"] = official
    except Exception as e:  # noqa: BLE001 - never stops the patch watch; never "no change"
        print(f"OFFICIAL WATCH unavailable: {type(e).__name__} -> not 'no change': python -m studio.officialwatch")
    for t, src, when in pc_leads[:5]:
        print(f"PC LEAD (headline only, not a fact): {t} ({src}, {when.date() if when else 'date ?'}) -> report only; "
              f"verify on Rockstar's / Take-Two's own pages before anything changes; never state it as a fact "
              f"({PC_READINESS})")
    if len(pc_leads) > 5:
        print(f"  ... {len(pc_leads) - 5} more PC headlines")
    if noise:
        print(f"PC NOISE: {len(noise)} unofficial-port/takedown headlines in the last 7 days (never content; never name "
              "or link) -> QUIET")
    if not new:
        print("QUIET: no new GTA 6 patch headlines in the last 7 days")
    store["versions"], store["headlines"] = sorted(seen_v), (old_h + added_h)[-600:]
    store["checked"] = dt.datetime.now().isoformat(timespec="minutes")
    # the headline PC LEADs printed tonight (each prints once), so studio.brief can count them: leads, never facts
    pc["headline_leads"] = [{"title": t, "source": src, "date": when.date().isoformat() if when else None}
                            for t, src, when in pc_leads[:10]]
    store["pc"] = pc
    STORE.write_text(json.dumps(store, indent=1, ensure_ascii=False))
    # Dec 8: a newer GTA 6 version in the headlines than on our patch-notes pages = the website is behind (lead only:
    # the notes still need 2+ sources before the pages change)
    from .site_stale import patch_version_warnings
    for w in patch_version_warnings(ROOT):
        print(f"SITE BEHIND: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
