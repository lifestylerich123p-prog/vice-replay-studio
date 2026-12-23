"""Affiliate links policy (owner Nov 26, Phase 6 #6: "Do not automatically insert unrelated Amazon affiliate links into
every video or comment... Never publish affiliate links if the account's eligibility or required disclosures are
unresolved.").

One switch and three rules, used by video descriptions (make_video), comments (studio.comments) and the website
(tools/site_guides.py):
  1. account: content/affiliate.json "account_status" must be "active" (the owner confirmed in Associates Central that
     the account is open, the tax interview is done and a payment method is set). Anything else = no tagged links
     anywhere; site links stay as plain, untagged Amazon links.
  2. relevance: a link set is used only when the video is about it (storage, controller, headset, setup/capture, buying
     the game); the episode lists the sets it wants in "affiliate" and each must match its own text.
  3. disclosure: Amazon's sentence ("As an Amazon Associate I earn from qualifying purchases") next to the links, the
     word "affiliate" on the link line in comments; no prices (Amazon policy: prices only from Amazon's own data).

    python -m studio.affiliate status            # the switch and why
    python -m studio.affiliate check "<text>" --topic "<video title + tags>"   # what a comment/description may carry
"""
import argparse
import json
import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = ROOT / "content" / "affiliate.json"
LINK = re.compile(r"https?://(?:www\.)?(?:amazon\.[a-z.]+|amzn\.to)/\S*", re.I)
AFF_MARK = re.compile(r"[?&](?:tag|ascsubtag|linkCode|linkId)=", re.I)
OTHER_LINK = re.compile(r"https?://|www\.|\b(?!amazon\.|amzn\.)[\w-]+\.(?:com|net|org|io|tv|gg|me|co)\b", re.I)


def link_kind(line):
    """Owner Dec 6: "Remove only prohibited affiliate content and preserve legitimate disclosures. If a link is
    ambiguous, report it rather than automatically deleting it." 'affiliate' = every link on the line is an Amazon URL
    carrying an affiliate marker (tag=, ascsubtag=, linkCode=, linkId=) and nothing else on it is a link or domain;
    'ambiguous' = an Amazon link without a visible marker (amzn.to short links: the target is unknown) or a line that
    also carries another link; '' = no Amazon link (disclosures and every other line)."""
    urls = LINK.findall(line or "")
    if not urls:
        return ""
    if all(AFF_MARK.search(u) for u in urls) and not OTHER_LINK.search(LINK.sub(" ", line)):
        return "affiliate"
    return "ambiguous"


def drop_affiliate_lines(text):
    """(new text, removed lines, ambiguous lines kept): only 'affiliate' lines go; nothing else changes."""
    keep, removed, ambiguous = [], [], []
    for ln in (text or "").splitlines():
        kind = link_kind(ln)
        (removed if kind == "affiliate" else keep).append(ln)
        if kind == "ambiguous":
            ambiguous.append(ln.strip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(keep)).strip(), removed, ambiguous


PRICE = re.compile(r"[$€£]\s?\d|\d+(?:[.,]\d+)?\s?(?:USD|dollars|dólares)\b", re.I)
AMAZON_SENTENCE = "as an amazon associate"
# a set is relevant only when the video itself talks about it (title, tags, script)
RELEVANCE = {
    "storage": r"\b(storage|ssd|nvme|install size|download size|gb|tb|space|almacenamiento|espacio)\b",
    "controller": r"\b(controller|dualsense|gamepad|mando|control)\b",
    "headset": r"\b(headset|headphones|audio|sound|auriculares|cascos)\b",
    "gear": r"\b(setup|capture card|record(ing)? (your )?gameplay|controller|headset|accessor(y|ies))\b",
    "game": r"\b(buy|price|edition|pre-?order|physical|disc|where to buy|comprar|precio|edici[oó]n)\b",
    "deals": r"\b(deal|deals|sale|black friday|cyber monday|discount|oferta|ofertas)\b",
}


