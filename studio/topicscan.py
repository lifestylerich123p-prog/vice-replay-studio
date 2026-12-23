"""Daily topic discovery (owner Nov 28: "a daily research process that discovers new content opportunities").

    python -m studio.topicscan          # updates content/learn/topic-backlog.json, prints recurring uncovered questions

Free sources that answer from this environment: YouTube search suggestions (EN + ES question patterns), our own
comments (content/learn/comments.json) and the questions in comment-insights files. Reddit, Google Trends and Google
web autocomplete are blocked here (checked Nov 28): not used, not faked. Each phrase is checked against what we
already have (episodes, site guides, map pins): covered phrases are dropped, uncovered ones go to the backlog with the
days and sources they were seen in. "Recurring" = seen on 2+ days or from 2+ sources. Leak/GTA 5/Online-money phrases
are ignored. The backlog is a research list: nothing is produced before facts are verified (map-candidates.json gate).
"""
import datetime as dt
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
OUT = LEARN / "topic-backlog.json"
# Dec 23 (owner: track GTA 6 on PC, decision pc-coverage-dec23): the PC how-to questions ("how to play gta 6 on pc",
# Remote Play from your own console); allowed formats only, so the piracy/port intents are filtered in SKIP below.
# The Remote Play seeds start with a question word: collect() keeps only QUESTION matches, and completions of a bare
# "gta 6 remote play" ("... pc", "... lag") almost never contain one
SEEDS = {"en": ["gta 6 where is", "gta 6 how to", "gta 6 how do you", "gta 6 can you", "gta 6 location",
                "how to play gta 6 on pc", "how to remote play gta 6", "can you remote play gta 6"],
         "es": ["gta 6 donde esta", "gta 6 como", "gta 6 se puede", "gta 6 donde encontrar", "gta 6 ubicacion",
                "como jugar gta 6 en pc"]}
EXPAND = {"en": ["gta 6 where is", "gta 6 how to"], "es": ["gta 6 donde esta", "gta 6 como"]}
SKIP = re.compile(r"leak|filtrad|vazam|gta 5|gta v\b|gta online|shark card|money glitch|mod menu|download|descargar|"
                  r"release date|fecha de lanzamiento|price|precio|trailer|pc version|"
                  # no story spoilers (channel rule): endings, who lives/dies, character fates
                  r"ending|final|\bsave [a-z]+|\bkill [a-z]+|\bdies?\b|\bdeath\b|muere|muerte|salvar a|matar a|"
                  # news / pre-launch speculation, not player questions
                  r"delay|retras|pre.?order|preorder|reserv|\bwill\b|\brdr\s?2\b|red dead|announce|"
                  # advertiser-unfriendly or off-limits topics
                  r"drug|droga|cheat on|porn|nude|desnud|strip|"
                  # Dec 23 (pc-coverage-dec23): unofficial PC ports, emulators, piracy, scam launchers and "no console /
                  # free" intents are never content. Never a bare free/key/download (in-game "free garage", "key
                  # location"), and narrowed where a plain word is also in-game: Port Gellhorn is a Leonida place,
                  # "crack the vault/safe" is a heist step, "recompensa" is a reward, "several"/"primavera" hold "vera"
                  r"\bemula|vodka|\bports?\b(?!\s+gellhorn)|\brecomp(?!ens)|"
                  r"\bcrack(?:ed|s)?\s+(?:gta|grand theft|pc|version|download|status)\b|"
                  r"\b(?:pc|gta ?(?:6|vi))\s+crack(?:ed)?\b(?!\s+(?:the|a|an|vault|safe)\b)|\bcracked\b|"
                  r"torrent|repack|fitgirl|cyber ?leek|pivigames|\bapk\b|without (a )?console|sin consola|"
                  r"sin (la )?(ps5|xbox)|\bpc\b.*\b(free|gratis)\b|\b(free|gratis)\b.*\bpc\b|requirements? (leak|prediction)|"
                  r"americas launcher|\bvey?ra\b|\bvieyra\b|mapcity|"
                  # Dec 23 review: no-console variants (EN like ES), installing on PC, "get/play GTA 6 for free" (never
                  # "free roam", "free car" or "dinero gratis"), unofficial streaming clients/capture apps, the Spanish
                  # crack forms. "gta 6 how to install", "ps5 ssd install" and "install mods" stay allowed
                  r"without (?:a |the |your |an )?(?:console|ps5|xbox|playstation)\b|\binstal(?:l|ar)\w*\b.*\bpc\b|"
                  r"\bpc\b.*\binstal(?:l|ar)\w*|"
                  r"\b(?:get|play|download|tener|conseguir|jugar)\s+gta ?(?:6|vi)\s+(?:for free|free(?!\s+roam)|gratis)\b|"
                  r"\bgta ?(?:6|vi)\s+(?:for free|gratis)\b|chiaki|cyberlink|capturadora|pengvin|\blarp\b|crackea", re.I)
