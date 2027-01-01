"""English channel description with COUNTED links (owner Nov 29, "Website traffic, audience conversion and revenue" #4:
"Prominent channel profile links... Measure actual website clicks"). Same text as before; each link now goes through a
counted /v/ path (studio.sitelinks.CHANNEL_LINKS), so Cloudflare shows how many people reach the site from the channel
page. No affiliate link: YouTube isn't a listed Associates property (studio/affiliate.py).

Dec 23 (decision counts-from-data): the map's spot count is computed from site/map-pins.json the way the site build
counts it (tools/site_guides.py SPOTS_N), never typed; `set` sends the current number. Every change of the channel page
is appended to content/learn/channel-branding.json ("history").

    python -m studio.channel_en show
    python -m studio.channel_en set ["why"]   # ~51 quota units; reads it back, logs the change with the reason
"""
import datetime as dt
import json
import sys
import time
from pathlib import Path

from .youtube_upload import req, token

ROOT = Path(__file__).resolve().parent.parent
PINS = ROOT / "site" / "map-pins.json"
BRANDING_LOG = ROOT / "content" / "learn" / "channel-branding.json"
API = "https://youtube.googleapis.com/youtube/v3/channels"


def spot_count(path=PINS):
    """Trackable map spots exactly as the site shows them: every pin except the 'places' map labels
    (tools/site_guides.py SPOTS_N). Decision counts-from-data: never a hand-maintained number."""
    pins = json.loads(Path(path).read_text())["pins"]
    return sum(1 for p in pins if p.get("cat") != "places")


def description(spots=None):
    n = spot_count() if spots is None else spots
    return (
        "GTA 6 answers, pinned on Rockstar's official map: where to find secrets, cars, shops and animals, and how things "
        "work. Plus PS5, Xbox and PC fixes for players. No story spoilers. 🗺️🌴\n\n"
        f"🗺️ Free interactive GTA 6 map ({n} spots): https://vicereplay.com/v/channel-map/\n"
        "✅ Track what you've found (free, no account): https://vicereplay.com/v/channel-progress/\n"
        "🚗 Keep, register and sell cars: https://vicereplay.com/v/channel-cars/\n"
        "🔥 All guides: https://vicereplay.com/v/channel-guides/\n\n"
        "Subscribe: new spots on the map every week.\n\n"
        "How we check: game facts are compared across guides, and when they disagree we say so. Console steps come mainly from "
        "PlayStation, Xbox and Microsoft support. The voice is computer-made.\n\n"
        "Español: @vicereplayes\n\n"
        "Independent fan channel. Not affiliated with Rockstar Games or Take-Two Interactive. Map: Rockstar Games' official "
        "Leonida map.")


DESCRIPTION = description()


def log_branding(lang, field, before, after, why, path=None):
    """Append one channel-page change to content/learn/channel-branding.json "history" (the Nov 29 record's keys stay)."""
    p = Path(path or BRANDING_LOG)
    data = json.loads(p.read_text()) if p.exists() else {}
    data.setdefault("history", []).append({
        "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"), "lang": lang, "field": field,
        "before": before, "after": after, "why": why})
    p.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def current(tok):
    ch, _ = req("GET", API + "?part=brandingSettings,snippet&mine=true", tok)
    return ch["items"][0]


def set_description(tok, why="channel_en set"):
    text = description()
    it = current(tok)
    if it["snippet"]["title"] != "Vice Replay":
        sys.exit(f"refusing: the token is for '{it['snippet']['title']}', not the English Vice Replay channel")
    bs = it["brandingSettings"].setdefault("channel", {})
    before = bs.get("description")
    if before == text:
        print("English channel description already up to date: nothing sent.")
        return True
    bs["description"] = text
    req("PUT", API + "?part=brandingSettings", tok, {"id": it["id"], "brandingSettings": {"channel": bs}})
    for wait in (0, 30, 60, 90):  # read-back can lag (Nov 29, Spanish channel)
        time.sleep(wait)
        if current(tok)["brandingSettings"]["channel"].get("description") == text:
            print("English channel description updated and read back: matches.")
            log_branding("en", "description", before, text, why)
            return True
    print("English channel description sent, but the read-back DIFFERS.")
    log_branding("en", "description", before, text, why + " (sent; read-back DIFFERED)")
    return False


if __name__ == "__main__":
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in sys.argv[1:]):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in sys.argv[1:]) else 2)
    tok = token()
    if sys.argv[1:2] == ["set"]:
        raise SystemExit(0 if set_description(tok, *sys.argv[2:3]) else 1)
    print(current(tok)["brandingSettings"]["channel"].get("description", ""))
