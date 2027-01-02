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
    python -m studio.sourcecheck episode <slug> [--refresh] [--apply]  # verify every evidence `quote`; --apply records
                                                             # results; --refresh reads every page again (the re-check)
    python -m studio.sourcecheck adopt <audit.json>... --apply   # merge a helper's audit file, then verify its quotes

Page text is cached under output/source-cache/ (not committed: other publishers' text stays out of the public repos);
content/learn/source-reads.jsonl keeps only metadata (url, status, title, publisher, dates, text hash).
Bot-protection pages (Cloudflare 403 challenges) are recorded as "bot-protected" and never worked around.
"""
import argparse
import datetime as dt
import fcntl
import hashlib
import html as htmlmod
import json
import os
import re
import subprocess
import time
import sys
import unicodedata
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "output" / "source-cache"
READS = ROOT / "content" / "learn" / "source-reads.jsonl"
ACCESS = ROOT / "content" / "learn" / "research-access.json"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
# Evidence recorded as "direct" from this date on must carry a machine-checked quote (studio.sources enforces it)
PROOF_SINCE = "2026-12-01"
ET = ZoneInfo("America/New_York")  # Dec 22 (audit OPS-8): EST and EDT, not a fixed UTC-5 (wrong from Mar 8, 2027)
EMPTY_PAGE_CHARS = 200  # Dec 23 (upgrade scan round 2 F3): less extracted text than this = "empty-page", never readable
# Dec 23 (upgrade scan round 2 F4/F5): which hosts the GitHub backup's runner could read in the rehearsals, imported
# from a rehearsal's job log (python -m studio.rehearsal import-access). A host no rehearsal tested is "untested",
# never assumed readable; a missing file means "unknown", never "0 unreadable".
BACKUP_ACCESS = ROOT / "content" / "learn" / "backup-access.json"
# Dec 23 (round 2 review, F4F5-dead-pages-count-as-host-block): a page answering 404 or a redirect curl didn't follow is
# dead the same way from any network: a fact about that PAGE, never evidence that the backup can't read its host
DEAD_PAGE = re.compile(r"not-found|error-3\d\d")


def dead_page(statuses):
    """True when every status recorded for a page (or a host's only pages) is a dead-page status (DEAD_PAGE)."""
    sts = [str(s) for s in (statuses or ())]
    return bool(sts) and all(DEAD_PAGE.fullmatch(s) for s in sts)


def today(now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    return now.astimezone(ET).date().isoformat()


def read_day(rec):
    """Dec 22 (audit F3): the ET day the page text behind rec was actually fetched (its cache record's "at"), so a
    re-check that only reread the local copy is never recorded as a read today. Fallbacks: the cached text file's time,
    then today (a record without either was just fetched)."""
    at = (rec or {}).get("at")
    if at:
        try:
            t = dt.datetime.fromisoformat(str(at).replace("Z", "+00:00"))
            return today(t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc))
        except ValueError:
            pass
    p = ROOT / rec["path"] if (rec or {}).get("path") else None
    if p and p.exists():
        return today(dt.datetime.fromtimestamp(p.stat().st_mtime, dt.timezone.utc))
    return today()


def fetched_on(url):
    """ET day the local copy of url was last fetched, or None (no local copy: e.g. a fresh machine)."""
    try:
        return read_day(json.loads(_cache_path(url).with_suffix(".json").read_text()))
    except (OSError, ValueError, AttributeError):
        return None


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
    # Dec 23 (upgrade scan round 2 F3-classify-202): 202 Accepted is a challenge or queue page (Game8 answered GitHub's
    # runner with one), never the article; and only 200/203 carry a page (204 has no body to quote)
    if code == 202:
        return "bot-protected"
    if code in (200, 203) and len(body or "") > 500:
        return "readable"
    return f"error-{code or curl_rc}"


MAX_PAGE = 15_000_000  # Dec 27 (security review F11): expanded bytes; the longest article text we ever cached is 0.4 MB


def _run_capped(cmd, **_):
    """subprocess.run for curl, but at most MAX_PAGE bytes of (decompressed) page: a small compressed answer could grow
    to hundreds of MB in memory. Above it the read counts as failed (63, curl's own "file size exceeded"): unreadable."""
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as p:
        data = p.stdout.read(MAX_PAGE + 1)
        if len(data) > MAX_PAGE:
            p.kill()
    if len(data) > MAX_PAGE:
        return subprocess.CompletedProcess(cmd, 63, "\n000")
    text = data.decode("utf-8", "ignore").replace("\r\n", "\n").replace("\r", "\n")
    return subprocess.CompletedProcess(cmd, p.returncode, text)


CERT_TRIES = 4  # Dec 24: attempts when the site's certificate check fails (curl 60)


def fetch_raw(url, timeout=30, run=_run_capped, sleep=time.sleep):
    """(http code, body, curl exit code). Dec 24: one of PowerPyx's servers sent an expired certificate, so about half
    the requests failed (curl 60) and two Shorts were held for "timeouts"; the same address answered normally on a
    healthy server a second later. A failed certificate check is tried again, never accepted: verification stays on, and
    a site whose every server fails it stays unread."""
    for n in range(CERT_TRIES):
        r = run(["curl", "-sL", "--compressed", "--max-time", str(timeout), "-A", UA,
                 "-H", "Accept-Language: en-US,en;q=0.9,es;q=0.8", "--proto", "=http,https", "--proto-redir", "=http,https",
                 "-o", "-", "-w", "\n%{http_code}", "--", url],
                capture_output=True, text=True, errors="ignore")
        if r.returncode != 60 or n == CERT_TRIES - 1:
            break
        sleep(1 + n)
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


def steam_faq(html):
    """Dec 25: Steam's help pages carry their article only in a data block of the page (data-faqstore, JSON with [tags]),
    which the page's own script turns into text. Returns that title + article as plain text, or "" on any other page."""
    m = re.search(r'\bdata-faqstore="([^"]*)"', html or "")
    if not m:
        return ""
    try:
        faqs = (json.loads(htmlmod.unescape(m.group(1))) or {}).get("faqs") or {}
        parts = [f"{f.get('title') or ''}. {f.get('content') or ''}" for f in faqs.values()]
    except (ValueError, AttributeError):
        return ""
    txt = re.sub(r"\[url=[^\]]*\]|\[/?[a-z0-9*]+(?:[ =][^\]]*)?\]", " ", " ".join(parts), flags=re.I)
    return re.sub(r"\s+", " ", txt).strip()


def text_of(html):
    faq = steam_faq(html)
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        for t in soup(["script", "style", "noscript", "svg", "iframe"]):
            t.decompose()
        txt = soup.get_text(" ")
    except Exception:  # bs4 missing: crude fallback
        txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", html, flags=re.S | re.I)
        txt = re.sub(r"<[^>]+>", " ", txt)
    return (re.sub(r"\s+", " ", htmlmod.unescape(txt)).strip() + (" " + faq if faq else "")).strip()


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
    txt = text_of(body) if status == "readable" else ""
    if status == "readable" and len(txt.strip()) < EMPTY_PAGE_CHARS:
        # Dec 23 (upgrade scan round 2 F3-classify-202): a page whose text is empty or tiny (a JS shell or challenge
        # page) was read, but holds nothing to quote: not "readable", and it never replaces a good cached copy (no
        # chars/sha/path, no .txt written; page_text serves no text for it)
        rec["status"] = status = "empty-page"
        rec["title"] = meta(body).get("title")
    if status == "readable":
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


def quote_id(q):
    return hashlib.sha256(normalize(q).encode()).hexdigest()[:12]


def newer_proof(e, rec, day):
    """Dec 25: True when THIS exact quote already carries a later read than the page copy just checked. Another checkout
    can hold older page copies; applying them moved read dates backwards on three booked Shorts (howto fill). Only a
    stamp that names the same quote counts: an edited quote or an older stamp without its id is stamped again."""
    old = e.get("quote_verified")
    if not isinstance(old, dict) or old.get("q") != quote_id(e.get("quote") or "") or e.get("checked") != "direct":
        return False
    if (old.get("at") or "") != (day or ""):
        return (old.get("at") or "") > (day or "") and (e.get("accessed") or "") >= (old.get("at") or "")
    return bool(old.get("fetched")) and old["fetched"] > (rec.get("at") or "")


def verify_episode(slug, apply=False, root=ROOT, refresh=False, keep_missing=False):
    """Check every evidence item that carries a `quote`. With apply: found -> checked "direct", accessed + quote_verified
    {at, sha} = the day the page text was fetched (Dec 22, audit F3: a check against an older local copy is not a read
    today); not found -> quote_verified false (the claim keeps its old status). refresh=True reads every page again
    instead of the local cache (the outage fallback's re-check and `episode --refresh`, Dec 22). keep_missing=True leaves
    a quote that wasn't found exactly as it was (the publish run's page re-read: a site that is down for a moment never
    downgrades evidence; that quote simply stays un-re-read). Rows carry "read"."""
    path = root / "episodes" / f"{slug}.json"
    ep = json.loads(path.read_text())
    rows = []
    seen = {}  # Dec 23 (upgrade scan round 2 F6-one-read-per-url): each page is read once per call, however many quotes
    for ci, c in enumerate(ep.get("claims") or []):  # it carries (the same exact check on text read in this call)
        for e in c.get("evidence") or []:
            q = e.get("quote")
            if not q:
                continue
            if e["url"] not in seen:
                seen[e["url"]] = page_text(e["url"], refresh=refresh)
            rec, txt = seen[e["url"]]
            ok = bool(txt) and has_quote(txt, q)
            day = read_day(rec) if txt else None
            rows.append({"claim": ci, "url": e["url"], "status": rec.get("status"), "found": ok, "quote": q[:90],
                         "read": day})
            if apply:
                if ok and newer_proof(e, rec, day):
                    e["checked"] = "direct"  # Dec 25: this local copy is older than the read already on record
                elif ok:
                    e["checked"] = "direct"
                    e["accessed"] = day
                    e["quote_verified"] = {"at": day, "sha": rec.get("sha"), "q": quote_id(q)}
                    if rec.get("at"):
                        e["quote_verified"]["fetched"] = rec["at"]  # the fetch itself (UTC), so the day can be trusted
                    if rec.get("published") and not e.get("published"):
                        e["published"] = rec["published"][:10]
                elif keep_missing:
                    continue
                else:
                    e["quote_verified"] = False
                    if e.get("checked") == "direct" and (e.get("accessed") or "") >= PROOF_SINCE:
                        e["checked"] = "search-summary"  # never leave an unproven "direct"
    if apply:
        path.write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n")
    return rows


def _evidence_read_day(e, local_copy=True):
    """The day a quoted evidence item's page was last read with the quote found on it (ISO date), or None."""
    qv = e.get("quote_verified") if isinstance(e.get("quote_verified"), dict) else {}
    if qv.get("fetched"):
        return read_day({"at": qv["fetched"]})
    day = qv.get("at") or None
    cached = fetched_on(e["url"]) if local_copy and day else None
    return min(day, cached) if day and cached else day


def stale_claims(ep, target, days=2, need=2, local_copy=True):
    """Dec 22 (audit F3, gate form): the claims whose quoted pages weren't read again within `days` days of `target`.
    A claim is fresh when at least min(need, its usable quotes) of its quotes were found on a page read in that window,
    so one site that is down at night doesn't hold a claim that two other sources still show; a claim with quotes but
    none of them usable (all not found) is left to studio.sources, which already refuses it. Messages, first claim
    first."""
    target = target if isinstance(target, dt.date) else dt.date.fromisoformat(str(target)[:10])
    out = []
    for ci, c in enumerate(ep.get("claims") or []):
        quoted = [e for e in c.get("evidence") or [] if e.get("quote") and e.get("url")
                  and e.get("quote_verified") is not False]
        if not quoted:
            continue
        fresh = [e for e in quoted if (d := _evidence_read_day(e, local_copy))
                 and (target - dt.date.fromisoformat(d[:10])).days <= days]
        if len(fresh) < min(need, len(quoted)):
            out.append(f"claim {ci + 1}: {len(fresh)} of {len(quoted)} quoted pages read again within {days} days of "
                       f"the slot (needs {min(need, len(quoted))})")
    return out


def reread(slug, root=ROOT, verify=None):
    """The publish run's page re-read (Dec 22, audit F3): read every quoted page again now and record each quote found
    (keep_missing: a quote not found keeps its old record, nothing is ever downgraded). Never stamps a fact check:
    that stays the nightly prep's (or the outage fallback's machine re-check). (found, total)."""
    verify = verify or verify_episode
    rows = verify(slug, apply=True, root=root, refresh=True, keep_missing=True)
    return sum(1 for r in rows if r.get("found")), len(rows)


def stale_reads(ep, target, days=2, local_copy=True):
    """Dec 22 (audit F3): the quoted evidence whose page wasn't read (quote found on text fetched that day) within `days`
    days before `target` (the slot date), as messages. For the gate's 2-day fact re-check: a typed factcheck stamp alone
    doesn't show that any page was read again. The read day is quote_verified.at, capped by the local copy's fetch day
    when there is one (stamps written before this fix used the day the check ran). A quote never machine-checked counts
    as not re-read; one that wasn't found (quote_verified false) already doesn't count as a source (studio.sources).
    Stamps that carry "fetched" (written from Dec 22 on, on any machine) are trusted as they are."""
    target = target if isinstance(target, dt.date) else dt.date.fromisoformat(str(target)[:10])
    out = []
    for ci, c in enumerate(ep.get("claims") or []):
        for e in c.get("evidence") or []:
            if not e.get("quote") or not e.get("url") or e.get("quote_verified") is False:
                continue
            day = _evidence_read_day(e, local_copy)
            if not day:
                out.append(f"claim {ci + 1}: the quote from {host(e['url'])} was never machine-checked on its page")
            elif (target - dt.date.fromisoformat(day[:10])).days > days:
                out.append(f"claim {ci + 1}: the quote from {host(e['url'])} was last read on its page {day[:10]}")
    return [f"{p}: re-read within {days} days of the slot (python -m studio.sourcecheck episode "
            f"{ep.get('slug', '<slug>')} --refresh --apply)" for p in out]


def backup_access(path=None):
    """Dec 23 (upgrade scan round 2 F5): the rehearsals' per-host readability from GitHub's runner ({"hosts": {host:
    {status, pages, statuses, quotes, found, tested, run}}}), or None when the file is missing or unreadable."""
    try:
        d = json.loads(Path(path or BACKUP_ACCESS).read_text())
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("hosts"), dict) else None


def backup_line(ep, path=None):
    """Dec 23 (upgrade scan round 2 F5-production-backup-signal): one INFORMATIONAL line for studio.preflight (never a
    blocker, no instruction to change a source): which of the episode's quotes sit on hosts the GitHub backup's runner
    could not read in the rehearsals. Under the backup's rule (every quote found on the live page, else HELD) such a
    Short is held whenever the backup has to re-check its facts itself. None when the episode quotes nothing."""
    quoted = [host(e["url"]) for c in ep.get("claims") or [] for e in c.get("evidence") or []
              if e.get("quote") and e.get("url")]
    if not quoted:
        return None
    acc = backup_access(path)
    if acc is None:
        rel = Path(path or BACKUP_ACCESS)
        rel = rel.relative_to(ROOT) if rel.is_relative_to(ROOT) else rel
        return (f"backup: unknown whether the GitHub backup could re-read this Short's {len(quoted)} quote(s) (no "
                f"rehearsal readability data: {rel} missing or unreadable; python -m studio.rehearsal import-access)")
    hosts, bad, part, legacy, untested = acc["hosts"], {}, {}, {}, {}
    for h in quoted:
        x = hosts.get(h) or {}
        st = x.get("status")
        if st == "readable":
            continue
        if dead_page(x.get("statuses")):  # Dec 23 (round 2 review): only dead pages recorded = the host is untested
            st = None
        # a host no rehearsal recorded as readable is unknown (untested), never assumed OK. Dec 23 (round 2 review,
        # F5-legacy-unreadable-overclaims): an older failures-only line ("unreadable") shows one failed page, the rest
        # unknown: "may HOLD it", never the certain "HOLDS it" of a host whose every tested page failed ("blocked")
        box = bad if st == "blocked" else part if st == "partial" else legacy if st == "unreadable" else untested
        box[h] = box.get(h, 0) + 1

    def listing(box, why):
        return ", ".join(f"{h} x{n} ({why(hosts.get(h) or {})}, tested {(hosts.get(h) or {}).get('tested') or '?'})"
                         for h, n in sorted(box.items(), key=lambda kv: (-kv[1], kv[0])))
    statuses = lambda x: "/".join(sorted(x.get("statuses") or {})) or "?"  # noqa: E731
    parts = []
    if bad:
        parts.append(f"if the GitHub backup has to re-check this Short's facts on an outage day, it HOLDS it: "
                     f"{sum(bad.values())} of {len(quoted)} quotes are on hosts its runner could not read in the "
                     "rehearsals: " + listing(bad, statuses))
    if part:
        parts.append(f"{sum(part.values())} of {len(quoted)} quotes are on hosts its runner read only partly (it may "
                     "HOLD it): " + listing(part, lambda x: f"{x.get('pages') or '?'} pages read"))
    if legacy:
        parts.append(f"{sum(legacy.values())} of {len(quoted)} quotes are on hosts where an older failures-only "
                     "rehearsal line shows a page its runner could not read (unknown for other pages: it may HOLD "
                     "it): " + listing(legacy, statuses))
    if untested:
        parts.append(f"{sum(untested.values())} of {len(quoted)} quotes are on hosts no rehearsal recorded as readable "
                     "(untested, or an older failures-only import: unknown whether the backup can read them): "
                     + ", ".join(
                         f"{h} x{n}" for h, n in sorted(untested.items(), key=lambda kv: (-kv[1], kv[0]))))
    if not parts:
        return (f"backup: all {len(quoted)} quotes are on hosts the GitHub backup's runner read in the rehearsals "
                "(each quote must still be found on its page)")
    return "backup: " + "; ".join(parts)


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
    # Dec 23 (upgrade scan round 2 F3): 202 challenge pages and empty pages named
    note = ("One test per host (python -m studio.sourcecheck access). readable = pages load as text; "
            "bot-protected = the SITE's own bot check (e.g. Cloudflare 403, or a 202 challenge/queue page), not "
            "our network policy: never worked around, use another source; empty-page (page reads only) = a 2xx "
            "page with almost no text (JS shell or challenge), nothing to quote; proxy-refused = this "
            "environment's network policy.")
    new = {}
    for h in hosts:
        code, body, rc = fetch(f"https://{h}/", timeout=25)
        status, via = classify(code, body, rc), None
        if status == "proxy-refused" and not h.startswith("www.") and h.count(".") == 1:
            c2, b2, r2 = fetch(f"https://www.{h}/", timeout=25)
            s2 = classify(c2, b2, r2)
            if s2 != "proxy-refused":
                code, status, via = c2, s2, f"www.{h}"
        new[h] = {"status": status, "http": code, "tested": today(), "server": None}
        if via:
            new[h]["via"] = via
        print(f"{h:32} {status} (HTTP {code})" + (f" via {via}" if via else ""))
    return save_access(new, note)


def save_access(new, note=""):
    """Add host results to the saved list. Jan 1 2027: two agents testing hosts at once left the file half-written, the
    second read it as empty and 200+ hosts were lost. One writer at a time, re-read inside the lock, swapped in whole;
    a file that can't be read stops the save instead of being replaced."""
    with open(ACCESS.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        cur = json.loads(ACCESS.read_text()) if ACCESS.exists() else {"_note": "", "hosts": {}}
        cur["_note"] = note or cur.get("_note", "")
        cur["hosts"].update(new)
        tmp = ACCESS.with_suffix(".tmp")
        tmp.write_text(json.dumps(cur, indent=1, ensure_ascii=False) + "\n")
        os.replace(tmp, ACCESS)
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
        rec, txt = page_text(a.args[0], refresh=a.refresh)
        if not txt:
            print(f"not readable: {rec.get('status')}")
            sys.exit(1)
        for p in passages(txt, a.args[1], a.ctx):
            print("…" + p + "…\n")
    elif a.cmd == "quote":
        rec, txt = page_text(a.args[0], refresh=a.refresh)
        ok = bool(txt) and has_quote(txt, a.args[1])
        print(f"{'FOUND' if ok else 'NOT FOUND'} ({rec.get('status')}) {a.args[0]}")
        sys.exit(0 if ok else 1)
    elif a.cmd == "adopt":
        for f in a.args:
            slug, added, created = adopt(Path(f), apply=a.apply)
            rows = verify_episode(slug, apply=a.apply, refresh=a.refresh) if a.apply else []
            print(f"{slug}: +{added} evidence, {created} new claim(s); quotes found {sum(r['found'] for r in rows)}/{len(rows)}")
    elif a.cmd == "episode":
        # Dec 22 (audit F3): --refresh was parsed but never passed, so "episode --refresh --apply" reread the local copy
        rows = verify_episode(a.args[0], apply=a.apply, refresh=a.refresh)
        for r in rows:
            print(f"{'FOUND' if r['found'] else 'MISSING':8} claim {r['claim']} {r['status']:13} read {r['read'] or '-':10} "
                  f"{r['url']}  «{r['quote']}»")
        print(f"{sum(r['found'] for r in rows)}/{len(rows)} quotes found" + (" (recorded)" if a.apply else ""))
        old = sorted(r["read"] for r in rows if r["read"] and r["read"] < today())
        if old:
            print(f"{len(old)} quote(s) checked on page copies fetched before today (oldest {old[0]}), recorded with that "
                  "date: add --refresh to read the pages again")


if __name__ == "__main__":
    main()