QUESTION = re.compile(r"\bwhere\b|\bhow (to|do)\b|\bcan you\b|\blocation\b|d[oó]nde|c[oó]mo (se |conseguir|"
                      r"hacer|ganar|encontrar|comprar|robar|vender|desbloquear|entrar|subir|cambiar|guardar|pasar|jugar)|"
                      r"se puede|ubicaci[oó]n", re.I)
# Dec 23 (pc-coverage-dec23): "gta6" is as generic as "gta 6" ("how to play gta6 on pc" = "play pc"); "pc" is the one
# short token kept (it used to drop out as a 2-letter word, leaving "play" covered by any Remote Play text)
GENERIC = {"gta", "gta6", "6", "vi", "where", "is", "how", "to", "do", "you", "can", "the", "a", "in", "de", "en", "el", "la",
           "los", "las", "donde", "dónde", "esta", "está", "como", "cómo", "se", "puede", "encontrar", "ubicacion",
           "ubicación", "location", "find", "get", "un", "una", "y", "and", "of", "on", "for", "con", "para", "i"}


def suggest(q, lang):
    u = "https://suggestqueries.google.com/complete/search?" + urllib.parse.urlencode(
        {"client": "youtube", "ds": "yt", "q": q, "hl": lang})
    raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}),
                                 timeout=15).read().decode("utf-8", "ignore")
    return [x[0] for x in json.loads(raw[raw.find("(") + 1:raw.rfind(")")])[1]]


def core(phrase):
    return " ".join(w for w in re.findall(r"[a-záéíóúñü0-9']+", phrase.lower()) if w not in GENERIC)


BOTH = frozenset({"en", "es"})


def known_text():
    """Everything we already cover, as (text, languages): episode slugs/titles, site guide slugs/titles, map pin names.
    Dec 23 (upgrade scan TOPIC-1): each text carries the channel language(s) it covers (studio.oppscore.episode_langs:
    a Spanish-only episode covers only Spanish), so an English question isn't 'covered' by a Spanish Short alone
    ('meditate' was covered only through gta6-meditar-lugares-es, which has no English upload)."""
    from .oppscore import episode_langs
    langs = episode_langs(ROOT / "episodes")
    texts = []
    for f in (ROOT / "episodes").glob("*.json"):
        try:
            ep = json.loads(f.read_text())
        except ValueError:
            continue
        texts.append((" ".join([f.stem.replace("-", " "), ep.get("short_title") or "", ep.get("title") or "",
                                (ep.get("short_es") or {}).get("title") or ""]).lower(), frozenset(langs.get(f.stem) or BOTH)))
    for f in (ROOT / "site" / "guides").glob("*.json"):
        try:
            g = json.loads(f.read_text())
        except ValueError:
            continue
        lang = g.get("lang")
        texts.append((" ".join([f.stem.replace("-", " "), g.get("title", ""), g.get("h1", "")]).lower(),
                      frozenset({lang}) if lang in BOTH else BOTH))
    try:
        for p in json.loads((ROOT / "site" / "map-pins.json").read_text()).get("pins", []):
            texts.append((" ".join([p.get("at", ""), p.get("en", {}).get("t", "")]).lower(), frozenset({"en"})))
            texts.append((" ".join([p.get("at", ""), p.get("es", {}).get("t", "")]).lower(), frozenset({"es"})))
    except (OSError, ValueError):
        pass
    return texts


