"""Rights registry and rights gate: no footage enters a video unless a rights record allows it for that destination.

Source of truth: rights/registry.json (human-readable, committed). It is mirrored into database/vice.db.
A file or URL that matches no record is BLOCKED (default deny). Recognizing a streamer, crediting them, adding
subtitles or cropping does NOT create permission; only the owner's own recordings, Rockstar's fan policy (for
official material, with its limits) and a campaign's written terms do.

    python -m studio.vice rights                   # list records
    python -m studio.vice rights media/trailer/extended-look-swamp-airboat.mp4 --dest vice-replay
"""
import datetime as dt
import fnmatch
import json
from pathlib import Path

from . import db

ROOT = db.ROOT
REGISTRY = ROOT / "rights" / "registry.json"

ROCKSTAR_POLICY = "https://support.rockstargames.com/articles/7bNaeoMFTV0iUDGhStTXvz"

SEED = [
    {"id": "rockstar-official-screens", "asset_class": "official screenshots", "match": ["media/official/*"],
     "owner": "Rockstar Games / Take-Two Interactive",
     "permission": "Rockstar policy on posting copyrighted Rockstar material (fan use with commentary)",
     "license_url": ROCKSTAR_POLICY, "commercial_use": "tolerated, not licensed (Take-Two may remove at any time)",
     "creator_restrictions": "no strip-club/sexualized shots (content/owner.md list); no story spoilers; no Rockstar logos",
     "music_rights": "n/a (stills)", "campaign": None, "attribution": "description keeps the 'not affiliated' line",
     "expires": None, "content_id_risk": "low", "platforms_allowed": ["YouTube", "Instagram", "TikTok", "vicereplay.com"],
     "destinations_allowed": ["vice-replay", "vice-replay-es"], "status": "conditional",
     "notes": "Backgrounds only, under our own commentary."},
    {"id": "rockstar-official-gameplay", "asset_class": "official gameplay video (Extended Look / trailers)",
     "match": ["media/trailer/*"], "owner": "Rockstar Games / Take-Two Interactive",
     "permission": "Rockstar policy (fan use); short excerpts under original commentary",
     "license_url": ROCKSTAR_POLICY, "commercial_use": "tolerated, not licensed",
     "creator_restrictions": "never a whole trailer; clip audio always dropped; short excerpts only; no violence focus in first 7 s",
     "music_rights": "BLOCKED: trailer songs/score are Content ID matched; audio must be removed",
     "campaign": None, "attribution": "'Footage: official Rockstar gameplay' in the description",
     "expires": None, "content_id_risk": "medium if any original audio is kept; low with audio dropped",
     "platforms_allowed": ["YouTube", "Instagram", "TikTok"], "destinations_allowed": ["vice-replay", "vice-replay-es"],
     "status": "conditional", "notes": "Each clip was reviewed at full size before it was added (content/owner.md)."},
    {"id": "owner-gameplay", "asset_class": "owner's own gameplay recordings", "match": ["media/gameplay/*"],
     "owner": "Recording: the owner. Game content: Rockstar Games",
     "permission": "Owner's capture + Rockstar fan policy", "license_url": ROCKSTAR_POLICY,
     "commercial_use": "tolerated, not licensed (same as every monetized GTA channel)",
     "creator_restrictions": "radio/music OFF when recording; no cutscenes, endings, in-game TV shows; nothing from leaked copies",
     "music_rights": "game radio/score blocked; record with music off", "campaign": None,
     "attribution": "none required", "expires": None, "content_id_risk": "low with radio off",
     "platforms_allowed": ["YouTube", "Instagram", "TikTok", "vicereplay.com"],
     "destinations_allowed": ["vice-replay", "vice-replay-es"], "status": "cleared",
     "notes": "Most original source we have. Folder is empty as of Nov 20: owner still needs to record."},
    {"id": "owner-hardware-photos", "asset_class": "owner's own photos/video of their own console hardware and settings screens", "match": ["media/hardware/*"], "owner": "Photos: the owner. Hardware: its manufacturer (shown as the product, never as our branding)", "permission": "owner's own capture of hardware they own", "license_url": None, "commercial_use": "yes (own photos; product shown factually in a how-to)", "creator_restrictions": "no serial numbers, receipts, addresses, faces or other personal details in frame; no manufacturer logos used as our branding; steps only from the manufacturer's own instructions; no Rockstar assets on these cards", "music_rights": "n/a (photos; any video captured with sound off)", "campaign": None, "attribution": "none required", "expires": None, "content_id_risk": "none", "platforms_allowed": ["YouTube", "Instagram", "TikTok", "vicereplay.com"], "destinations_allowed": ["vice-replay", "vice-replay-es"], "status": "cleared", "notes": "Owner Dec 7 'Post-deployment growth priorities' #3: authentic hardware imagery for the PS5 SSD install Short. Not committed (public repo, private surroundings): pulled from the owner's Drive drop like media/gameplay. Shot list: rights/gameplay-shot-list.md #22."},
    {"id": "vice-replay-theme", "asset_class": "music", "match": ["assets/music/vice-replay-theme.wav"],
     "owner": "Vice Replay (generated by studio.sound)", "permission": "own work", "license_url": None,
     "commercial_use": "yes", "creator_restrictions": None, "music_rights": "owned", "campaign": None,
     "attribution": None, "expires": None, "content_id_risk": "none",
     "platforms_allowed": ["YouTube", "Instagram", "TikTok"], "destinations_allowed": ["vice-replay", "vice-replay-es"],
     "status": "cleared", "notes": "Never on campaign clips (campaign rules: original audio only)."},
    {"id": "kokoro-voice", "asset_class": "AI narration voice", "match": ["assets/voice/*", "voice:kokoro"],
     "owner": "hexgrad/Kokoro-82M", "permission": "Apache-2.0 model licence",
     "license_url": "https://huggingface.co/hexgrad/Kokoro-82M", "commercial_use": "yes",
     "creator_restrictions": "not allowed on campaigns that ban AI content (Lacy)", "music_rights": "n/a",
     "campaign": None, "attribution": None, "expires": None, "content_id_risk": "none",
     "platforms_allowed": ["YouTube", "Instagram", "TikTok"], "destinations_allowed": ["vice-replay", "vice-replay-es"],
     "status": "cleared", "notes": "Disclose AI voice if YouTube's altered-content question applies (it doesn't for narration)."},
    {"id": "campaign:lacy-gta6", "asset_class": "streamer footage via campaign",
     "match": ["campaign:lacy-gta6", "https://www.youtube.com/channel/UCeoZXkaJDtdTHafgoZeDcAA*", "https://twitch.tv/lacy*",
               "https://www.twitch.tv/lacy*", "output/clips/lacy-gta6/*", "media/campaign/lacy-gta6/*"],
     "owner": "Lacy (streamer)", "permission": "Campaign terms: $12,500 LACY GTA VI Marathon Pool (Reach, Content Rewards)",
     "license_url": "https://reachclipping.com/LACYGTA", "commercial_use": "only as campaign clips, paid per campaign terms",
     "creator_restrictions": "Lacy primary focus; never negative; NO logos of any kind; no AI voice/visuals; #LACY and his name; no reposts",
     "music_rights": "original stream audio only; no added music", "campaign": "lacy-gta6",
     "attribution": "LACY in caption or text overlay, #LACY", "expires": "end of the marathon campaign (date not published)",
     "content_id_risk": "medium (stream may contain music)", "platforms_allowed": ["TikTok", "Instagram", "YouTube", "X"],
     "destinations_allowed": ["clipcircuit"], "status": "conditional",
     "notes": "Owner (Nov 20): campaign clips post on ClipCircuit, never on Vice Replay. Footage from Nov 18 onward only."},
    {"id": "campaign:kreekcraft-gta6", "asset_class": "streamer footage via campaign",
     "match": ["campaign:kreekcraft-gta6", "output/clips/kreekcraft-gta6/*", "media/campaign/kreekcraft-gta6/*"], "owner": "KreekCraft (streamer)",
     "permission": "Campaign terms: KreekCraft GTA 6 Clipping (ClipLaunch, Content Rewards)",
     "license_url": "https://contentrewards.com/c/campaigns/2eaa14fb-6927-4136-897e-b096e0d907d6",
     "commercial_use": "only as campaign clips", "creator_restrictions": "KreekCraft logo overlay visible the whole clip; official GTA 6 streams only; no near-duplicates",
     "music_rights": "original stream audio only", "campaign": "kreekcraft-gta6",
     "attribution": "\"Watch KreekCraft on YouTube and Twitch\" + #GTA6 #KreekCraft #GrandTheftAutoVI",
     "expires": "when the budget runs out", "content_id_risk": "medium",
     "platforms_allowed": ["TikTok", "Instagram", "YouTube"], "destinations_allowed": ["clipcircuit"],
     "status": "conditional", "notes": "Owner (Nov 20): post on ClipCircuit."},
    {"id": "campaign:tomo-gta6", "asset_class": "streamer footage via campaign", "match": ["campaign:tomo-gta6"],
     "owner": "Tomo", "permission": "campaign paused", "license_url": None, "commercial_use": "no",
     "creator_restrictions": "paused", "music_rights": None, "campaign": "tomo-gta6", "attribution": None,
     "expires": None, "content_id_risk": None, "platforms_allowed": [], "destinations_allowed": [],
     "status": "blocked", "notes": "Paused campaign: no permission while paused."},
    {"id": "official-music", "asset_class": "GTA 6 radio, trailer songs, score", "match": ["music:gta6-official"],
     "owner": "labels / Rockstar", "permission": "none", "license_url": None, "commercial_use": "no",
     "creator_restrictions": "Content ID", "music_rights": "blocked", "campaign": None, "attribution": None,
     "expires": None, "content_id_risk": "high", "platforms_allowed": [], "destinations_allowed": [],
     "status": "blocked", "notes": "Never."},
]


