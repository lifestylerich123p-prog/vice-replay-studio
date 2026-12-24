"""Vice Replay channel page: description, keywords and the trailer non-subscribers see (owner, Nov 24, 2026: "continue to
modify channel and system to help get better views"). Nov 29: owner approved docs/CHANNEL-PAGE-PROPOSAL.md (English):
map/how-to description + map secrets guide as the trailer.

Why (Nov 24 data): YouTube search brought 22% of our views and the map / "where to find" Shorts are the format that
works, but the description led with streamer news and the channel trailer was a long video with 0 views.

    python tools/channel_branding.py            # show what would change (1 quota unit)
    python tools/channel_branding.py --apply    # update it (~50 units)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from studio import channel_en  # noqa: E402
from studio.flops import API, get, token  # noqa: E402
from studio.youtube_upload import channel_ids, req  # noqa: E402

# Dec 23: one description for the English channel page, from studio/channel_en.py (counted /v/ links + the map's spot
# count computed from site/map-pins.json, decision counts-from-data). The old copy here still said "52 spots" with
# uncounted links, so an --apply would have reverted both.
DESCRIPTION = channel_en.description()

KEYWORDS = ('"GTA 6" "GTA VI" "GTA 6 map" "GTA 6 easter eggs" "GTA 6 secrets" "GTA 6 locations" "where to find GTA 6" '
            '"GTA 6 interactive map" "GTA 6 tips" "GTA 6 news" "Vice City" Leonida "Grand Theft Auto VI" "GTA 6 Shorts" '
            '"GTA 6 tier list" "GTA 6 Ultimate Edition" "Vice Replay"')
TRAILER = "nbxIU7S67c4"  # Nov 29 owner "update channel page": the map secrets long guide (was jQbv5GPR3dk, a tier list)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    tok = token()
    cid = channel_ids()["en"]
    ch = get(tok, "channels", part="brandingSettings", id=cid)["items"][0]
    b = ch["brandingSettings"]
    cur = b.get("channel", {})
    print("trailer:", cur.get("unsubscribedTrailer"), "->", TRAILER)
    print("keywords changed:", cur.get("keywords") != KEYWORDS)
    print("description changed:", cur.get("description") != DESCRIPTION)
    if not a.apply:
        return
    b["channel"] = dict(cur, description=DESCRIPTION, keywords=KEYWORDS, unsubscribedTrailer=TRAILER)
    req("PUT", API + "channels?part=brandingSettings", tok, {"id": cid, "brandingSettings": b})
    after = get(tok, "channels", part="brandingSettings", id=cid)["items"][0]["brandingSettings"]["channel"]
    print("applied:", after.get("unsubscribedTrailer") == TRAILER, after.get("keywords") == KEYWORDS)
    for field, key, new in (("description", "description", DESCRIPTION), ("keywords", "keywords", KEYWORDS),
                            ("trailer", "unsubscribedTrailer", TRAILER)):
        if cur.get(key) != new:  # Dec 23: appended to channel-branding.json "history" (the Nov 29 record stays)
            channel_en.log_branding("en", field, cur.get(key), after.get(key), "tools/channel_branding.py --apply")


if __name__ == "__main__":
    main()
