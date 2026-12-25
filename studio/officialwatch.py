"""Official watch (owner Dec 24, decision brand-lanes-dec24: "add computer for when it comes in computer, when it goes
online, tips and mods"): what the game's own makers publish about GTA VI on PC, GTA VI online and mods, read every night.

    python -m studio.officialwatch                        # read now and print; saves nothing
    python -m studio.officialwatch handled <key> "what was done"   # stop repeating one alert (key = article id or "pc")

Runs inside `python -m studio.patchwatch` (2:04 AM ET, free, report only), which stores the result in
content/learn/patches.json["official"]. Three reads:
- Rockstar's Newswire (a JavaScript page: a plain fetch gets an empty shell, the installed Chromium renders it, no
  account, no cost). A new article about GTA VI whose title names PC, online, multiplayer, mods or a beta prints
  `OFFICIAL NEWS`; any other new article prints one short `NEWSWIRE new` line.
- The sentence "Grand Theft Auto VI is a single-player experience" on PlayStation's and Xbox's own GTA VI pages: when it
  disappears, `ONLINE OFFICIAL SIGN` (a reason to read Rockstar's page, not proof).
- The date printed on Rockstar's Mod Guidelines and Terms of Service: a new date prints `RULES CHANGED` (re-read before any
  mods or ban video goes out).

An alert repeats every night until someone marks it handled, so one missed night never loses an announcement. A page that
can't be read is "unavailable", never "no change". Nothing here is a fact for a video by itself: the main chat
reads the article itself first (docs/GTA6-PC-READINESS.md, docs/GTA6-ONLINE-READINESS.md).
"""
import datetime as dt
import html as _html
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "patches.json"
ET = ZoneInfo("America/New_York")
SITE = "https://www.rockstargames.com"
NEWSWIRE = SITE + "/newswire"
RULES = {"mod guidelines": SITE + "/community-resources/mod-guidelines", "terms of service": SITE + "/legal"}
SINGLE = {"PlayStation": "https://www.playstation.com/en-us/games/grand-theft-auto-vi/",
          "Xbox": "https://www.xbox.com/en-US/games/grand-theft-auto-vi"}
SINGLE_LINE = re.compile(r"grand theft auto vi is a single[- ]player experience", re.I)
GTA6 = re.compile(r"\bgta ?(?:6|vi)\b|grand theft auto (?:6|vi)\b", re.I)
TOPIC = re.compile(r"\bpcs?\b|\bwindows\b|\bsteam\b|epic games store|rockstar games launcher|\bonline\b|multiplayer|co-?op\b|"
                   r"\bbeta\b|\bmods?\b|modding|creator platform|system requirements|cross-?play|roleplay", re.I)
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = re.compile(rf"\b(?:{MONTHS}) \d{{1,2}}, 20\d\d\b")
CARD = re.compile(r'(?s)<a\b[^>]*href="(/newswire/article/([0-9a-z]+)/[^"]*)"[^>]*>(.*?)</a>')
KEEP = 300  # article ids remembered


def browser():
    """The Chromium already installed here, or None (then every rendered page is "unavailable")."""
    for p in (os.environ.get("VR_CHROMIUM"), "/opt/pw-browsers/chromium"):
        if p and Path(p).exists():
            return p
    return None


def render(url, seconds=45):
    """The page after its scripts ran (headless Chromium, no profile, no sign-in). Raises when it can't."""
    exe = browser()
    if not exe:
        raise RuntimeError("no Chromium here")
    r = subprocess.run([exe, "--headless", "--no-sandbox", "--disable-gpu", "--virtual-time-budget=15000", "--dump-dom",
                        url], capture_output=True, text=True, errors="ignore", timeout=seconds)
    if r.returncode or len(r.stdout) < 2000:
        raise RuntimeError(f"browser gave {len(r.stdout)} characters (exit {r.returncode})")
    return r.stdout


def text_of(page):
    page = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", page)
    return re.sub(r"\s+", " ", _html.unescape(re.sub(r"<[^>]+>", " ", page))).strip()


def articles(page):
    """[{id, date, game, title, url}] from the Newswire's own cards, in page order (newest first after the pinned one)."""
    out, seen = [], set()
    for href, key, inner in CARD.findall(page):
        words = text_of(inner)
        m = DATE.search(words)
        title = re.search(r"(?s)<h\d[^>]*>(.*?)</h\d>", inner)
        if key in seen or not m or not title:
            continue
        seen.add(key)
        out.append({"id": key, "date": dt.datetime.strptime(m.group(0), "%B %d, %Y").date().isoformat(),
                    "game": words[:m.start()].strip(), "title": text_of(title.group(1)), "url": SITE + href})
    return out


def matters(a):
    """An official post about GTA VI on PC, online or mods (the game's name may be in the label or in the title)."""
    return bool(GTA6.search(f"{a.get('game', '')} {a.get('title', '')}") and TOPIC.search(a.get("title", "")))


def rules_date(page):
    m = DATE.search(text_of(page))
    return dt.datetime.strptime(m.group(0), "%B %d, %Y").date().isoformat() if m else None


def _page_text(url):
    from . import sourcecheck
    rec, txt = sourcecheck.page_text(url, refresh=True)
    if not txt:
        raise RuntimeError(rec.get("status") or "no text")
    return txt