def load():
    if not REGISTRY.exists():
        save(SEED)
    return json.loads(REGISTRY.read_text())


def save(records):
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(json.dumps(records, indent=1, ensure_ascii=False) + "\n")


def sync(con=None):
    con = con or db.connect()
    recs = load()
    con.execute("DELETE FROM rights")
    for r in recs:
        con.execute("INSERT INTO rights VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (r["id"], r["asset_class"], json.dumps(r["match"]), r["owner"], r["permission"], r["license_url"],
                     r["commercial_use"], r["creator_restrictions"], r["music_rights"], r["campaign"], r["attribution"],
                     r["expires"], r["content_id_risk"], json.dumps(r["platforms_allowed"]),
                     json.dumps(r["destinations_allowed"]), r["status"], r["notes"], db.now()))
    con.commit()
    return len(recs)


def _norm(asset):
    s = str(asset)
    p = Path(s)
    if p.is_absolute():
        try:
            s = str(p.resolve().relative_to(ROOT))
        except ValueError:
            pass
    if s.startswith("../"):  # episode JSON paths are relative to episodes/
        s = s[3:]
    return s


def find(asset, records=None):
    s = _norm(asset)
    for r in records or load():
        if any(fnmatch.fnmatch(s, m) for m in r["match"]):
            return r
    return None


