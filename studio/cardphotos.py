"""Real GTA 6 pictures behind our lettering cards (owner, Nov 24, 2026: "if you think what I said doesn't work, change
it and upgrade it"; approved Nov 24: "Approve everything for good of the channel").

Why: since the Nov 23 switch to text-only cards on the synthwave set, Shorts get swiped past (median 431 views at 24 h
for the old screenshot Shorts vs ~20-80 for cards, one tier-list hit aside). The owner wanted lettering and a modern
style, not trailer imaging; this keeps the lettering and puts an official Rockstar screenshot (allowed by CLAUDE.md
and Rockstar's fan policy for commentary) behind it: slow zoom, darkened so the words stay readable. Trailer CLIPS
stay out. The pool below was viewed one by one on Nov 24: places and cars only, nothing with a gun, a revealing pose,
swimwear, drinking or a character close-up (first-7-seconds ad safety + the owner's no-sexualized-images rule).

    from studio import cardphotos
    cardphotos.pick("GTA 6's best rides, ranked", 0)   # -> "media/official/car-grotti-cheetah-01.jpg"

Turn off per episode with "card_photos": false, per card with an explicit "bg"; everywhere with
config/channel.json "card_photos": {"on": false}.
"""
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OFFICIAL = ROOT / "media" / "official"

POOL = {
    "cars": ["car-grotti-cheetah-01", "car-grotti-cheetah-02", "car-grotti-cheetah-03", "car-grotti-cheetah-04",
             "car-canis-one-eyed-willie-01", "car-canis-one-eyed-willie-02", "car-canis-one-eyed-willie-03",
             "car-vapid-buggy-01", "car-vapid-buggy-02", "car-vapid-buggy-03", "car-vapid-buggy-04",
             "car-vapid-ganado-01", "car-vapid-stanier-01", "rideout-customs-01", "rideout-customs-02",
             "rideout-customs-03", "safehouse-vehicles-01", "safehouse-vehicles-02", "wyman-car-collection-02",
             "wyman-car-collection-03", "wyman-car-collection-04", "wyman-car-collection-05", "wyman-car-collection-06",
             "vintage-vice-city-pack-vapid-stanier-01", "vintage-vice-city-pack-vapid-stanier-03",
             "vintage-vice-city-pack-vapid-stanier-04"],
    "water": ["car-squalo-01", "car-squalo-02", "car-squalo-03", "leonida-keys-01", "leonida-keys-04",
              "leonida-keys-06", "leonida-keys-07", "vice-city-15"],
    "world": ["grassrivers-02", "grassrivers-03", "grassrivers-04", "grassrivers-05",
              "mount-kalaga-01", "mount-kalaga-02", "mount-kalaga-04", "mount-kalaga-05", "mount-kalaga-06",
              "ambrosia-01", "ambrosia-02", "ambrosia-04", "port-gellhorn-01", "port-gellhorn-06", "leonida-keys-02"],
    "city": ["vice-city-01", "vice-city-03", "vice-city-08", "vice-city-10", "vice-city-11", "vice-city-17",
             "vice-city-22", "vice-city-26", "vice-city-27", "stock-305-03"],
}
TOPICS = [  # first match wins
    ("cars", r"\b(car|cars|ride|rides|drive|driv\w+|vehicle|garage|impound|key cloner|steal|stolen|race|races|"
             r"supercar|truck|bike|motor\w*|fastest|speed)\b"),
    ("water", r"\b(boat|boats|yacht|ocean|sea|island|keys|beach|dive|diving|fish\w*|water|squalo)\b"),
    ("world", r"\b(map|leonida|world|size|bigger|places?|swamp|nature|animal\w*|gator|alligator|wildlife|"
              r"mount|kalaga|ambrosia|grassrivers|port gellhorn|easter egg\w*|secret\w*|hidden)\b"),
]
HOOK = ["vice-city-27", "car-grotti-cheetah-01", "vice-city-01", "vice-city-10", "vice-city-22",
        "car-vapid-stanier-01", "leonida-keys-01", "vice-city-08"]