SHORT = {"pc"}  # Dec 23 (pc-coverage-dec23): short words that are topics; matched as whole words only ("npc" isn't "pc")


def _has(w, t):
    stem = w.rstrip("s")
    if w in SHORT or stem in SHORT:  # "pc" / "pcs": whole words, never inside "npc"
        return any(re.search(r"(?<![a-z0-9])" + re.escape(x) + r"(?![a-z0-9])", t) for x in {w, stem})
    return w in t or stem in t


def covered(c, texts, langs=None):
    """Covered when, in every language the question was seen in, one text holds all its words. A bare string in
    `texts` counts for both languages (the pre-Dec 23 shape)."""
    words = [w for w in c.split() if len(w) > 2 or w in SHORT]
    if not words:
        return True  # nothing specific left: not a topic
    pairs = [(t, BOTH) if isinstance(t, str) else (t[0], frozenset(t[1])) for t in texts]
    need = [x for x in (langs or ()) if x in BOTH] or [None]
    return all(any(all(_has(w, t) for w in words) for t, tl in pairs if lang is None or lang in tl)
               for lang in need)


def promotable(t):
    """Dec 23 (pc-coverage-dec23): a backlog topic marked "never_promote" (a reason string: scam, piracy or no-console
    intents such as "install vodka" or "free ps5") stays in the file as a record but is never listed as an open
    question, so it never moves to map-candidates.json, however often it recurs."""
    return not t.get("never_promote")


def collect(fetch=suggest, pause=0.15):
    found = []  # (phrase, lang, source)
    for lang, seeds in SEEDS.items():
        qs = list(seeds) + [f"{s} {ch}" for s in EXPAND[lang] for ch in "abcdefghijklmnoprstuvw"]
        for q in qs:
            try:
                for s in fetch(q, lang):
                    if QUESTION.search(s):  # player questions only, not generic "gta 6 ..." chatter
                        found.append((s, lang, "youtube-suggest"))
            except Exception:  # noqa: BLE001 - one failed lookup must not stop the scan
                continue
            time.sleep(pause)
    try:
        for c in json.loads((LEARN / "comments.json").read_text()):
            t = c.get("text", "")
            if "?" in t or re.search(r"\b(where|how|dónde|donde|cómo|como)\b", t, re.I):
                found.append((t[:120], "es" if re.search(r"[¿ñ]|dónde|cómo", t) else "en", "our-comments"))
    except (OSError, ValueError):
        pass
    for f in sorted(LEARN.glob("comment-insights-*.json"))[-1:]:
        # Dec 23 (upgrade scan TOPIC-3): the newest file was re-read on every run, so its lines piled up one "day" per
        # run (14 non-questions such as "who ate my fridge" RECURRING on 15 days). Each line now carries the file's own
        # date (update() counts a file once) and must be a player question, like the suggestions
        day = f.stem.split("comment-insights-")[-1]
        try:
            for q in json.loads(f.read_text()).get("questions", []):
                txt = q if isinstance(q, str) else q.get("text", "")
                if QUESTION.search(txt):
                    found.append((txt[:120], "es" if re.search(r"[¿ñ]|dónde|cómo", txt) else "en", "competitor-comments", day))
        except (OSError, ValueError, AttributeError):
            pass
    return found


INSIGHTS = "competitor-comments"


def _insight_files(t, dates):
    """The comment-insights files a topic was seen in (topics stored before Dec 23: its days that are file dates)."""
    return set(t.get("insight_files") or [d for d in t.get("days", []) if d in dates])