def merchants():
    """Website merchants (Nov 29): Amazon + Razer, each with an on/off flag; the site builder reads the same file."""
    try:
        return json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "site",
                                           "affiliates.json"))).get("merchants", {})
    except (OSError, ValueError):
        return {}


# ---- Razer (Impact) activation gate, owner Nov 30 ("RAZER CONTRACT VERIFIED") ------------------------------------
# Owner authorized conditional activation of Razer links on the EXISTING website gear pages only, once the remaining
# checks pass. A link is shown only while EVERY condition holds; anything missing, stale or contradicted switches it
# off automatically at the next build (and studio.sitecheck flags a live link that no longer qualifies).
RAZER_REQUIRED_CHECKS = (
    "website_property_approved",  # vicereplay.com approved as a media property / content site is an allowed method
    "region_florida_verified",    # Florida/US publisher eligibility and the destination store (US) verified
    "stand_down_policy_read",     # full stand-down policy read; we run no extensions/toolbars/coupon tools
    "approved_assets_only",       # text links only, or Razer-approved assets from Impact; no copied Razer images
)
RAZER_ALLOWED_PAGES = ("/gear/", "/es/equipo/")  # existing gear pages (owner Nov 30); never next to the official map
RAZER_CHANNELS = ("website",)  # website permission does not extend to YouTube, Instagram or TikTok
CONTRACT_MAX_AGE_DAYS = 35     # the contract (and its notices) must have been re-checked recently
CONTRACT_REMIND_DAYS = 7       # Dec 22 (audit WEB-4): status reminds the owner this many days before the gate closes
INACTIVITY_WARN_DAYS = 120     # six months without referrals/sales can end the contract: warn well before
RAZER_PROHIBITED = (  # permanent policy rules (owner Nov 30); none apply to a $0, no-ads, text-link site, kept explicit
    "paid bidding on Razer trademarks, variations, misspellings or restricted product keywords",
    "Razer trademarks in paid-ad titles or display URLs",
    "direct linking from paid search ads",
    "claims of official representation (no 'official partner'/'authorized' wording)",
    "unapproved marketing assets (no copied Razer images or logos)",
    "Razer-branded domain registrations",
    "iframes or scripted reproduction of Razer website content",
    "conversion tracking pixels",
    "unapproved incentives, coupons or discount-code promotions",
)


def _d(v):
    import datetime as _dt
    try:
        return _dt.date.fromisoformat(str(v)[:10])
    except (TypeError, ValueError):
        return None


def razer_gate(info=None, today=None):
    """(ok, reasons): whether Razer links may appear on the website right now. Reasons name each failing condition."""
    import datetime as _dt
    info = merchants().get("razer", {}) if info is None else info
    today = today or _dt.date.today()
    why = []
    if not info.get("enabled"):
        why.append("switched off (site/affiliates.json merchants.razer.enabled=false)")
    c = info.get("contract") or {}
    if c.get("status") != "ACTIVE_CONTRACT_CONFIRMED":
        why.append(f"contract status is {c.get('status', 'unknown')!r}, not ACTIVE_CONTRACT_CONFIRMED")
    exp = _d(c.get("expires"))
    if exp and exp <= today:
        why.append(f"contract expired {exp}")
    chk = _d(c.get("last_checked"))
    if not chk or (today - chk).days > CONTRACT_MAX_AGE_DAYS:
        why.append(f"contract not re-checked in the last {CONTRACT_MAX_AGE_DAYS} days (last: {chk or 'never'})")
    for n in c.get("notices") or []:
        if not n.get("resolved"):
            why.append(f"unresolved contract notice from {n.get('date', '?')}: {n.get('what', '?')}")
    v = info.get("verification") or {}
    for k in RAZER_REQUIRED_CHECKS:
        e = v.get(k) or {}
        if not (e.get("ok") is True and _d(e.get("date"))):
            why.append(f"not verified yet: {k}")
    if tuple(info.get("channels") or ()) != RAZER_CHANNELS:
        why.append(f"channels must be exactly {list(RAZER_CHANNELS)} (got {info.get('channels')})")
    host = re.sub(r"^https?://([^/]+).*$", r"\1", info.get("tracking_url") or "").lower()
    if not host or host not in [h.lower() for h in info.get("link_domains", [])]:
        why.append("no tracking URL from Impact on an approved link domain")
    return (not why), why


