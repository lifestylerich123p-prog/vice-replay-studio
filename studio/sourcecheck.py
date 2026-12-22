"""Direct source reads with machine-checked quotes (owner Dec 1, after allowing the research hosts: "Audit the affected
scheduled Shorts using directly inspected sources ... Verify source independence, document supporting evidence";
Autonomy 2.0 #5: "Four search summaries do not establish four independently verified sources. Read the original
sources when accessible").

A claim's evidence counts as read DIRECTLY only when the exact words we cite (`quote`) are found in the page text we
fetched ourselves. Nobody (a helper chat, a subagent, a tired main chat) can mark a source "direct" by typing it: the
tool fetches the page, checks the quote and only then writes checked "direct" + `quote_verified`.

    python -m studio.sourcecheck access [host ...]          # test hosts once; content/learn/research-access.json
    python -m studio.sourcecheck fetch <url>                 # status, title, dates, publisher; text cached in output/
    python -m studio.sourcecheck grep <url> <regex> [--ctx 220]   # matching passages (to find the exact words)
    python -m studio.sourcecheck quote <url> "<exact words>" # is it on the page? (exit 1 if not)
    python -m studio.sourcecheck episode <slug> [--apply]    # verify every evidence `quote`; --apply records results
    python -m studio.sourcecheck adopt <audit.json>... --apply   # merge a helper's audit file, then verify its quotes

Page text is cached under output/source-cache/ (not committed: other publishers' text stays out of the public repos);
content/learn/source-reads.jsonl keeps only metadata (url, status, title, publisher, dates, text hash).
Bot-protection pages (Cloudflare 403 challenges) are recorded as "bot-protected" and never worked around.
"""
import argparse
import datetime as dt
import hashlib
import html as htmlmod
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "output" / "source-cache"
READS = ROOT / "content" / "learn" / "source-reads.jsonl"
ACCESS = ROOT / "content" / "learn" / "research-access.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
# Evidence recorded as "direct" from this date on must carry a machine-checked quote (studio.sources enforces it)
PROOF_SINCE = "2026-12-01"


def today():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date().isoformat()


def host(url):
    return urlparse(url).netloc.lower()


def normalize(s):
    s = unicodedata.normalize("NFKC", htmlmod.unescape(str(s or "")))
    s = s.replace(" ", " ").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[‐-―−]", "-", s)
    s = re.sub(r"\s+", " ", s)
    return s.casefold().strip()


def classify(code, body, curl_rc=0):
    low = (body or "")[:6000].lower()
    if curl_rc in (56, 7, 35) or "agent proxy" in low or "no rule or network setting allows" in low:
        return "proxy-refused"
    if code == 403 and ("cloudflare" in low or "just a moment" in low or "attention required" in low or "cf-" in low):
        return "bot-protected"
    if code in (401, 403, 429):
        return "bot-protected" if code != 401 else "login-required"
    if code == 404:
        return "not-found"
    if 200 <= code < 300 and len(body or "") > 500:
        return "readable"
    return f"error-{code or curl_rc}"


def fetch_raw(url, timeout=30):
    r = subprocess.run(["curl", "-sL", "--compressed", "--max-time", str(timeout), "-A", UA,
                        "-H", "Accept-Language: en-US,en;q=0.9,es;q=0.8", "-o", "-", "-w", "\n%{http_code}", url],
                       capture_output=True, text=True, errors="ignore")
    body, _, code = r.stdout.rpartition("\n")
    return (int(code) if code.isdigit() else 0), body, r.returncode


def meta(html):
    """Title, publisher and dates from the page's own metadata (JSON-LD / meta tags)."""
    out = {}
    m = re.search(r"<title[^>]*>(.*?)</title>", html, re.S | re.I)
    out["title"] = re.sub(r"\s+", " ", htmlmod.unescape(m.group(1))).strip()[:200] if m else None
    for key, pats in (("published", [r'"datePublished"\s*:\s*"([^"]+)"', r'article:published_time"\s+content="([^"]+)"',
                                     r'content="([^"]+)"\s+property="article:published_time"']),
                      ("modified", [r'"dateModified"\s*:\s*"([^"]+)"', r'article:modified_time"\s+content="([^"]+)"',
                                    r'content="([^"]+)"\s+property="article:modified_time"']),
                      ("site", [r'og:site_name"\s+content="([^"]+)"', r'content="([^"]+)"\s+property="og:site_name"']),
                      ("author", [r'"author"\s*:\s*\{[^}]*?"name"\s*:\s*"([^"]+)"', r'name="author"\s+content="([^"]+)"'])):
        for p in pats:
            m = re.search(p, html, re.I)
            if m:
                out[key] = htmlmod.unescape(m.group(1))[:120]
                break
    return out