# Exact names first (owner, Nov 24: "when using images look for those exact images"): a title or line that names a
# car, place or character gets THAT screenshot. Only Rockstar's official pack is used (rockstargames.com/VI/downloads,
# last updated Nov 4, 2026 and fully in media/official); never other people's images.
EXACT = [
    (r"\bcheetah\b|\bgrotti\b", "car-grotti-cheetah"), (r"\bsqualo\b", "car-squalo"),
    (r"\bstanier\b", "car-vapid-stanier"), (r"\bvapid ganado\b", "car-vapid-ganado"), (r"\bbuggy\b", "car-vapid-buggy"),
    (r"one[- ]eyed willie|\bcanis\b", "car-canis-one-eyed-willie"), (r"electric fang|tattoo", "car-electric-fang"),
    (r"\brideout\b", "rideout-customs"), (r"\bwyman\b", "wyman-car-collection"), (r"sara'?s salon", "saras-salon"),
    (r"stock 305", "stock-305"), (r"port gellhorn", "port-gellhorn"), (r"grassrivers|everglades|swamp", "grassrivers"),
    (r"mount kalaga", "mount-kalaga"), (r"\bambrosia\b", "ambrosia"), (r"leonida keys|\bthe keys\b", "leonida-keys"),
    (r"\bmap\b|\bmapa\b", "leonida-map-poster"), (r"\bjason\b", "jason-duval"), (r"\blucia\b", "lucia-caminos"),
    (r"cal hampton", "cal-hampton"), (r"brian heder", "brian-heder"), (r"\braul\b", "raul-bautista"),
    (r"real dimez", "real-dimez"), (r"\bboobie\b", "boobie-ike"), (r"dre'?quan", "drequan-priest"),
    (r"vice city", "vice-city"),
]
# POOL keeps its Nov 24 order because pick() rotates through it by a hash of the card's text: taking a name out would
# move the picture of every other card in that group, so already-checked reserves would render differently. Excluded
# pictures stay in the rotation list and are skipped; SAFE (the vetted set QA checks, studio/vice/viewcheck.py) never
# contains them.
# Dec 21 re-check of all 57 pool pictures at full size + zoomed crops of every person (independent audit, then viewed
# again in the main chat): grassrivers-03 long gun aimed at an alligator; car-squalo-03 person leaning out of a
# helicopter holding a gun; grassrivers-04 man in a truck bed holding a raised long gun; vice-city-17 police raid,
# officers aiming rifles/pistols; vice-city-03 police standoff, officers in firing stances (bottom-right corner);
# port-gellhorn-01 bare-backed woman in a bikini-style bottom by the motel jeep. Kept after viewing: vice-city-26
# (aerial pool, tiny sunbathers, not sexualized), leonida-keys-02 (street scene, an NPC on a scooter, not a lead
# character close-up), safehouse-vehicles-01 (a ~15 px object in a hand, unidentifiable). Published videos that used
# an excluded picture stay as they are (no-automatic-reupload); unpublished ones get another picture.
NOT_IN_VIDEO = {"grassrivers-03", "car-squalo-03", "grassrivers-04", "vice-city-17", "vice-city-03", "port-gellhorn-01"}
# Dec 21: newer official pictures, each viewed at full size (Rockstar's Nov 18 Artwork & Wallpapers pack: the six place
# postcards cropped to their photo, no border/lettering, Mount Kalaga cropped clear of the kayakers; three GTA VI site
# images). Vetted for EXPLICIT use only ("bg": "photo:media/official/<name>.jpg"): they stay out of the rotation lists
# so no existing card moves, and their names don't start with a place prefix that EXACT globs. Brightness under
# HOOK_MIN (don't open a Short with them): postcard-port-gellhorn-01 38, postcard-grassrivers-01 56,
# postcard-ambrosia-01 65, site-vice-city-port-dusk-01 77. Provenance: rights/provenance.json.
EXPLICIT_ONLY = {"postcard-vice-city-01", "postcard-leonida-keys-01", "postcard-grassrivers-01", "postcard-port-gellhorn-01",
                 "postcard-ambrosia-01", "postcard-mount-kalaga-01", "site-vice-city-port-dusk-01",
                 "site-seaplane-swamp-01", "site-vice-city-highway-01"}
SAFE = ({n for names in POOL.values() for n in names} | EXPLICIT_ONLY) - NOT_IN_VIDEO  # viewed Nov 24 + Dec 21
assert not SAFE & NOT_IN_VIDEO and not set(HOOK) & NOT_IN_VIDEO
assert not EXPLICIT_ONLY & {n for names in POOL.values() for n in names}


def exact(text, video=False, rotation=False):
    """Official screenshots that show exactly what the text names, most specific first. video=True keeps only the
    vetted SAFE set (videos need first-second ad safety; thumbnails, site cards and carousels can use any file in
    media/official, which only holds owner-approved shots)."""
    t = (text or "").lower()
    out = []
    for rx, prefix in EXACT:
        if re.search(rx, t):
            files = sorted(f.stem for f in OFFICIAL.glob(f"{prefix}*.jpg"))
            out += [f for f in files if (f in SAFE or not video or (rotation and f in NOT_IN_VIDEO)) and f not in out]
    return out


