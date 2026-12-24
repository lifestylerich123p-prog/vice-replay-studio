"""English channel description with COUNTED links (owner Nov 29, "Website traffic, audience conversion and revenue" #4:
"Prominent channel profile links... Measure actual website clicks"). Same text as before; each link now goes through a
counted /v/ path (studio.sitelinks.CHANNEL_LINKS), so Cloudflare shows how many people reach the site from the channel
page. No affiliate link: YouTube isn't a listed Associates property (studio/affiliate.py).

    python -m studio.channel_en show
    python -m studio.channel_en set      # ~51 quota units; reads it back
"""
import sys
import time

from .youtube_upload import req, token

API = "https://youtube.googleapis.com/youtube/v3/channels"
DESCRIPTION = (
    "GTA 6 answers, pinned on Rockstar's official map: where to find shops, secrets, cars and animals, and how things "
    "work (cars, money, controls). Every fact checked in 2+ sources; no story spoilers. 🗺️🌴\n\n"
    "🗺️ Free interactive GTA 6 map (52 spots): https://vicereplay.com/v/channel-map/\n"
    "✅ Track what you've found (free, no account): https://vicereplay.com/v/channel-progress/\n"
    "🚗 Keep, register and sell cars: https://vicereplay.com/v/channel-cars/\n"
    "🔥 All guides: https://vicereplay.com/v/channel-guides/\n\n"
    "A new GTA 6 Map Spot every morning, how-to tutorials every week.\n\n"
    "Español: @vicereplayes\n\n"
    "Independent fan channel. Not affiliated with Rockstar Games or Take-Two Interactive. Map: Rockstar Games' official "
    "Leonida map.")


def current(tok):
    ch, _ = req("GET", API + "?part=brandingSettings,snippet&mine=true", tok)
    return ch["items"][0]


def set_description(tok):
    it = current(tok)
    if it["snippet"]["title"] != "Vice Replay":
        sys.exit(f"refusing: the token is for '{it['snippet']['title']}', not the English Vice Replay channel")
    bs = it["brandingSettings"].setdefault("channel", {})
    if bs.get("description") == DESCRIPTION:
        print("English channel description already up to date: nothing sent.")
        return True
    bs["description"] = DESCRIPTION
    req("PUT", API + "?part=brandingSettings", tok, {"id": it["id"], "brandingSettings": {"channel": bs}})
    for wait in (0, 30, 60, 90):  # read-back can lag (Nov 29, Spanish channel)
        time.sleep(wait)
        if current(tok)["brandingSettings"]["channel"].get("description") == DESCRIPTION:
            print("English channel description updated and read back: matches.")
            return True
    print("English channel description sent, but the read-back DIFFERS.")
    return False


if __name__ == "__main__":
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in sys.argv[1:]):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in sys.argv[1:]) else 2)
    tok = token()
    if sys.argv[1:2] == ["set"]:
        raise SystemExit(0 if set_description(tok) else 1)
    print(current(tok)["brandingSettings"]["channel"].get("description", ""))