def text_of(html):
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        for t in soup(["script", "style", "noscript", "svg", "iframe"]):
            t.decompose()
        txt = soup.get_text(" ")
    except Exception:  # bs4 missing: crude fallback
        txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
        txt = re.sub(r"<[^>]+>", " ", txt)
    return re.sub(r"\s+", " ", htmlmod.unescape(txt)).strip()


def _cache_path(url):
    return CACHE / (hashlib.sha1(url.encode()).hexdigest()[:20] + ".txt")


def fetch(url, refresh=False, log=True):
    """{"url", "host", "http", "status", "title", "site", "published", "modified", "chars", "sha", "path"}; text cached."""
    p = _cache_path(url)
    mp = p.with_suffix(".json")
    if p.exists() and mp.exists() and not refresh:
        return json.loads(mp.read_text())
    code, body, rc = fetch_raw(url)
    status = classify(code, body, rc)
    rec = {"url": url, "host": host(url), "http": code, "status": status,
           "at": dt.datetime.now(dt.timezone.utc).isoformat()[:19] + "Z"}
    if status == "readable":
        txt = text_of(body)
        rec.update(meta(body))
        rec.update(chars=len(txt), sha=hashlib.sha256(txt.encode()).hexdigest()[:16])
        CACHE.mkdir(parents=True, exist_ok=True)
        p.write_text(txt)
        rec["path"] = str(p.relative_to(ROOT))
    CACHE.mkdir(parents=True, exist_ok=True)
    mp.write_text(json.dumps(rec, ensure_ascii=False))
    if log:
        with READS.open("a") as f:
            f.write(json.dumps({k: rec.get(k) for k in ("url", "host", "http", "status", "title", "site", "published",
                                                        "modified", "chars", "sha", "at")}, ensure_ascii=False) + "\n")
    return rec


def page_text(url, refresh=False):
    rec = fetch(url, refresh=refresh)
    if rec.get("status") != "readable":
        return rec, ""
    p = ROOT / rec["path"]
    if not p.exists():
        rec = fetch(url, refresh=True)
        p = ROOT / rec.get("path", "")
    return rec, (p.read_text() if p.exists() else "")


def has_quote(text, quote):
    """Exact words (case, quotes, dashes, spacing normalized); '...' splits a quote into fragments found in order."""
    t, q = normalize(text), normalize(quote)
    if not q or len(q) < 12:
        return False
    parts = [x.strip(" .") for x in re.split(r"\.\.\.|…|\[\.\.\.\]", q) if x.strip(" .")]
    pos = 0
    for part in parts:
        i = t.find(part, pos)
        if i < 0:
            return False
        pos = i + len(part)
    return True


def passages(text, pattern, ctx=220, limit=8):
    out = []
    for m in re.finditer(pattern, text, re.I):
        out.append(text[max(0, m.start() - ctx): m.end() + ctx])
        if len(out) >= limit:
            break
    return out


def verify_episode(slug, apply=False, root=ROOT, refresh=False):
    """Check every evidence item that carries a `quote`. With apply: found -> checked "direct", accessed today,
    quote_verified {at, sha}; not found -> quote_verified false (the claim keeps its old status). refresh=True reads
    every page again instead of the local cache (the outage fallback's re-check, Dec 22)."""
    path = root / "episodes" / f"{slug}.json"
    ep = json.loads(path.read_text())
    rows = []
    for ci, c in enumerate(ep.get("claims") or []):
        for e in c.get("evidence") or []:
            q = e.get("quote")
            if not q:
                continue
            rec, txt = page_text(e["url"], refresh=refresh)
            ok = bool(txt) and has_quote(txt, q)
            rows.append({"claim": ci, "url": e["url"], "status": rec.get("status"), "found": ok, "quote": q[:90]})
            if apply:
                if ok:
                    e["checked"] = "direct"
                    e["accessed"] = today()
                    e["quote_verified"] = {"at": today(), "sha": rec.get("sha")}
                    if rec.get("published") and not e.get("published"):
                        e["published"] = rec["published"][:10]
                else:
                    e["quote_verified"] = False
                    if e.get("checked") == "direct" and (e.get("accessed") or "") >= PROOF_SINCE:
                        e["checked"] = "search-summary"  # never leave an unproven "direct"
    if apply:
        path.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
    return rows


def _ckey(t):
    return re.sub(r"[^a-z0-9 ]", "", normalize(t))[:60]