def check(asset, destination, ai_voice=False, branding=False, platform="YouTube", today=None, log=True, registered=True):
    """Rights gate for one asset. Returns {"ok", "record", "reasons", "conditions"}; ok=False blocks publishing.
    A file registered with `add-source` is judged by its own record (sources.strict_check); everything else by the
    class registry. Every decision is appended to the rights_audit table."""
    if registered and not str(asset).startswith(("campaign:", "voice:", "music:", "http")):
        from . import sources
        con = sources.connect()
        src = sources.by_path(con, db.ROOT / _norm(asset) if not Path(str(asset)).is_absolute() else asset)
        if src:
            ok, reasons = sources.strict_check(src, destination, ai_voice=ai_voice, branding=branding, con=con if log else None)
            return {"ok": ok, "asset": _norm(asset), "record": f"source:{src['id']} ({src['rights_status']})",
                    "reasons": reasons, "conditions": [src["notes"]] if src["notes"] else []}
    res = _class_check(asset, destination, ai_voice, branding, platform, today)
    if log:
        from . import sources
        sources.audit(sources.connect(), res["asset"], destination, res["ok"], res["reasons"], "rights.check")
    return res


def _class_check(asset, destination, ai_voice=False, branding=False, platform="YouTube", today=None):
    rec = find(asset)
    reasons, conditions = [], []
    if not rec:
        return {"ok": False, "asset": _norm(asset), "record": None,
                "reasons": ["no rights record matches this source: blocked by default (add a record with real permission)"],
                "conditions": []}
    if rec["status"] == "blocked":
        reasons.append(f"rights record '{rec['id']}' is blocked: {rec['notes']}")
    if destination not in rec["destinations_allowed"]:
        reasons.append(f"'{rec['id']}' may not be published on '{destination}' (allowed: {rec['destinations_allowed'] or 'none'})")
    if platform and rec["platforms_allowed"] and platform not in rec["platforms_allowed"]:
        reasons.append(f"platform {platform} not allowed by '{rec['id']}'")
    restr = (rec.get("creator_restrictions") or "").lower()
    if ai_voice and "no ai" in restr:
        reasons.append(f"'{rec['id']}' forbids AI voice/visuals")
    if branding and "no logos" in restr:
        reasons.append(f"'{rec['id']}' forbids logos/branding")
    exp = rec.get("expires")
    if exp and exp[:4].isdigit() and (today or dt.date.today().isoformat()) > exp:
        reasons.append(f"permission expired {exp}")
    if rec["status"] == "conditional":
        conditions.append(rec["creator_restrictions"])
        if rec.get("music_rights", "").startswith("BLOCKED"):
            conditions.append("drop the clip's original audio")
    return {"ok": not reasons, "asset": _norm(asset), "record": rec["id"], "reasons": reasons,
            "conditions": [c for c in conditions if c]}