# ---- GameStop (Rakuten), prepared Nov 30, DISABLED until approval -------------------------------------------------
# Owner: "Prepare GameStop integration but keep it disabled until approval is confirmed." Same idea as Razer: links
# render only while every condition holds; product links only from Rakuten's own link tool, never hand-built.
GAMESTOP_REQUIRED_CHECKS = (
    "approval_confirmed",          # Rakuten shows GameStop as an active partner for vicereplay.com
    "sku_exclusions_read",         # the offer's exclusion list read (refurbished/pre-owned buckets, exclusives, gift cards)
    "promo_restrictions_read",     # content sites allowed; naming, price/deal wording, disclosure, deep links
    "us_only_confirmed",           # US store / US buyers; Spanish pages say "solo EE. UU."
)
GAMESTOP_ALLOWED_PAGES = ("/gear/", "/es/equipo/", "/guides/gta-6-gift-guide/")


# Owner Dec 1, 2026 (permanent, decision rakuten-discontinued): Rakuten terminated the account; the owner will not appeal,
# reapply, migrate or contact Rakuten. Every Rakuten-network merchant (GameStop, Newegg) is closed for good and must never
# be recommended again (tests/test_gamestop_gate.py, .claude/agents/vice-replay-monetization.md).
DISCONTINUED_NETWORKS = {"rakuten advertising": "owner Dec 1, 2026 permanent decision rakuten-discontinued"}


def network_discontinued(info):
    """Why a merchant/network may never be used or recommended again, or None."""
    return DISCONTINUED_NETWORKS.get(str((info or {}).get("network") or (info or {}).get("name") or "").strip().lower())


def gamestop_gate(info=None, today=None):
    """Always closed: GameStop ran through Rakuten, permanently discontinued (owner Dec 1, 2026). The checks below are
    kept only so a stray configuration still reports every gap; nothing can open this gate."""
    import datetime as _dt
    why = ["DISCONTINUED permanently: Rakuten network (owner Dec 1, 2026, decision rakuten-discontinued)"]
    info = merchants().get("gamestop", {}) if info is None else info
    today = today or _dt.date.today()
    if not info.get("enabled"):
        why.append("switched off (site/affiliates.json merchants.gamestop.enabled=false)")
    if not str(info.get("status", "")).startswith("APPROVED"):
        why.append(f"status is {info.get('status', 'unknown')!r}, not APPROVED")
    v = info.get("verification") or {}
    for k in GAMESTOP_REQUIRED_CHECKS:
        e = v.get(k) or {}
        if not (e.get("ok") is True and _d(e.get("date"))):
            why.append(f"not verified yet: {k}")
    if tuple(info.get("channels") or ()) != ("website",):
        why.append("channels must be exactly ['website']")
    if not any(gamestop_link_ok(k, info) for k in (info.get("links") or {})):
        why.append("no product link made in Rakuten's link tool with its SKU checked")
    return (not why), why


def gamestop_link_ok(key, info=None):
    info = merchants().get("gamestop", {}) if info is None else info
    e = (info.get("links") or {}).get(key) or {}
    return bool(e.get("url") and e.get("made_in_network") is True and e.get("sku_eligible") is True
                and _d(e.get("sku_checked")))


def razer_link_ok(key, info=None):
    """A product link: an Impact-generated deep link (never hand-built) whose SKU was checked against the ineligible
    list. Without one, only the generic store link (tracking_url) is used."""
    info = merchants().get("razer", {}) if info is None else info
    e = (info.get("links") or {}).get(key) or {}
    return bool(e.get("url") and e.get("made_in_impact") is True and e.get("sku_eligible") is True
                and _d(e.get("sku_checked")))