def update(found, today=None, texts=None):
    today = today or dt.date.today().isoformat()
    texts = texts if texts is not None else known_text()
    data = json.loads(OUT.read_text()) if OUT.exists() else {"topics": {}}
    topics = data["topics"]
    counted = set(data.get("insights_counted") or [])
    for item in found:
        phrase, lang, src = item[:3]
        day = item[3] if len(item) > 3 else today  # Dec 23 (TOPIC-3): a comment-insights line keeps its file's date
        if src == INSIGHTS and day in counted:
            continue  # that file was already counted on an earlier run
        if SKIP.search(phrase) or not re.search(r"gta|grand theft", phrase, re.I) and src == "youtube-suggest":
            continue
        c = core(phrase)
        if not c or covered(c, texts, [lang]):  # Dec 23 (TOPIC-1): a gap only where this language has no answer
            continue
        t = topics.setdefault(c, {"examples": [], "langs": [], "sources": [], "days": [], "first_seen": day,
                                  "hits": {}})
        t.setdefault("hits", {})
        t["hits"][day] = t["hits"].get(day, 0) + 1  # how many of the day's lookups surfaced it (popularity proxy)
        if phrase not in t["examples"] and len(t["examples"]) < 5:
            t["examples"].append(phrase)
        for k, v in (("langs", lang), ("sources", src), ("days", day)):
            if v not in t[k]:
                t[k].append(v)
        if src == INSIGHTS:
            t["insight_files"] = sorted(set(t.get("insight_files") or []) | {day})
        t["last_seen"] = max(t.get("last_seen") or day, day)
        t["recurring"] = len(t["days"]) >= 2 or len(t["sources"]) >= 2
    data["insights_counted"] = sorted(counted | {item[3] for item in found if len(item) > 3 and item[2] == INSIGHTS})
    dates = {f.stem.split("comment-insights-")[-1] for f in LEARN.glob("comment-insights-*.json")} | set(data["insights_counted"])
    for c, t in topics.items():  # a topic we have since covered drops out of the open list
        t["covered"] = covered(c, texts, t.get("langs"))
        if set(t.get("sources") or []) == {INSIGHTS}:  # Dec 23 (TOPIC-3): one file is one sighting, however often read
            t["recurring"] = len(_insight_files(t, dates)) >= 2
    data["updated"] = today
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False))
    return data


def main(argv=None):
    import argparse
    # Dec 23 (lesson L-topicscan-help-scans): `--help` used to run a real scan (main ignored its arguments) and rewrite
    # content/learn/topic-backlog.json; any argument is now parsed first, so --help and typos never scan.
    argparse.ArgumentParser(prog="python -m studio.topicscan",
                            description="Scan YouTube suggestions (EN/ES), our comments and competitor-comment questions "
                                        "into content/learn/topic-backlog.json (no options).").parse_args(argv)
    data = update(collect())
    open_ = {c: t for c, t in data["topics"].items() if not t.get("covered") and promotable(t)}
    today = data["updated"]
    rec = sorted(open_.items(), key=lambda kv: (-int(kv[1].get("recurring", False)), -kv[1].get("hits", {}).get(today, 0),
                                                -len(kv[1]["days"]), -len(kv[1]["sources"])))
    never = sum(1 for t in data["topics"].values() if not promotable(t))
    print(f"Backlog: {len(open_)} uncovered topics ({sum(1 for t in open_.values() if t.get('recurring'))} recurring)"
          + (f"; {never} marked never_promote (not listed)" if never else ""))
    for c, t in rec[:25]:
        print(f"{'RECURRING ' if t.get('recurring') else ''}{c} [{'/'.join(t['langs'])}; seen {t.get('hits', {}).get(today, 0)}x today; "
              f"{', '.join(t['sources'])}; "
              f"{len(t['days'])} day(s)] e.g. {t['examples'][0]}")


if __name__ == "__main__":
    sys.exit(main())
