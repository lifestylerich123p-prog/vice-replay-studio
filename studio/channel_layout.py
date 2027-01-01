"""Channel home pages (Nov 22, 2026; owner: "continue to check and find ways to upgrade the channel, all the best").

    python -m studio.channel_layout            # show both channels' sections and trailer (1-2 quota units)
    python -m studio.channel_layout apply      # set the English channel's trailer for non-subscribers (TRAILER)

The home rows moved to studio/channel_home.py + config/channel-home.json on Jan 1, 2027 (this command used to add them
and would have put the old ones back).
"""
import sys

from .youtube_es import config
from .youtube_upload import req, token, token_for

TRAILER = "EJOdYW3sx44"  # "GTA 6 This Week: $3.79 Billion, a 99 and 68M Views" (public Sun Nov 22, 2:30 PM ET)
API = "https://youtube.googleapis.com/youtube/v3"


def sections(tok):
    r, _ = req("GET", f"{API}/channelSections?part=snippet,contentDetails&mine=true", tok)
    return r.get("items", [])


def set_trailer(tok, video_id):
    v, _ = req("GET", f"{API}/videos?part=status&id={video_id}", tok)
    items = v.get("items") or []
    if not items or items[0]["status"].get("privacyStatus") != "public":
        print(f"trailer: {video_id} isn't public yet; left as it is")
        return
    c, _ = req("GET", f"{API}/channels?part=brandingSettings&mine=true", tok)
    ch = c["items"][0]
    b = ch["brandingSettings"]
    if b.get("channel", {}).get("unsubscribedTrailer") == video_id:
        print("trailer: already set")
        return
    b.setdefault("channel", {})["unsubscribedTrailer"] = video_id
    req("PUT", f"{API}/channels?part=brandingSettings", tok, {"id": ch["id"], "brandingSettings": {"channel": b["channel"]}})
    print(f"trailer: set to {video_id}")


def main(argv=None):
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(a.startswith("-") for a in argv or ()):
        print(__doc__)
        raise SystemExit(0 if any(a in ("-h", "--help") for a in argv) else 2)
    cfg = config()
    en_id, es_id = cfg["vice-replay"]["channel_id"], cfg["vice-replay-es"]["channel_id"]
    en, es = token(), token_for(es_id, "YT_SPANISH_REFRESH_TOKEN")
    en_s, es_s = sections(en), sections(es)
    for label, items in (("English", en_s), ("Spanish", es_s)):
        print(f"{label}: " + (", ".join(f"{it['snippet']['type']}:{it['snippet'].get('title') or ''}" for it in items) or "no sections"))
    if len(sys.argv) < 2 or sys.argv[1] != "apply":
        return
    print("home rows: python -m studio.channel_home (config/channel-home.json); this command only sets the trailer")
    set_trailer(en, TRAILER)


if __name__ == "__main__":
    main(sys.argv[1:])