def razer_recheck_reminder(info=None, today=None):
    """Dec 22 (audit WEB-4): the gate closes silently on day 36 after the last contract check (docs/OPS-JOBS.md
    promised a reminder at 28+ days that no code gave). From CONTRACT_REMIND_DAYS before closing until it closes, says
    the exact closing date. Only a reminder: the 35-day rule and the contract data are unchanged."""
    import datetime as _dt
    info = merchants().get("razer", {}) if info is None else info
    today = today or _dt.date.today()
    if not info.get("enabled"):
        return ""
    chk = _d((info.get("contract") or {}).get("last_checked"))
    if not chk:
        return ""
    age = (today - chk).days
    if not CONTRACT_MAX_AGE_DAYS - CONTRACT_REMIND_DAYS <= age <= CONTRACT_MAX_AGE_DAYS:
        return ""
    closes = chk + _dt.timedelta(days=CONTRACT_MAX_AGE_DAYS + 1)  # open while the check is at most 35 days old
    # Dec 23 (upgrade scan round 2 TB-6, reminder only, gate unchanged): the gate uses this machine's own date, so
    # on a UTC cloud machine it closes at 7 PM ET the day before; say the instant this machine will close it.
    try:
        from zoneinfo import ZoneInfo
        when = _dt.datetime.combine(closes, _dt.time()).astimezone().astimezone(ZoneInfo("America/New_York"))
        closes_txt = f"{closes} ({when:%b %-d, %-I:%M %p} ET on this machine's clock)"
    except Exception:
        closes_txt = str(closes)
    return (f"Razer contract re-check due: last checked {chk} ({age} days ago); the activation gate closes on {closes_txt} "
            "unless the owner re-checks the contract in Impact and the date is updated in site/affiliates.json "
            "(merchants.razer.contract.last_checked)")


def razer_inactivity_warning(info=None, today=None):
    import datetime as _dt
    info = merchants().get("razer", {}) if info is None else info
    today = today or _dt.date.today()
    last = _d((info.get("activity") or {}).get("last_referral_or_sale")) or _d((info.get("contract") or {}).get("effective"))
    if last and (today - last).days >= INACTIVITY_WARN_DAYS:
        return (f"no Razer referral/sale recorded since {last} ({(today - last).days} days): six months without one can "
                "end the contract")
    return ""


def cfg():
    try:
        return json.loads(CFG.read_text())
    except (OSError, ValueError):
        return {}


def property_status(prop, c=None):
    c = cfg() if c is None else c
    return ((c.get("properties") or {}).get(prop) or {}).get("status", "unverified")


def active(c=None, prop=None):
    """Account confirmed (owner) and, for a given property, that property listed in Associates Central."""
    c = cfg() if c is None else c
    ok = bool(c.get("enabled")) and c.get("account_status") == "active"
    return ok and (prop is None or property_status(prop, c) == "listed")


def why_inactive(c=None, prop=None):
    c = cfg() if c is None else c
    if not c.get("enabled"):
        return "affiliate links switched off (content/affiliate.json enabled=false)"
    if c.get("account_status") != "active":
        return (f"Amazon Associates account status is '{c.get('account_status', 'unknown')}': the owner must confirm in "
                "Associates Central that the account is open (3 qualifying sales within 180 days of sign-up), the tax "
                "interview is done and a payment method is set")
    if prop and property_status(prop, c) != "listed":
        return (f"property '{prop}' isn't verified as listed in Associates Central (status "
                f"'{property_status(prop, c)}'): links stay off there until it is")
    return ""


@dataclass
class AffiliatePlacement:
    """Owner Phase 7 #8: every placement passes all nine or it isn't published."""
    account_confirmed: bool
    property_verified: bool
    tracking_id_verified: bool
    product_relevant: bool
    compatibility_verified: bool
    disclosure_present: bool
    platform_allowed: bool
    program_compliant: bool
    claims_verified: bool

    def failures(self):
        return [k for k, v in self.__dict__.items() if not v]


def affiliate_eligible(item):
    return not item.failures()


