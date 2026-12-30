"""Content mix vs the owner's targets (Phase 3, Nov 26: "40% location guides, 25% secrets and Easter eggs, 15% gameplay
experiments and discoveries, 10% interactive map tutorials, 10% experimental content. Adjust these percentages based
on actual performance. Do not permanently eliminate a format based on one unsuccessful video").

    python -m studio.mix            # booked Shorts in the next 14 days per channel, share per category vs target
                                    # (routine slots only; Dec 23: the daily How-To slot's bookings on their own line)

Targets live in config/channel.json `content_mix` (edit there when results say so). An episode can name its
category with "category"; otherwise it's inferred: media/site demo or map tutorial -> map_tutorial; owner gameplay or
"gameplay_experiment" -> gameplay; "experiment" -> experimental; a secret / easter egg / creature (claim_status set on a
sensitive topic) -> secrets; a map card or "where/location" -> location; anything else -> experimental.
"""
import datetime as dt
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = {"location": 30, "map_tutorial": 5, "map_scale": 5, "tutorial": 25, "secrets": 15, "ranking": 10, "experimental": 10, "gameplay": 0}
SECRET = re.compile(r"easter egg|secret|secreto|hidden|bigfoot|skunk ape|ufo|ghost|portal|backrooms|silent hill|turtles|"
                    r"red dead|dexter|crab|panther|bear|fox|alligator", re.I)


def targets():
    try:
        t = json.loads((ROOT / "config" / "channel.json").read_text()).get("content_mix") or DEFAULT
        return {k: v for k, v in t.items() if not k.startswith("_")}
    except (OSError, ValueError):
        return DEFAULT


def category(ep):
    if ep.get("category"):
        return ep["category"]
    blob = json.dumps(ep.get("short") or [], ensure_ascii=False)
    if "media/site/" in blob or (ep.get("format") == "tutorial" and "interactive map" in (ep.get("short_title") or "").lower()):
        return "map_tutorial"
    if "media/gameplay" in blob or ep.get("gameplay_experiment"):
        return "gameplay"
    blob_t = " ".join([ep.get("slug", ""), ep.get("short_title") or "", ep.get("format") or ""])
    if ep.get("map_scale") or re.search(r"map[- ]size|map[- ]scale|how big|tama[nñ]o del mapa", blob_t, re.I):
        return "map_scale"  # owner Phase 10 #7: map-scale visualizations are their own 10%
    if ep.get("experiment"):
        return "experimental"
    text = " ".join([ep.get("slug", ""), ep.get("short_title") or ""])
    # owner Nov 28: comparisons/rankings and gameplay tutorials are their own shares
    if re.search(r"\branked\b|ranking|\btier\b|\bvs\b|versus|compar", text, re.I):
        return "ranking"
    if SECRET.search(text):
        return "secrets"
    if '"type": "map"' in blob or re.search(r"where|location|d[oó]nde|dealership|shop|store", text, re.I):
        return "location"
    if re.search(r"how[- ]to|c[oó]mo|tutorial|skip[- ]time|\bguide\b", text, re.I):
        return "tutorial"
    return "experimental"


def _howto_slots():
    """{lang: [How-To slot times]} (the gate's own config, studio/approvals.auto_cfg)."""
    from . import approvals
    return {lang: list(approvals.auto_cfg(p).get("howto_slots") or [])
            for lang, p in (("en", "youtube-en"), ("es", "youtube-es"))}


def booked(days=14, now=None, slots="routine"):
    """{lang: Counter(category)} of Shorts booked from today for `days` days. Owner Dec 23 (decision howto-daily-dec23):
    the content-mix shares are over the ROUTINE slots only (slots="routine", the default); slots="howto" counts the
    How-To slot bookings (reported on their own line), slots="all" both."""
    now = now or dt.datetime.now()
    end = (now + dt.timedelta(days=days)).date().isoformat()
    q = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text())["items"]
    hs = _howto_slots() if slots != "all" else {"en": [], "es": []}
    from . import lanes  # Dec 24: a video without GTA 6 has its own slot and is in no GTA 6 share
    out = {"en": Counter(), "es": Counter()}
    for it in q:
        for lang in ("en", "es"):
            slot = it.get(lang)
            if slot and now.date().isoformat() <= slot[0] <= end and it.get("item", "short") == "short":
                at_howto = slot[1] in hs[lang]
                if (slots == "routine" and at_howto) or (slots == "howto" and not at_howto):
                    continue
                p = ROOT / "episodes" / f"{it['slug']}.json"
                if p.exists():
                    ep = json.loads(p.read_text())
                    if (lanes.lane(ep) or ep.get("trial")) and slots != "all":  # Dec 29: + test-week Shorts
                        continue
                    out[lang][category(ep)] += 1
    return out


def main():
    t = targets()
    hb = booked(slots="howto")
    for lang, c in booked().items():
        n = sum(c.values()) or 1
        print(f"{'English' if lang == 'en' else 'Spanish'} channel, next 14 days ({sum(c.values())} Shorts at the routine "
              f"slots):")
        for k, want in t.items():
            have = round(100 * c.get(k, 0) / n)
            flag = "" if abs(have - want) <= 10 else ("  <- under" if have < want else "  <- over")
            print(f"  {k:13} {have:3}% (target {want}%){flag}")
        print(f"  How-To slot bookings (not in the mix shares): {sum(hb[lang].values())}"
              + (f" ({', '.join(f'{k} {v}' for k, v in hb[lang].most_common())})" if hb[lang] else ""))
    print("gameplay needs the owner's recordings (media/gameplay); until then its share goes to map tutorials + location (rights/gameplay-sources.md).")


if __name__ == "__main__":
    main()