def status(prev=None, now=None, rendered=render, text=_page_text):
    """One nightly record. The first good read of each page is the baseline (nothing is "new" yet)."""
    prev = prev if isinstance(prev, dict) else {}
    now = (now or dt.datetime.now(ET)).astimezone(ET)
    rec = {"checked": now.isoformat(timespec="minutes"), "new": [], "problems": [],
           "alerts": [a for a in prev.get("alerts") or [] if isinstance(a, dict) and a.get("key")],
           "seen": list(prev.get("seen") or []), "single_player": dict(prev.get("single_player") or {}),
           "rules": dict(prev.get("rules") or {}), "last_news": prev.get("last_news")}
    from concurrent.futures import ThreadPoolExecutor

    def alert(key, words):
        if key not in {a["key"] for a in rec["alerts"]}:
            rec["alerts"].append({"key": key, "since": now.date().isoformat(), "text": words})

    def attempt(job):
        fn, url = job
        try:
            return fn(url), None
        except Exception as e:  # noqa: BLE001 - a failed read is "unavailable", never a crash or "no change"
            return None, str(e)[:120] or type(e).__name__
    jobs = {"newswire": (rendered, NEWSWIRE), **{k: (rendered, u) for k, u in RULES.items()},
            **{k: (text, u) for k, u in SINGLE.items()}}
    with ThreadPoolExecutor(3) as ex:
        got = dict(zip(jobs, ex.map(attempt, jobs.values())))
    page, why = got["newswire"]
    rows = articles(page) if page else []
    if not rows:
        rec["problems"].append(f"Rockstar Newswire not read ({why or 'no articles found: layout changed, read it'})")
    else:
        lost = set(re.findall(r"/newswire/article/([0-9a-z]+)/", page)) - {a["id"] for a in rows} - set(rec["seen"])
        if lost:  # Dec 25 (review R5): a card in a new shape is reported, never dropped in silence
            rec["problems"].append(f"{len(lost)} Newswire post(s) could not be read ({', '.join(sorted(lost)[:3])}): open {NEWSWIRE}")
        first = not rec["seen"]
        fresh = [a for a in rows if a["id"] not in rec["seen"]]
        for a in fresh:
            if matters(a):  # also on the first read: it could be out already
                alert(a["id"], f"OFFICIAL NEWS (Rockstar Newswire {a['date']}): {a['title']} ({a['url']}) -> read the "
                      "article itself, then docs/GTA6-PC-READINESS.md or docs/GTA6-ONLINE-READINESS.md")
        rec["new"] = [] if first else [a for a in fresh if not matters(a)]
        rec["seen"] = (rec["seen"] + [a["id"] for a in fresh])[-KEEP:]
        rec["last_news"] = max(a["date"] for a in rows)
    for who in SINGLE:
        txt, why = got[who]
        if not txt or not GTA6.search(txt):
            rec["problems"].append(f"{who}'s GTA VI page not read ({why or 'the game is not on it'})")
            continue
        has, old = bool(SINGLE_LINE.search(txt)), (rec["single_player"].get(who) or {}).get("line")
        if not has and old is not False:
            alert(f"single-player-{who.lower()}-{now.date().isoformat()}",
                  f"ONLINE OFFICIAL SIGN: {who}'s GTA VI page {'no longer says' if old else 'does not say'} it is a single-player experience "
                  f"({SINGLE[who]}): read it and Rockstar's Newswire; a sign, not proof")
        rec["single_player"][who] = {"line": has, "read": now.date().isoformat()}
    for name in RULES:
        page, why = got[name]
        day = rules_date(page) if page else None
        if not day:
            rec["problems"].append(f"Rockstar's {name} not read ({why or 'no date found'})")
            continue
        old = (rec["rules"].get(name) or {}).get("dated")
        if old and old != day:
            alert(f"rules-{name.replace(' ', '-')}-{day}",
                  f"RULES CHANGED: Rockstar's {name} are now dated {day} (were {old}): re-read them before any mods or "
                  f"ban video goes out ({RULES[name]})")
        rec["rules"][name] = {"dated": day, "read": now.date().isoformat()}
    return rec


def lines(rec, handled=None):
    handled = handled or {}
    out = [f"{a['text']} [since {a.get('since')}; when done: python -m studio.officialwatch handled {a['key']} \"what was "
           "done\"]" for a in rec.get("alerts") or [] if a["key"] not in handled]
    out += [f"NEWSWIRE new: {a['date']} {a['title']}" for a in rec.get("new") or []]
    out += [f"OFFICIAL WATCH unavailable: {p} -> not 'no change'" for p in rec.get("problems") or []]
    if not out:
        gone = [who for who, v in (rec.get("single_player") or {}).items() if not v.get("line")]
        out = [f"OFFICIAL WATCH: Rockstar's Newswire read (newest post {rec.get('last_news')}), nothing about GTA VI on PC, "
               f"online or mods; " + (f"{' and '.join(gone)}: no single-player sentence on the page (handled)" if gone else
                                      "PlayStation and Xbox still say single-player") + "; rules unchanged -> QUIET"]
    return out


def mark_handled(key, note, path=None):
    path = Path(path or STORE)
    store = json.loads(path.read_text())
    row = {"date": dt.datetime.now(ET).date().isoformat(), "note": note}
    if key == "pc":  # exactly tonight's PC changes: a later, different change speaks up again
        row["changes"] = list((store.get("pc") or {}).get("changes") or [])
    store.setdefault("handled", {})[key] = row
    path.write_text(json.dumps(store, indent=1, ensure_ascii=False))
    return store["handled"][key]


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["handled"] and len(argv) == 3 and argv[2].strip():
        print(f"handled {argv[1]}: {mark_handled(argv[1], argv[2].strip())}")
        return 0
    if argv:
        print(__doc__)
        return 0 if argv[0] in ("-h", "--help") else 2
    store = json.loads(STORE.read_text()) if STORE.exists() else {}
    for ln in lines(status(store.get("official")), store.get("handled")):
        print(ln)
    return 0


if __name__ == "__main__":
    sys.exit(main())
