"""Content-Security-Policy for every built page (security review Dec 27, 2026).

GitHub Pages can't send our own headers, so the policy is a <meta> tag right after <meta charset>. It is a second lock:
no injection is known, but if a data or template mistake ever lets markup into a page, inline scripts we didn't write,
on* handlers and foreign scripts don't run. Each page lists the SHA-256 of ITS OWN inline scripts, so this runs last,
after every step that edits a page. A meta policy can't stop framing (frame-ancestors is ignored there).

    from studio import csp; csp.apply(site)     # tools/site_guides.py and studio.sitelinks build
"""
import base64
import hashlib
import re
from pathlib import Path

CSP_ENABLED = True   # off = the next build removes the tag from every page
SCRIPT = re.compile(r"<script\b([^>]*)>(.*?)</script>", re.S | re.I)
TAG = re.compile(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">')
CHARSET = re.compile(r'<meta charset="?utf-8"?\s*/?>', re.I)
# a tag's on* handler or a javascript: address; both are blocked by the policy, so a page that carries one is broken
INLINE = re.compile(r"""<[a-z][^<>]*?\s(on[a-z]+)\s*=\s*["'][^<>]*>|(?:href|src|action)\s*=\s*["']?\s*(javascript:)""", re.I)
JS_TYPES = {"", "text/javascript", "application/javascript", "module"}


def _inline(doc):
    """The page's own runnable inline scripts (data blocks such as JSON-LD don't run and need no hash)."""
    for attrs, body in SCRIPT.findall(doc):
        if re.search(r"\bsrc\s*=", attrs, re.I):
            continue
        t = re.search(r"\btype\s*=\s*[\"']?([^\"'\s>]+)", attrs, re.I)
        if (t.group(1).lower() if t else "") in JS_TYPES:
            yield body


def _hash(body):
    return "'sha256-" + base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode() + "'"


def policy(doc):
    # vicereplay.com by name too: pages use absolute image addresses, which a local test build would otherwise block
    hashes = " ".join(dict.fromkeys(_hash(b) for b in _inline(doc)))
    video = " https://www.youtube-nocookie.com" if "youtube-nocookie.com/embed" in doc else ""
    return ("default-src 'none'; script-src 'self' https://static.cloudflareinsights.com" + (" " + hashes if hashes else "")
            + "; style-src 'self' 'unsafe-inline'; img-src 'self' https://vicereplay.com data:; font-src 'self'; media-src 'self'"
            "; connect-src 'self' https://cloudflareinsights.com; frame-src 'self'" + video
            + "; manifest-src 'self'; worker-src 'self'; form-action 'self'; base-uri 'none'")


def add(doc, on=None):
    """The page with exactly one up-to-date policy (or none when switched off). Running it again changes nothing."""
    doc = TAG.sub("", doc)
    m = CHARSET.search(doc)
    if not (CSP_ENABLED if on is None else on) or not m:
        return doc
    return doc[:m.end()] + f'<meta http-equiv="Content-Security-Policy" content="{policy(doc)}">' + doc[m.end():]


def apply(site, on=None):
    n = 0
    for f in sorted(Path(site).rglob("*.html")):
        if ".git" in f.parts:
            continue
        doc = f.read_bytes().decode("utf-8")   # bytes: a changed line ending would change a script's hash
        new = add(doc, on)
        if new != doc:
            f.write_bytes(new.encode("utf-8"))
            n += 1
    return n


def problems(url, doc):
    """What studio.sitecheck reports: the policy is missing, stale or too late, or the page needs something it blocks."""
    out = []
    if CSP_ENABLED:
        tags = TAG.findall(doc)
        if len(tags) != 1:
            out.append(f"{len(tags)} security policies on {url} (studio.csp.apply runs last in the site build)")
        elif add(doc) != doc:
            out.append(f"security policy out of date on {url}: an inline script changed after it was written")
        elif SCRIPT.search(doc[:doc.index(tags[0])]):
            out.append(f"a script before the security policy on {url}")
    body = SCRIPT.sub("", doc)
    out += [f"inline handler or javascript: link on {url}: {(m.group(1) or m.group(2))}" for m in INLINE.finditer(body)]
    return out
