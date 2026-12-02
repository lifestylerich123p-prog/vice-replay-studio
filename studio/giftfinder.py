"""Bilingual GTA 6 gift finder (owner Dec 2, "CHRISTMAS 2026 GROWTH AND MONETIZATION CAMPAIGN" #3).

Deterministic and static: site/holiday-gifts.json is a small product list; `table()` precomputes the matching items for
every combination of answers, so the page script only looks a key up (no logic in JavaScript to drift from the tests).

Rules (tests/test_giftfinder.py):
- Platform: an item shows only for consoles it is listed for. "unknown" (the shopper doesn't know the console) never
  gets a console-specific item: only platform-neutral items plus the advice to find out first.
- Budget: an item joins a budget band only when its maker's list price was read directly (budget_evidence with a URL
  and a date). Without evidence it shows under "any budget" only. Bands are list-price classes, never current offers.
- Already owns GTA 6: the game itself is dropped.
- Category and physical/digital filters are exact; "any" keeps everything.
- Affiliate links are only Amazon (vicereplay.com is the listed property) or Razer when its gate is open; gift cards,
  merch and digital codes get no affiliate link unless an item says the program covers it (owner: don't assume).

    python -m studio.giftfinder            # summary: items per platform/budget, items without budget evidence
"""
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "holiday-gifts.json"

PLATFORMS = ("ps5", "ps5pro", "xsx", "xss", "unknown")
BUDGETS = ("any", "under50", "under100", "over100")      # under100 includes under50
CATEGORIES = ("any", "game", "controller", "headset", "storage", "remote", "charging", "giftcard", "merch")
FORMS = ("any", "physical", "digital")
OWNS = ("no", "yes")
BAND_MAX = {"under50": 50, "under100": 100}


def load(path=DATA):
    return json.load(open(path, encoding="utf-8"))


def band_ok(item, budget):
    """True when the item belongs in this budget choice (list-price class with evidence, never a current offer)."""
    if budget == "any":
        return True
    ev = item.get("budget_evidence") or {}
    price = ev.get("list_price_usd")
    if not (isinstance(price, (int, float)) and ev.get("url") and ev.get("read")):
        return False
    if budget == "over100":
        return price >= 100
    return price < BAND_MAX[budget]


def matches(item, platform, budget, owns, category, form):
    plats = item.get("platforms") or []
    if platform == "unknown":
        if plats != ["any"]:
            return False
    elif plats != ["any"] and platform not in plats:
        return False
    if owns == "yes" and item.get("category") == "game":
        return False
    if category != "any" and item.get("category") != category:
        return False
    if form != "any" and item.get("form") != form:
        return False
    return band_ok(item, budget)


def recommend(items, platform="unknown", budget="any", owns="no", category="any", form="any"):
    for name, val, allowed in (("platform", platform, PLATFORMS), ("budget", budget, BUDGETS), ("owns", owns, OWNS),
                               ("category", category, CATEGORIES), ("form", form, FORMS)):
        if val not in allowed:
            raise ValueError(f"{name}={val!r} not in {allowed}")
    out = [it for it in items if matches(it, platform, budget, owns, category, form)]
    return sorted(out, key=lambda it: (it.get("rank", 50), it["id"]))


def key(platform, budget, owns, category, form):
    return "|".join((platform, budget, owns, category, form))


def table(items):
    """Every answer combination -> ordered item ids (what the page script looks up)."""
    return {key(*combo): [it["id"] for it in recommend(items, *combo)]
            for combo in itertools.product(PLATFORMS, BUDGETS, OWNS, CATEGORIES, FORMS)}


def problems(data):
    """Data errors that would mislead a shopper (run by the tests and the site build)."""
    out, ids = [], set()
    for it in data["items"]:
        i = it.get("id")
        if i in ids:
            out.append(f"duplicate id {i}")
        ids.add(i)
        if it.get("category") not in CATEGORIES[1:]:
            out.append(f"{i}: unknown category {it.get('category')}")
        if it.get("form") not in FORMS[1:]:
            out.append(f"{i}: unknown form {it.get('form')}")
        plats = it.get("platforms") or []
        if not plats or (plats != ["any"] and not set(plats) <= set(PLATFORMS[:-1])):
            out.append(f"{i}: platforms must be ['any'] or a subset of {PLATFORMS[:-1]}")
        for lang in ("en", "es"):
            if not (it.get(lang) or {}).get("name") or not (it.get(lang) or {}).get("why"):
                out.append(f"{i}: missing {lang} name/why")
        if it.get("tested"):
            out.append(f"{i}: 'tested' must stay false (we don't claim hands-on testing)")
        evs = it.get("evidence") or []
        if not evs or not all(e.get("url") and e.get("read") and e.get("supports") for e in evs):
            out.append(f"{i}: evidence needs at least one source with url, read date and what it supports")
        if not it.get("assets"):
            out.append(f"{i}: assets (image/asset permission note) missing")
        if not it.get("claims_short"):
            out.append(f"{i}: claims_short (what a Short may say) missing")
        ev = it.get("budget_evidence")
        if ev is not None and not (ev.get("url") and ev.get("read") and isinstance(ev.get("list_price_usd"), (int, float))):
            out.append(f"{i}: budget_evidence needs url, read date and list_price_usd")
        for link in it.get("links") or []:
            m, url = link.get("merchant"), link.get("url", "")
            if m == "amazon" and not url.startswith("https://www.amazon.com/"):
                out.append(f"{i}: Amazon links must be direct amazon.com links")
            if m == "amazon" and it.get("category") in ("giftcard", "merch") and not it.get("commission_verified"):
                out.append(f"{i}: no Amazon link on a {it.get('category')} item until its commission is verified")
            if m not in ("amazon", "razer", "official"):
                out.append(f"{i}: merchant {m} not allowed (Amazon, Razer when gated, or official non-affiliate pages)")
            for bad in ("$", "€", "price", "precio", "deal", "oferta", "only ", "left in stock", "hurry"):
                if bad in json.dumps(link.get("label_en", "") + link.get("label_es", "")).lower():
                    out.append(f"{i}: link label mentions price/scarcity ({bad.strip()})")
    return out


def main():
    data = load()
    items = data["items"]
    probs = problems(data)
    t = table(items)
    print(f"gift finder: {len(items)} items, {len(t)} answer combinations, {len(probs)} data problem(s)")
    for p in probs:
        print("  PROBLEM", p)
    for plat in PLATFORMS:
        print(f"  {plat:8} any budget: {len(t[key(plat, 'any', 'no', 'any', 'any')])} items; "
              f"under $50 list: {len(t[key(plat, 'under50', 'no', 'any', 'any')])}")
    print("  without budget evidence (any budget only):",
          ", ".join(it["id"] for it in items if not it.get("budget_evidence")) or "none")
    return 1 if probs else 0


if __name__ == "__main__":
    raise SystemExit(main())