def own_art(bg):
    """Dec 24 (decision brand-lanes-dec24): "photo:media/art/<name>.jpg" is a picture we drew ourselves (tools/art/,
    list in tools/art/backgrounds.json, rights entry vice-replay-art). Only a name on that list counts."""
    m = re.fullmatch(r"photo:media/art/([a-z0-9-]+)\.jpg", str(bg or ""))
    if not m:
        return False
    try:
        return m.group(1) in {x["name"] for x in json.loads((ROOT / "tools" / "art" / "backgrounds.json").read_text())}
    except (OSError, ValueError, KeyError, TypeError):
        return False


def enabled(ep=None):
    if ep is not None and ep.get("card_photos") is False:
        return False
    try:
        cfg = json.loads((ROOT / "config" / "channel.json").read_text()).get("card_photos", {"on": True})
    except (OSError, ValueError):
        cfg = {"on": True}
    return bool(cfg.get("on", True)) if isinstance(cfg, dict) else bool(cfg)


def _exists(name):
    return (OFFICIAL / f"{name}.jpg").exists()


_USED = set()
HOOK_MIN = 85  # mean luminance 0-255 of the picture; Grassrivers/Port Gellhorn night shots are 33-41
_LUMA = {}


def brightness(name):
    if name not in _LUMA:
        try:
            from PIL import Image, ImageStat
            im = Image.open(OFFICIAL / f"{name}.jpg").convert("L").resize((160, 90))
            _LUMA[name] = ImageStat.Stat(im).mean[0]
        except OSError:
            _LUMA[name] = 0
    return _LUMA[name]


_SAFE_SCENERY = [False]
_NO_CARS = [False]


def reset(safe_scenery=False, no_cars=False):
    """Start a new video: pictures may repeat across videos, not within one. safe_scenery (episodes written for the
    Dec 23 rules, "recipe_version" 2): the look-2 scenery rotation skips SCENERY_SKIP. no_cars (Dec 25, recipe_version
    2 with a map card = a "where is it" Short): the word "car" there means THE car the video leads to, so a picture of
    another car would be taken for it (DRIVESHAFT GAUNTLET sat on a buggy, a cabin's car on a green truck; lesson
    L-named-vehicle-wrong-photo): only an exact-name match may show a vehicle, everything else gets a neutral place."""
    _USED.clear()
    _SAFE_SCENERY[0] = bool(safe_scenery)
    _NO_CARS[0] = bool(no_cars)


def shows_vehicle(name):
    """True for the official pictures whose subject is a car, bike or boat."""
    return name in POOL["cars"] or name.startswith("car-") or name in VEHICLE_SCENERY


def used():
    """The pictures this video has taken so far (a copy)."""
    return set(_USED)


def mark_used(paths):
    """A resumed card (studio/make_video.py) took these pictures in the earlier run: keep them out of later cards."""
    _USED.update(paths)


# Dec 23 (fun-to-watch P9, episodes with "look": 2 only): back-to-back cards that name nothing and match no topic all
# fell back to the same 10-picture 'city' pool, so a cut between two night skylines barely read. Such a run now takes
# turns through NEUTRAL scenery only: city -> world -> water without any vehicle picture. Never 'cars' (a specific car
# behind a line that didn't name it implies it is that car: lesson L-named-vehicle-wrong-photo), never a person.
# Exact-name and topic matches are untouched; NOT_IN_VIDEO is still skipped and EXPLICIT_ONLY is never in a pool.
SCENERY = {"city": POOL["city"], "world": POOL["world"],
           "water": [n for n in POOL["water"] if not n.startswith("car-")]}
ROTATION = ("city", "world", "water")
# Dec 23 night (upgrade inspectors; lesson L-look2-people-scenery): nine 'world'/'water' shots are really people or
# vehicle pictures (dirt-bike riders, a news helicopter, a kayaker, a biker gang, a seaplane, a woman on a mobility scooter
# with her face centred, divers, yachts in a marina). Behind a line that doesn't name them they read as "this is the thing", or as a close-up of a
# person. Skipped only for episodes written for the Dec 23 rules (reset(safe_scenery=True)), so every render already
# approved stays byte-identical; older episodes upgraded to look 2 were checked frame by frame instead.
SCENERY_SKIP = {"mount-kalaga-01", "mount-kalaga-02", "mount-kalaga-06", "ambrosia-01", "leonida-keys-01",
                "leonida-keys-02", "leonida-keys-04", "leonida-keys-07", "vice-city-15"}   # + divers, a yacht marina