def check_episode(ep, destination="vice-replay"):
    """Every media file an episode uses, plus the narration voice and music, through the gate."""
    assets = []
    groups = [ep.get(k) or [] for k in ("segments", "short", "news_short", "tips_short")]
    groups += [sh.get("segments") or [] for sh in ep.get("shorts") or []]  # Nov 22: multi-Short episodes and
    for segs in groups:                                                     # pictures inside "shots" were unchecked
        for s in segs:
            if s.get("media"):
                assets.append(s["media"])
            assets += [s[k] for k in ("audio", "audio_es") if s.get(k)]  # ready-made voice files (Everygen)
            assets += [x["media"] for x in s.get("shots") or [] if x.get("media")]
            for ck in ("chart", "chart_es"):  # Dec 7: photo backgrounds on cards go through the gate too
                bg = str((s.get(ck) or {}).get("bg") or "")
                if bg.startswith(("photo:", "still:")):
                    assets.append(bg.split(":", 1)[1])
    thumb = (ep.get("thumbnail") or {}).get("image")
    if thumb:
        assets.append(thumb)
    results = [check(a, destination) for a in dict.fromkeys(assets)]
    if any(not (s.get("audio") or s.get("audio_es")) for segs in groups for s in segs):
        results.append(check("voice:kokoro", destination))
    if ep.get("music", "theme") not in ("none", None):
        results.append(check("assets/music/vice-replay-theme.wav", destination))
    return {"ok": all(r["ok"] for r in results), "checks": results}
