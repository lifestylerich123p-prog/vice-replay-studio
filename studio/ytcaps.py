"""Per-channel YouTube capability registry (owner Nov 30: "Maintain a capability registry for both English and Spanish
channels ... Do not assume both channels have identical permissions ... Once completed, retry the affected official
API operations").

    python -m studio.ytcaps            # refresh from the API (2 units) and print both channels
    python -m studio.ytcaps --show     # print the stored registry only

Each feature has a value and where it came from:
* api: read from the official Data API (channels.status: longUploadsStatus "allowed" = the channel is verified;
  "eligible" = verification would unlock it; "disallowed" = blocked).
* observed: the result of a real official API call (thumbnails.set 403 = custom thumbnails not available yet).
* manual: no documented public API (Related video on Shorts, pinning a comment, Test & Compare, Studio feature
  eligibility pages, external-link eligibility): these go to the owner-action queue (studio.owner_actions), never to
  browser automation or private endpoints.
When a channel turns verified, BLOCKED thumbnails are re-tried by `python -m studio.thumbnail_ops retry-blocked`.
Store: content/learn/channel-capabilities.json.
"""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "channel-capabilities.json"
MANUAL = {
    "intermediate_features": "Studio > Settings > Channel > Feature eligibility (no public API)",
    "advanced_features": "Studio > Settings > Channel > Feature eligibility (no public API)",
    "related_video_on_shorts": "Studio > Shorts > Details > Related video (no public API)",
    "comment_pinning": "Studio or the watch page: pin our comment (the API can post comments, not pin them)",
    "external_links": "depends on advanced features / channel standing (no public API); Shorts description links "
                      "are not clickable, so never rely on them",
    "test_and_compare": "Studio > video > Test & compare (title/thumbnail testing; no public API endpoint found)",
}


def load(path=None):
    p = Path(path or STORE)
    return json.loads(p.read_text()) if p.exists() else {}


def from_status(status, observed=None):
    """Registry entry for one channel from channels.status + observed API results (pure, tested)."""
    lus = (status or {}).get("longUploadsStatus")
    verified = {"allowed": True, "eligible": False, "disallowed": False}.get(lus)
    thumbs = (observed or {}).get("custom_thumbnails")
    if thumbs is None and verified is True:
        thumbs = {"value": None, "source": "unknown until the first thumbnails.set on this channel"}
    elif thumbs is None:
        thumbs = {"value": False, "source": "api: channel not verified (custom thumbnails need verification)"}
    entry = {"verified": {"value": verified, "source": f"api: longUploadsStatus={lus}"},
             "custom_thumbnails": thumbs,
             "monetization_enabled": {"value": (status or {}).get("isChannelMonetizationEnabled"), "source": "api"}}
    entry.update({k: {"value": None, "source": "manual: " + v} for k, v in MANUAL.items()})
    return entry


def observed_thumbs(lang, ops=None):
    from . import thumbnail_ops
    ops = thumbnail_ops.history() if ops is None else ops
    last = [r for r in ops if r.get("lang") == lang and r.get("result") in ("SUCCESS", "BLOCKED")]
    if not last:
        return None
    r = last[-1]
    return {"value": r["result"] == "SUCCESS", "source": f"observed: thumbnails.set {r['result']} on {r['t'][:10]} ({r['video']})"}


def refresh():
    import urllib.request
    from . import thumbnail_ops
    out = {}
    for lang in ("en", "es"):
        tok = thumbnail_ops.token_for_lang(lang)
        req = urllib.request.Request("https://youtube.googleapis.com/youtube/v3/channels?part=status,snippet&mine=true",
                                     headers={"Authorization": f"Bearer {tok}"})
        with urllib.request.urlopen(req, timeout=30) as r:
            it = (json.load(r).get("items") or [{}])[0]
        out[lang] = {"channel_id": it.get("id"), "title": it.get("snippet", {}).get("title"),
                     "read_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                     **from_status(it.get("status"), {"custom_thumbnails": observed_thumbs(lang)}
                                   if observed_thumbs(lang) else None)}
    STORE.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    if out.get("es", {}).get("verified", {}).get("value") is False or out.get("en", {}).get("verified", {}).get("value") is False:
        from . import owner_actions
        for lang in ("en", "es"):
            if out[lang]["verified"]["value"] is False:
                owner_actions.add(f"verify:{lang}", lang, "Verify the channel (phone) to unlock custom thumbnails and "
                                  "intermediate features", "https://www.youtube.com/verify",
                                  "sign in as this channel, verify with a phone number; the system then re-tries its "
                                  "blocked thumbnails by itself", 1,
                                  why=f"YouTube API longUploadsStatus={out[lang]['verified']['source']}")
    return out


def lines(reg):
    out = []
    for lang, c in reg.items():
        v = c["verified"]["value"]
        t = c["custom_thumbnails"]["value"]
        out.append(f"{lang} {c.get('title')}: verified {v} ({c['verified']['source']}); custom thumbnails {t} "
                   f"({c['custom_thumbnails']['source']}); manual-only: related video, pinning, Test & Compare")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.ytcaps", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv)
    reg = load() if a.show else refresh()
    print("\n".join(lines(reg)) if reg else "no registry yet (run without --show)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