def placement(text, topic, prop, c=None):
    """Evaluate the Amazon links in `text` (a description/comment/page block) for property `prop`."""
    c = cfg() if c is None else c
    links = LINK.findall(text or "")
    low = (text or "").lower()
    tag = c.get("tag", "vicereplay-20")
    sets = [n for n in RELEVANCE if relevant(n, topic) and relevant(n, text)]
    return AffiliatePlacement(
        account_confirmed=c.get("account_status") == "active" and bool(c.get("enabled")),
        property_verified=property_status(prop, c) == "listed",
        tracking_id_verified=all(f"tag={tag}" in u for u in links if "amazon." in u and "tryprimefree" not in u)
        and tag == (c.get("tracking_id") or {}).get("id", tag),
        product_relevant=bool(sets),
        compatibility_verified=all(n in (c.get("compat") or {}) for n in sets) if sets else False,
        disclosure_present="affiliate" in low or "#ad" in low or AMAZON_SENTENCE in low or "afiliado" in low,
        platform_allowed=prop in ("vicereplay.com", "youtube-en", "youtube-es", "instagram"),
        program_compliant=not PRICE.search(text or "") and not re.search(r"vicereplay\.com/v/|bit\.ly|tinyurl", text or ""),
        claims_verified=True,  # product claims come from content/affiliate.json labels, which carry no performance claims
    )


def relevant(set_name, text):
    pat = RELEVANCE.get(set_name)
    return bool(pat and re.search(pat, text or "", re.I))


def episode_text(ep):
    parts = [ep.get("title", ""), ep.get("short_title", ""), " ".join(ep.get("tags", []))]
    for key in ("segments", "short"):
        for s in ep.get(key) or []:
            parts.append(s.get("text", ""))
    return " ".join(parts)


def sets_for(ep, c=None, prop="youtube-en"):
    """The link sets this episode may show: none while the account is unconfirmed; otherwise only the sets the episode
    asked for ("affiliate": [...], no default) that match what the video is about."""
    c = cfg() if c is None else c
    if not active(c, prop):
        return []
    text = episode_text(ep)
    return [n for n in ep.get("affiliate", []) if n in c.get("sets", {}) and relevant(n, text)]


def block(ep, c=None, prop="youtube-en"):
    """Description lines (heading, links, Amazon's disclosure) or [] (make_video.affiliate_block)."""
    c = cfg() if c is None else c
    items = [it for n in sets_for(ep, c, prop) for it in c["sets"].get(n, [])]
    items = [(label, url) for label, url in items if not PRICE.search(label)]  # no prices in our own text
    if not items:
        return []
    sep = lambda u: "&" if "?" in u else "?"
    # disclosure FIRST, next to the links (Phase 7 #9: not hidden at the bottom)
    lines = [c["heading"], c["disclosure"]] + [f"{label}: {url}{sep(url)}tag={c['tag']}" for label, url in items]
    return lines + [""]


def url(u, c=None, prop="vicereplay.com"):
    """Website links: tagged only while the account is active and the site is a listed property; plain otherwise."""
    c = cfg() if c is None else c
    u = re.sub(r"([?&])tag=[^&\"#]*&?", r"\1", u).rstrip("?&")
    if not active(c, prop):
        return u
    return f"{u}{'&' if '?' in u else '?'}tag={c.get('tag', 'vicereplay-20')}"


def check(text, topic="", c=None, prop="youtube-en"):
    """Problems with affiliate links in a comment or description ([] = fine). A text without Amazon links is fine."""
    c = cfg() if c is None else c
    links = LINK.findall(text or "")
    if not links:
        return []
    out = []
    if not active(c, prop):
        out.append(why_inactive(c, prop))
    if not any(relevant(n, topic) and relevant(n, text) for n in RELEVANCE):
        out.append("the link isn't about what the video covers (e.g. no SSD link on an ATM robbery guide)")
    low = (text or "").lower()
    if "affiliate" not in low and "#ad" not in low and AMAZON_SENTENCE not in low:
        out.append("no disclosure next to the link ('affiliate link' or Amazon's sentence)")
    if PRICE.search(text or ""):
        out.append("a price next to an Amazon link (Amazon policy: prices only from Amazon's own data)")
    return out