def adopt(audit_path, apply=False, root=ROOT):
    """Merge a research audit file (content/research/<date>/audit/<slug>.json, written by a helper) into the episode's
    claims ledger: evidence is added with its quote; nothing counts as "direct" until verify_episode finds the quote on
    the page. Sources the audit calls secondary/relayed are recorded as copies (they never add independence).
    Returns (slug, added, created_claims)."""
    a = json.loads(Path(audit_path).read_text())
    slug = a["slug"]
    path = root / "episodes" / f"{slug}.json"
    ep = json.loads(path.read_text())
    claims = ep.setdefault("claims", [])
    added, created = 0, 0
    for ac in a.get("claims", []):
        k = _ckey(ac["claim"])
        c = next((x for x in claims if _ckey(x.get("claim", "")) == k), None)
        if c is None:
            c = {"claim": ac["claim"], "material": True, "kind": "game", "evidence": []}
            claims.append(c)
            created += 1
        c["audit"] = {"verdict": ac.get("verdict"), "checked": a.get("checked"), "file": str(Path(audit_path).relative_to(root))
                      if str(audit_path).startswith(str(root)) else str(audit_path), "conflicts": ac.get("conflicts")}
        have = {e.get("url"): e for e in c.setdefault("evidence", [])}
        for ev in ac.get("evidence", []):
            pub = (ev.get("publisher") or "")
            secondary = bool(re.search(r"secondary|relay|same publisher|copies|follows ", pub, re.I))
            if ev["url"] in have:
                tgt = have[ev["url"]]
                if not tgt.get("quote"):
                    tgt["quote"] = ev.get("quote")
            else:
                tgt = {"url": ev["url"], "type": ev.get("type") or "guide", "published": ev.get("published"),
                       "checked": "search-summary", "supports": (ev.get("quote") or "")[:200], "quote": ev.get("quote"),
                       "publisher": pub[:120] or None, "copies": None}
                c["evidence"].append(tgt)
                have[ev["url"]] = tgt
                added += 1
            if secondary and not tgt.get("copies"):
                tgt["copies"] = f"audit: {pub[:100]}"
    if apply:
        path.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
    return slug, added, created


def access(hosts, fetch=None):
    """Dec 8 (lesson: a bare domain such as pcgamer.com was recorded proxy-refused while www.pcgamer.com reads fine):
    when a bare two-label host is refused by the proxy, the www. host is tried too and the entry says which host
    was actually tested ("via")."""
    fetch = fetch or fetch_raw
    try:
        cur = json.loads(ACCESS.read_text())
    except (OSError, ValueError):
        cur = {"_note": "", "hosts": {}}
    cur["_note"] = ("One test per host (python -m studio.sourcecheck access). readable = pages load as text; "
                    "bot-protected = the SITE's own bot check (e.g. Cloudflare 403), not our network policy: never "
                    "worked around, use another source; proxy-refused = this environment's network policy.")
    for h in hosts:
        code, body, rc = fetch(f"https://{h}/", timeout=25)
        status, via = classify(code, body, rc), None
        if status == "proxy-refused" and not h.startswith("www.") and h.count(".") == 1:
            c2, b2, r2 = fetch(f"https://www.{h}/", timeout=25)
            s2 = classify(c2, b2, r2)
            if s2 != "proxy-refused":
                code, status, via = c2, s2, f"www.{h}"
        cur["hosts"][h] = {"status": status, "http": code, "tested": today(), "server": None}
        if via:
            cur["hosts"][h]["via"] = via
        print(f"{h:32} {status} (HTTP {code})" + (f" via {via}" if via else ""))
    ACCESS.write_text(json.dumps(cur, indent=1, ensure_ascii=False) + "\n")
    return cur


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.sourcecheck")
    ap.add_argument("cmd", choices=["access", "fetch", "grep", "quote", "episode", "adopt"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--ctx", type=int, default=220)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "access":
        access(a.args)
    elif a.cmd == "fetch":
        rec, txt = page_text(a.args[0], refresh=a.refresh)
        print(json.dumps({k: v for k, v in rec.items()}, ensure_ascii=False, indent=1))
    elif a.cmd == "grep":
        rec, txt = page_text(a.args[0])
        if not txt:
            print(f"not readable: {rec.get('status')}")
            sys.exit(1)
        for p in passages(txt, a.args[1], a.ctx):
            print("…" + p + "…\n")
    elif a.cmd == "quote":
        rec, txt = page_text(a.args[0])
        ok = bool(txt) and has_quote(txt, a.args[1])
        print(f"{'FOUND' if ok else 'NOT FOUND'} ({rec.get('status')}) {a.args[0]}")
        sys.exit(0 if ok else 1)
    elif a.cmd == "adopt":
        for f in a.args:
            slug, added, created = adopt(Path(f), apply=a.apply)
            rows = verify_episode(slug, apply=a.apply) if a.apply else []
            print(f"{slug}: +{added} evidence, {created} new claim(s); quotes found {sum(r['found'] for r in rows)}/{len(rows)}")
    elif a.cmd == "episode":
        rows = verify_episode(a.args[0], apply=a.apply)
        for r in rows:
            print(f"{'FOUND' if r['found'] else 'MISSING':8} claim {r['claim']} {r['status']:13} {r['url']}  «{r['quote']}»")
        print(f"{sum(r['found'] for r in rows)}/{len(rows)} quotes found" + (" (recorded)" if a.apply else ""))


if __name__ == "__main__":
    main()