VEHICLE_SCENERY = {"mount-kalaga-01", "mount-kalaga-02", "ambrosia-01", "leonida-keys-01", "leonida-keys-02",
                   "vice-city-15"}   # place shots with a bike, helicopter, seaplane, scooter or yachts up front


def falls_back(text):
    """True when pick() would land in the generic fallback: no exact official picture for a name in the text and no
    topic match (text only, so a render and its resume agree)."""
    t = (text or "").lower()
    return not exact(t, video=True, rotation=True) and not any(re.search(rx, t) for _, rx in TOPICS)


def pick(text, index, used=(), rotate=None):
    """A safe official screenshot for one card: topic-matched (cars / water / world / city), varied by the card's
    text and position, never repeating one already used in the same video when another is free.
    `rotate` (look 2 only): this card's position in a run of back-to-back fallback cards (make_video.photo_runs); a
    fallback card then uses SCENERY[ROTATION[rotate % 3]] instead of 'city'. None = exactly the old choice."""
    t = (text or "").lower()
    used = set(used) | _USED
    hits = [n for n in exact(t, video=True, rotation=True) if f"media/official/{n}.jpg" not in used]
    if hits:  # the exact car / place the line names; an excluded picture passes its turn to the next one
        k = index % len(hits)
        ok = [n for n in hits[k:] + hits[:k] if n not in NOT_IN_VIDEO]
        if ok:
            choice = f"media/official/{ok[0]}.jpg"
            _USED.add(choice)
            return choice
    group = next((g for g, rx in TOPICS if re.search(rx, t)), "city")
    if _NO_CARS[0] and group == "cars":
        group = "city"   # a "where is it" Short: a neutral place, never a car the line didn't name
    turn = ROTATION[int(rotate) % len(ROTATION)] if rotate is not None else "city"
    if turn != "city" and group == "city" and index > 0 and not any(re.search(rx, t) for _, rx in TOPICS):
        scenery = [n for n in SCENERY[turn] if _exists(n) and n not in NOT_IN_VIDEO]
        if _SAFE_SCENERY[0]:   # what's left of 'water' is one picture: lend it the world turn's pictures too
            scenery = [n for n in scenery if n not in SCENERY_SKIP]
            if len(scenery) < 3:
                scenery += [n for n in SCENERY["world"] if _exists(n) and n not in NOT_IN_VIDEO and n not in SCENERY_SKIP
                            and n not in scenery]
        if scenery:  # the run's 'city' turns keep the old choice below, exactly
            return _take(scenery, t, index, used)
    names = [n for n in (HOOK if index == 0 and group == "city" else POOL[group]) if _exists(n)] or \
            [n for g in POOL.values() for n in g if _exists(n)]
    if _NO_CARS[0]:
        names = [n for n in names if not shows_vehicle(n)] or [n for n in POOL["city"] if _exists(n) and not shows_vehicle(n)]
    if index == 0:  # Nov 24 hook v2: the opening frame needs a bright, readable picture (night shots read as black)
        names = ([n for n in names if brightness(n) >= HOOK_MIN] or
                 [n for n in HOOK if _exists(n) and not (_NO_CARS[0] and shows_vehicle(n))] or names)
    if not names:
        return None
    h = int(hashlib.md5(f"{t}|{index}".encode()).hexdigest(), 16)
    order = names[h % len(names):] + names[:h % len(names)]
    order = [n for n in order if n not in NOT_IN_VIDEO] or [n for n in HOOK if _exists(n)]
    choice = next((n for n in order if f"media/official/{n}.jpg" not in used), order[0])
    _USED.add(f"media/official/{choice}.jpg")
    return f"media/official/{choice}.jpg"


def _take(names, t, index, used):
    """The rotated choice (look 2): the same text/position hash as pick(), first picture not used yet in this video."""
    h = int(hashlib.md5(f"{t}|{index}".encode()).hexdigest(), 16)
    order = names[h % len(names):] + names[:h % len(names)]
    choice = next((n for n in order if f"media/official/{n}.jpg" not in used), order[0])
    _USED.add(f"media/official/{choice}.jpg")
    return f"media/official/{choice}.jpg"