def plan(prop="youtube-en", c=None):
    """Which uploaded long videos on `prop` would carry which link sets (relevance only; the account/property switch is
    applied when they are actually added). Shorts are skipped: links in Shorts descriptions aren't clickable."""
    c = cfg() if c is None else c
    reg_file = ROOT / "content" / "learn" / ("uploads-es.json" if prop == "youtube-es" else "uploads.json")
    try:
        reg = json.loads(reg_file.read_text())
    except (OSError, ValueError):
        return []
    out = []
    for vid, r in reg.items():
        if r.get("hidden") or r.get("item") not in ("main",):
            continue
        p = ROOT / "episodes" / f"{r.get('slug')}.json"
        if not p.exists():
            continue
        ep = json.loads(p.read_text())
        text = " ".join([ep.get("title", ""), r.get("title", ""), " ".join(ep.get("tags", []))])  # what it's ABOUT
        wanted = ep.get("affiliate") or []
        ok = [n for n in wanted if n in c.get("sets", {}) and relevant(n, text) and n != "deals"]
        out.append({"video": vid, "slug": r.get("slug"), "title": r.get("title", "")[:60], "sets": ok,
                    "skipped": [n for n in wanted if n not in ok]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.affiliate")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    pl = sub.add_parser("plan")
    pl.add_argument("--prop", default="youtube-en")
    p = sub.add_parser("check")
    p.add_argument("text")
    p.add_argument("--topic", default="")
    a = ap.parse_args(argv)
    if a.cmd == "status":
        c = cfg()
        print("account: " + ("CONFIRMED by the owner" if c.get("account_status") == "active" else why_inactive(c)))
        for prop in (c.get("properties") or {}):
            print(f"  {prop:15} links {'ON' if active(c, prop) else 'OFF'}  ({property_status(prop, c)})")
        print("website merchants (site/affiliates.json):")
        for key, m in merchants().items():
            terms = "" if key == "amazon" else (f"  commission {m['commission_rate']}" if m.get("commission_rate")
                                                 else "  commission: not verified")
            print(f"  {m.get('name', key):8} {'ON ' if m.get('enabled') else 'OFF'}  {m.get('status', '?')}{terms}")
            for step in m.get("verify_before_enabling", []) if not m.get("enabled") else []:
                print(f"      owner to verify: {step}")
        ok, why = razer_gate()
        print("Razer activation gate (owner Nov 30): " + ("PASS: links may show on " + ", ".join(RAZER_ALLOWED_PAGES)
                                                          if ok else "CLOSED (links stay off)"))
        for w in why:
            print(f"  - {w}")
        due = razer_recheck_reminder()
        if due:
            print(f"  REMINDER (needs owner): {due}")
        gok, gwhy = gamestop_gate()
        print("GameStop + Newegg (Rakuten network): DISCONTINUED permanently (owner Dec 1, 2026); gate " + ("PASS?!" if gok else "CLOSED"))
        for w in gwhy:
            print(f"  - {w}")
        warn = razer_inactivity_warning()
        if warn:
            print(f"  WARNING: {warn}")
        print("  never (permanent): " + "; ".join(RAZER_PROHIBITED))
        return
    if a.cmd == "plan":
        rows = plan(a.prop)
        print(f"{a.prop}: links {'ON' if active(prop=a.prop) else 'OFF (' + why_inactive(prop=a.prop) + ')'}")
        for r in rows:
            print(f"  {r['video']}  {r['title']:<60}  links: {', '.join(r['sets']) or 'none (not relevant)'}"
                  + (f"  (skipped: {', '.join(r['skipped'])})" if r["skipped"] else ""))
        return
    probs = check(a.text, a.topic)
    print("ok" if not probs else "\n".join("- " + p for p in probs))
    sys.exit(1 if probs else 0)


if __name__ == "__main__":
    main()
