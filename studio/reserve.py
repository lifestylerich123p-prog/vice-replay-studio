"""Durable reserve Shorts: register, verify, restore, place (owner Dec 2: reserves must survive session resets,
container replacement and interrupted replacements; no large video files in GitHub).

A reserve is a produced, gate-qualified Short that is NOT booked. What survives a container reset is a small record in
content/learn/reserves.json (committed): the episode hash, the claims/evidence state (the evidence itself lives in the
episode's claims ledger, quotes machine-checked), the review record, the exact required assets, the render command and
the artifact hash. The artifact is reproduced, not stored: restore() re-renders from the record and compares the hash.
Renders are NOT always byte-identical across environments (Dec 23, upgrade scan RESERVE-1: restored_identical was False
in 8 of 9 recorded restores; Spanish Piper renders differ per machine), so a re-render is never trusted on its hash:
place() evaluates the exact new file at the exact slot before anything is booked. That is why a local render that differs
from a CONSISTENT record (record artifact = the file the gate last evaluated, episode unchanged, no claim or quote
problem) counts as eligible exactly like a missing one; an inconsistent record does not.

    python -m studio.reserve register <slug> [--lang es] [--frames-checked "who/what"]
    python -m studio.reserve list [--check]             # reserves with their health (private/historical uploads never count)
                                                        # + eligible count vs the rolling minimum (config reserve_minimum,
                                                        # 7 per language since owner Dec 8); --check exits 1 below it
                                                        # + How-To reserves vs config howto.reserve_minimum (Dec 23,
                                                        # 7 per language; --check exits 1 below it too)
                                                        # + runway: days of cover and first empty slot per language,
                                                        # over every slot of the day (routine + How-To: 3 a day)
    python -m studio.reserve verify <slug> [--lang es]
    python -m studio.reserve parking <slug> [--lang es] # the evaluate command for an UNBOOKED reserve (far parking slot)
    python -m studio.reserve restore <slug> [--lang es] # re-render from the record, compare the hash
    python -m studio.reserve place <slug> --lang es [--replace <held-slug>] [--slot "YYYY-MM-DD H:MM AM"]
                                                        # Dec 23: a How-To slot (config howto_slots) only for a
                                                        # How-To reserve (episode "category": "how-to")
    python -m studio.reserve backfill-sha [--apply]    # Dec 23: proven gate-file hashes for pre-Dec 22 records (dry run)

Evaluate an unbooked reserve only at its parking slot (a gate slot 45+ days ahead, `parking`), never at a real near
slot: Dec 21, an unbooked reserve evaluated AUTO_APPROVED on a booked day counted toward the 2-a-day cap and held the two
booked Shorts of that day (upgrade scan CAP-1, Dec 23).

place() is the replacement procedure (no owner involvement): verify -> restore the artifact if missing -> re-check the
facts (quotes + source policy) -> take the slot (the held item's, or the given one) -> evaluate that exact artifact at
that exact slot (must be AUTO_APPROVED or only wait for the 2-day fact window) -> one atomic queue write -> read-back.
Nothing in the queue changes until every check passed; a journal (content/learn/reserve-journal.jsonl) records each
phase, and re-running after an interruption is idempotent.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

from . import approvals, sources, sourcecheck

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "content" / "learn" / "reserves.json"
QUEUE = ROOT / "content" / "learn" / "approved_queue.json"
JOURNAL = ROOT / "content" / "learn" / "reserve-journal.jsonl"
CHECK = ROOT / "content" / "learn" / "reserve-check.json"  # last full `list` result, read by the session brief
PLATFORM = {"en": "youtube-en", "es": "youtube-es"}
SUFFIX = {"en": "short", "es": "short-es"}


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _load(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return default


def _atomic_write(path, data):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    os.replace(tmp, path)


def episode_hash(slug):
    ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    return hashlib.sha256(json.dumps(ep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def content_hash(slug):
    """episode_hash without the re-check stamps (Dec 20): a fact re-check for the OTHER language's booking rewrites
    every evidence row's `accessed` date and `quote_verified` {at, sha}, which made this language's reserve look
    "changed" although nothing in it changed (lesson L-reserve-stamp-staleness). Only those stamps are ignored, and only
    while the quote is still verified: a quote that is no longer found (quote_verified False, checked downgraded), a new
    source, or any edit to text, claims or charts still changes this hash. place() re-checks and re-evaluates anyway."""
    ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    for c in ep.get("claims") or []:
        for e in c.get("evidence") or []:
            e.pop("accessed", None)
            if e.get("quote_verified"):
                e["quote_verified"] = True
    return hashlib.sha256(json.dumps(ep, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def artifact_path(slug, lang):
    return ROOT / "output" / slug / f"{slug}-{SUFFIX[lang]}.mp4"


def uploaded(lang):
    """(slug, item) pairs already on YouTube (any privacy): a private historical upload is NOT an available reserve."""
    name = "uploads-es.json" if lang == "es" else "uploads.json"
    reg = _load(ROOT / "content" / "learn" / name, {})
    return {(r.get("slug"), r.get("item", "short")) for r in reg.values()}


def _duration(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 2)
    except ValueError:
        return None


def build_record(slug, lang, frames_checked=""):
    ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    res = sources.evaluate(ep)
    art = artifact_path(slug, lang)
    verified = sorted({(e.get("quote_verified") or {}).get("at") for c in ep.get("claims") or []
                       for e in c.get("evidence") or [] if e.get("quote_verified")} - {None})
    bgs = sorted({(s.get(k) or {}).get("bg", "")[6:] for s in ep.get("short", []) for k in ("chart", "chart_es")
                  if str((s.get(k) or {}).get("bg", "")).startswith("photo:")})
    fc = (_load(ROOT / "content" / "learn" / "factchecks.json", {}).get(slug) or {})
    rec = _load(ROOT / "content" / "learn" / "approvals.json", {}).get(f"{slug}:short:{PLATFORM[lang]}") or {}
    return {
        "slug": slug, "lang": lang, "platform": PLATFORM[lang], "proposal_id": ep.get("proposal_id"),
        "registered": dt.datetime.now(approvals.ET).isoformat(timespec="seconds"),
        "episode_sha256": episode_hash(slug),
        "episode_content_sha256": content_hash(slug),
        "claims": {"n": len(res["claims"]), "blockers": res["blockers"],
                   "source_policy": "content/learn/source-policy.json", "quotes_verified_on": verified,
                   "evidence_urls": sorted({e["url"] for c in ep.get("claims") or [] for e in c.get("evidence") or []
                                            if not sources.is_lead(e["url"])})},
        "review": {"factcheck_date": fc.get("date"), "factcheck_note": fc.get("note"),
                   "last_evaluate": {"state": rec.get("state"), "blockers": rec.get("blockers"), "reviews": rec.get("reviews"),
                                     "video_sha256": rec.get("video_sha256")},
                   "frames_checked": frames_checked or None},
        "assets": {"official_photos_referenced": bgs, "media_official": "git-tracked (media/official)",
                   "voice": (_load(ROOT / "config" / "channel.json", {}).get("voice_es" if lang == "es" else "voice")),
                   "code_hash": approvals.code_hash()},
        "artifact": ({"path": str(art.relative_to(ROOT)), "bytes": art.stat().st_size, "sha256": _sha(art),
                      "duration_s": _duration(art),
                      # Dec 23 (upgrade scan RESERVE-1): renders are not byte-identical across environments
                      "stored": "not stored (re-rendered from the record; place() evaluates the new file at the slot)"}
                     if art.exists() else None),
        "repro": [f"python -m studio.pronounce_check episodes/{slug}.json",
                  f"python -m studio.make_video episodes/{slug}.json --short" + (" --es" if lang == "es" else ""),
                  f"python -m studio.reserve verify {slug} --lang {lang}"],
    }


def register(slug, lang="es", frames_checked=""):
    if in_lane(slug):
        raise SystemExit(f"{slug}: not about GTA 6, never a reserve (decision brand-lanes-dec24): python -m studio.schedule place "
                         f"{slug} --lang {lang} --kind lane")
    rec = build_record(slug, lang, frames_checked)
    if rec["claims"]["blockers"]:
        raise SystemExit(f"{slug}: claims have blockers, not a reserve: {rec['claims']['blockers'][:2]}")
    if (slug, "short") in uploaded(lang):
        raise SystemExit(f"{slug}: already uploaded (private/historical uploads are not reserves)")
    last = rec["review"]["last_evaluate"]
    if last.get("state") in (None, "BLOCKED") or last.get("blockers"):
        raise SystemExit(f"{slug}: gate state {last.get('state')} {last.get('blockers')}: evaluate it (approvals evaluate) and fix blockers first")
    if not rec["artifact"]:
        raise SystemExit(f"{slug}: render it first ({rec['repro'][1]})")
    if last.get("video_sha256") != rec["artifact"]["sha256"]:
        # Dec 22 (audit Q6): a re-render evaluated on an older file is not gate-qualified (QA binds to the exact file)
        raise SystemExit(f"{slug}: {NOT_EVALUATED} (gate video {str(last.get('video_sha256'))[:12]}, render "
                         f"{rec['artifact']['sha256'][:12]}): {_evaluate_cmd(slug, lang)}")
    store = _load(STORE, {"_note": __doc__.split("\n\n")[0], "reserves": {}})
    store["reserves"][f"{slug}:{lang}"] = rec
    _atomic_write(STORE, store)
    return rec


NOT_EVALUATED = "not evaluated by the gate on this exact file"
PARK_DAYS = 45  # Dec 23 (upgrade scan CAP-1): far beyond the booking horizon and the gate's 2-day fact window


def parking_slot(lang, today=None, queue=None):
    """Where to evaluate an UNBOOKED reserve: the first gate slot of the first day PARK_DAYS+ ahead with no `lang`
    booking. Dec 23 (upgrade scan CAP-1): the 2-a-day cap counts every AUTO_APPROVED record of a day, booked or not,
    because the manual and "now" uploaders (studio.youtube_upload / ship --upload / youtube_es --approve) upload any
    AUTO_APPROVED record without reading the queue. So the cap stays strict, and reserves are kept off real days instead
    (Dec 21: usb-make-room:en evaluated at a booked Dec 22 6 PM held save-clip). A slot this far out can only wait for
    the 2-day fact re-check (NEEDS_REVIEW), so it never counts toward any day's cap; place() evaluates at the real slot."""
    from . import quota
    today = today or dt.datetime.now(approvals.ET).date()
    q = queue if queue is not None else _load(QUEUE, {"items": []})
    taken = {str(i[lang][0]) for i in q.get("items", []) if isinstance(i.get(lang), (list, tuple)) and i[lang]}
    day = today + dt.timedelta(days=PARK_DAYS)
    while day.isoformat() in taken:
        day += dt.timedelta(days=1)
    return day.isoformat(), quota.routine_slots(lang)[0]  # Dec 23: always a ROUTINE slot (any reserve, How-To or not)


def _evaluate_cmd(slug, lang):
    d, t = parking_slot(lang)
    return (f"python -m studio.approvals evaluate episodes/{slug}.json --platform {PLATFORM[lang]} "
            f"--at \"{d} {t}\" (parking slot {PARK_DAYS}+ days ahead, never a real near slot), then re-register")


RESTORABLE = "artifact missing: run restore"
RERENDER = ("local render differs from the registered one (another environment's render): place() re-renders and "
            "evaluates it at the slot; don't restore or re-register by hand")
RESTORE_FIXES = (RESTORABLE, RERENDER)


def eligible(probs):
    """An eligible reserve: no problems, or only ones restore() fixes (place() evaluates the restored file at the slot)."""
    return all(p in RESTORE_FIXES for p in probs)


def consistent(rec, appr):
    """Dec 23 (upgrade scan RESERVE-1): the record's artifact is the file the gate last evaluated, both in the record's
    own review and in approvals.json now, with no gate blockers. Only then does a different local file mean "this
    container rendered it again" rather than "nobody evaluated the registered file"."""
    art = (rec.get("artifact") or {}).get("sha256")
    last = ((rec.get("review") or {}).get("last_evaluate") or {}).get("video_sha256")
    return bool(art) and art == last == appr.get("video_sha256") and not appr.get("blockers")


def verify(slug, lang="es", store=None):
    """Problems list (empty = healthy). A missing artifact (RESTORABLE) and a local render that differs from a
    consistent record (RERENDER) are problems restore() fixes; place() then evaluates the new file at the slot."""
    store = store if store is not None else _load(STORE, {"reserves": {}})
    rec = (store.get("reserves") or {}).get(f"{slug}:{lang}")
    if not rec:
        return [f"{slug}:{lang} is not a registered reserve"]
    probs = []
    if (slug, "short") in uploaded(lang):
        probs.append("already uploaded (private/historical uploads never count as reserves)")
    if episode_hash(slug) != rec["episode_sha256"] and content_hash(slug) != rec.get("episode_content_sha256"):
        probs.append("episode changed since registration: re-evaluate, re-render, re-register")
    ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
    probs += [f"claims: {b[:120]}" for b in sources.evaluate(ep)["blockers"]]
    blocked = unreadable_quotes(ep)
    if blocked:
        # Dec 23 (upgrade scan round 2 F1-xbox-dead-source): refused OR gone (404, a redirect, an empty page)
        probs.append(f"{UNREADABLE}: {len(blocked)} quote(s) on a page that refused or is gone (404/redirect/empty) at "
                     f"the last automated read ({blocked[0]}); place() re-finds every quote, so move them to that "
                     "claim's limitations when 2 readable sources remain, or find a readable page that states it")
    art = artifact_path(slug, lang)
    if not art.exists():
        probs.append(RESTORABLE)
    else:
        sha = _sha(art)
        appr = _load(ROOT / "content" / "learn" / "approvals.json", {}).get(f"{slug}:short:{PLATFORM[lang]}") or {}
        if rec.get("artifact") and sha != rec["artifact"]["sha256"] and not probs and consistent(rec, appr):
            # Dec 23 (upgrade scan RESERVE-1): another container's render of a consistent record is restorable like a
            # missing file (it counted as missing elsewhere and as FIX here, so the containers kept re-registering)
            probs.append(RERENDER)
            return probs
        if rec.get("artifact") and sha != rec["artifact"]["sha256"]:
            probs.append("artifact hash differs from the record: re-evaluate (the gate binds approval to the exact file)")
        # Dec 22 (audit Q6): the gate's last evaluation must be of THIS file, or the reserve never passed QA on it
        if appr.get("video_sha256") != sha:
            probs.append(f"{NOT_EVALUATED}: {_evaluate_cmd(slug, lang)}")
    return probs


UNREADABLE = "not placeable as it stands"


def refused_status(st):
    """Dec 23 (upgrade scan round 2 F1-xbox-dead-source): a cached read status (studio.sourcecheck.classify) that no
    machine read will get past: the site's bot check or a login, a page that is gone (404) or redirects (3xx: the
    retired xbox.com Seagate page answered 301 with no Location), a 2xx without a page (202 queued, 200/204 empty) or
    another client error (4xx). Not refused: readable, never fetched (None), proxy-refused (our network) and the
    transient ones (curl errors such as error-28 timeouts, error-0, 5xx), which place()'s live re-read decides."""
    if st in ("bot-protected", "login-required", "not-found", "empty-page"):
        return True
    return bool(re.fullmatch(r"error-[234]\d\d", str(st or "")))


def unreadable_quotes(ep, cache_status=None):
    """Dec 22 (lesson L-reserve-unreadable-quote-dec22): quotes whose page refused the last automated read (the site's own
    bot check, or a login). place() re-finds EVERY quote, so a reserve quoting one counted as eligible and was then
    refused at booking (gta6-scuba-gear-where:es, two VGC quotes). Dec 23 (round 2 F1): a page that is gone counts the
    same (refused_status). Reads only the local copy's status (no network); a page never fetched here is left to
    place()'s live re-read. ["claim N: host (status)", ...]."""
    if cache_status is None:
        def cache_status(url):
            try:
                return json.loads(sourcecheck._cache_path(url).with_suffix(".json").read_text()).get("status")
            except (OSError, ValueError):
                return None
    out = []
    for ci, c in enumerate(ep.get("claims") or []):
        for e in c.get("evidence") or []:
            if e.get("quote") and e.get("url") and refused_status(cache_status(e["url"])):
                out.append(f"claim {ci + 1}: {sourcecheck.host(e['url'])} ({cache_status(e['url'])})")
    return out


def restore(slug, lang="es"):
    """Re-render from the record in a clean environment; True when the hash matches the registered artifact."""
    store = _load(STORE, {"reserves": {}})
    rec = store["reserves"][f"{slug}:{lang}"]
    ep_path = ROOT / "episodes" / f"{slug}.json"
    subprocess.run([sys.executable, "-m", "studio.pronounce_check", str(ep_path)], cwd=ROOT, capture_output=True)
    cmd = [sys.executable, "-m", "studio.make_video", str(ep_path), "--short"] + (["--es"] if lang == "es" else [])
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    art = artifact_path(slug, lang)
    if r.returncode or not art.exists():
        raise SystemExit(f"render failed: {(r.stdout + r.stderr)[-300:]}")
    same = _sha(art) == (rec.get("artifact") or {}).get("sha256")
    rec["artifact"] = dict(rec.get("artifact") or {}, path=str(art.relative_to(ROOT)), bytes=art.stat().st_size,
                           sha256=_sha(art), duration_s=_duration(art),
                           restored=dt.datetime.now(approvals.ET).isoformat(timespec="seconds"), restored_identical=same)
    _atomic_write(STORE, store)
    return same


def _put_back(op, before):
    """Put a reserve record back as it was before this placement (no-op when unchanged or never registered)."""
    if before is None:
        return
    store = _load(STORE, {"reserves": {}})
    if store.setdefault("reserves", {}).get(op) != before:
        store["reserves"][op] = before
        _atomic_write(STORE, store)


def _journal(op, phase, **kw):
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    with open(JOURNAL, "a") as f:
        f.write(json.dumps(dict(at=dt.datetime.now(approvals.ET).isoformat(timespec="seconds"), op=op, phase=phase, **kw),
                           ensure_ascii=False) + "\n")


def norm_slot(slot):
    """('2026-12-24', '8:00 AM') from a (date, time) pair or "YYYY-MM-DD H:MM AM"; ValueError when it doesn't parse.
    Dec 22 (audit Q4): '08:00 AM' / '8:00 am' got past the slot-holder check and double-booked a slot the gate accepts."""
    d, t = slot.split(" ", 1) if isinstance(slot, str) else slot
    when = dt.datetime.strptime(f"{str(d).strip()} {str(t).strip().upper()}", "%Y-%m-%d %I:%M %p")
    return when.strftime("%Y-%m-%d"), when.strftime("%-I:%M %p")


def _key(slot):
    try:
        return norm_slot(slot)
    except (ValueError, TypeError):
        return tuple(slot)


def plan_queue(queue, slug, lang, slot, replace=None):
    """The new queue with `slug` on `slot` (date, time): pure, raises on any unsafe state. `replace` frees its slot."""
    q = json.loads(json.dumps(queue))
    items = q["items"]
    slot = norm_slot(slot)
    holder = next((i for i in items if i.get(lang) and _key(i[lang]) == slot), None)
    if holder is not None and holder["slug"] == slug:
        return q, "already placed"
    mine = next((i for i in items if i["slug"] == slug and i.get("item", "short") == "short"), None)
    if mine is not None and mine.get(lang):
        raise ValueError(f"{slug} already holds {lang} slot {mine[lang]}: not a free reserve")
    if replace:
        old = next((i for i in items if i["slug"] == replace and i.get(lang) and _key(i[lang]) == slot), None)
        if old is None:
            raise ValueError(f"{replace} does not hold the {lang} slot {list(slot)}")
        old_slot = list(old.pop(lang))
        old["replaced_by"] = f"{dt.date.today()}: {slug} (studio.reserve place)"
        # Dec 22 (audit Q2): the replaced Short keeps its place in the map series as a held placeholder (studio.mapseries
        # numbers it only while a later uploaded Short was numbered with it); without it, a series member taken off its
        # slot renumbered Shorts already uploaded early (two on-air "#28" badges). A hold for this same slot keeps its why.
        held = old.get(f"{lang}_held")
        if not (isinstance(held, dict) and _key(held.get("slot") or ()) == _key(old_slot)):
            old[f"{lang}_held"] = {"slot": old_slot, "why": f"replaced by {slug} (studio.reserve place)",
                                   "at": str(dt.date.today())}
    elif holder is not None:
        raise ValueError(f"slot {list(slot)} is held by {holder['slug']}: give --replace {holder['slug']}")
    if mine is None:
        mine = {"slug": slug, "item": "short"}
        items.append(mine)
    mine[lang] = list(slot)
    mine["from_reserve"] = str(dt.date.today())
    return q, "placed"


def _bookings(q):
    """Every item's slots, for the read-back (Dec 22, audit Q7)."""
    return sorted(json.dumps([i.get("slug"), i.get("item", "short"), i.get("en"), i.get("es")]) for i in q.get("items", []))


def place(slug, lang="es", replace=None, slot=None):
    op = f"{slug}:{lang}"
    store = _load(STORE, {"reserves": {}})
    queue = json.loads(QUEUE.read_text())
    if slot is None:
        old = next((i for i in queue["items"] if i["slug"] == replace and i.get(lang)), None) if replace else None
        if old is None:
            raise SystemExit("give --replace <held-slug> (its slot is taken) or --slot 'YYYY-MM-DD H:MM AM'")
        slot = tuple(old[lang])
    try:
        slot = norm_slot(slot)
    except ValueError:
        raise SystemExit(f"{op}: slot {slot!r} is not 'YYYY-MM-DD H:MM AM'")
    from . import quota
    if slot[1] not in quota.gate_slots(lang):  # Dec 22 (audit Q4): only the gate's own slots, refused before any work
        raise SystemExit(f"{op}: {slot[1]} is not a {lang.upper()} publishing slot ({' / '.join(quota.gate_slots(lang))})")
    if slot[1] in quota.howto_slots(lang) and not is_howto_reserve(slug):
        # owner Dec 23 (decision howto-daily-dec23): the How-To slot takes How-To Shorts only (the gate holds anything
        # else there); refused before any work, like a wrong slot
        raise SystemExit(f"{op}: {slot[1]} {approvals.HOWTO_ONLY} ({lang.upper()}): only a How-To reserve (episode "
                         f"\"category\": \"how-to\") may take it; {slug} is not one. Book a routine slot "
                         f"({' / '.join(quota.routine_slots(lang))})")
    from . import lanes
    own = slot[1] in quota.lane_slots(lang)
    if own != lanes.is_lane_slug(slug, ROOT / "episodes"):  # Dec 24 (decision brand-lanes-dec24), refused before any work
        raise SystemExit(f"{op}: {slot[1]} {lanes.LANE_ONLY} and {slug} is about GTA 6" if own else
                         f"{op}: {slug} is a video without GTA 6: only its own slot ({' / '.join(quota.lane_slots(lang))}), "
                         f"not {slot[1]}")
    new_q, state = plan_queue(queue, slug, lang, slot, replace)  # validates before anything else happens
    if state == "already placed":
        print(f"{op}: already on {list(slot)}; verifying read-back only")
    _journal(op, "start", slot=list(slot), replace=replace)
    probs = verify(slug, lang, store)
    # Dec 23 (upgrade review): restore() writes the new local hash into the record; if placement stops before the gate
    # evaluates that file, the record must go back to the registered, gate-evaluated one, or an eligible reserve turns
    # into FIX (the same guard as fallback._keep_reserve_record for the backup's runs)
    before = json.loads(json.dumps((store.get("reserves") or {}).get(op)))
    if any("artifact" in p or p in RESTORE_FIXES for p in probs):
        same = restore(slug, lang)
        _journal(op, "restored", identical=same)
        probs = verify(slug, lang)  # Dec 23 (upgrade scan RESERVE-1): the record restore() just wrote, not the old copy
    probs = [p for p in probs if "artifact hash differs" not in p  # a re-render is re-evaluated below, not blocked
             and p != RERENDER and not p.startswith(NOT_EVALUATED)
             and not p.startswith(UNREADABLE)]  # the live quote re-read below decides (the page may read again now)
    if probs:
        _journal(op, "abort", why=probs)
        _put_back(op, before)
        raise SystemExit(f"{op}: not placeable: {probs}")
    ep_path = ROOT / "episodes" / f"{slug}.json"
    def requote(apply):
        r = subprocess.run([sys.executable, "-m", "studio.sourcecheck", "episode", slug] + (["--apply"] if apply else []),
                           cwd=ROOT, capture_output=True, text=True)
        m = re.search(r"(\d+)/(\d+) quotes found", r.stdout)
        return (not r.returncode and bool(m) and m.group(1) == m.group(2)), r.stdout
    ok, out = requote(False)  # read-only first: a flaky fetch must not rewrite the ledger
    if not ok:
        time.sleep(30)  # recover once, then stop (a second failure is a real change on the page)
        ok, out = requote(False)
    if not ok:
        _journal(op, "abort", why="quote re-check failed twice")
        _put_back(op, before)
        raise SystemExit(f"{op}: a source quote could not be re-found twice; fix or replace this reserve\n{out[-400:]}")
    requote(True)
    approvals.stamp_factcheck(str(ep_path), f"reserve placement {dt.date.today()}: source quotes re-found, source policy passes")
    res = approvals.evaluate(str(ep_path), "short", PLATFORM[lang], slot)
    _journal(op, "evaluated", state=res["state"], blockers=res.get("blockers"), reviews=res.get("reviews"))
    # a slot more than 2 days away can only wait for the 2:04 AM recheck (nightly prep stamps facts within 2 days of the
    # slot, the 3:45 AM run evaluates again): that single review reason is allowed, anything else is not
    waiting = (res["state"] == "NEEDS_REVIEW" and not res.get("blockers") and res.get("reviews")
               and all("within 2 days of the slot" in r for r in res["reviews"]))
    if res["state"] != "AUTO_APPROVED" and not waiting:
        # Dec 23 (upgrade scan round 2 GH-2): the gate record now sits on that real slot (never AUTO_APPROVED here, so
        # it can't count toward the day's cap); say so and journal the abort (it said "nothing changed" with no line)
        why = res.get("blockers") or res.get("reviews")
        _journal(op, "abort", state=res["state"], why=why)
        raise SystemExit(f"{op}: gate says {res['state']} for {list(slot)} (queue unchanged; gate record left "
                         f"{res['state']} at that slot, park it: python -m studio.reserve parking {slug} --lang {lang}): "
                         f"{why}")
    # Dec 22 (audit Q7): restore/requote/evaluate take minutes; plan again on the queue as it is NOW (pure, raises if
    # the slot was taken meanwhile), so a booking another tool wrote in between is never overwritten by the old copy
    fresh = json.loads(QUEUE.read_text())
    try:
        new_q, _ = plan_queue(fresh, slug, lang, slot, replace)
    except ValueError as e:
        # Dec 23 (upgrade scan round 2 GH-2): the evaluation above may have left an AUTO_APPROVED record on a slot this
        # Short doesn't hold: it would count toward that day's 2-a-day cap and the manual uploaders could send it.
        # AUTO_APPROVED -> NEEDS_REVIEW (allowed, stricter); any other state stays as the gate wrote it
        key = approvals.key_of(slug, "short", PLATFORM[lang])
        state = (approvals._load().get(key) or {}).get("state")
        if state == "AUTO_APPROVED":
            try:
                approvals.set_state(slug, "short", PLATFORM[lang], "NEEDS_REVIEW",
                                    f"reserve place aborted: slot {' '.join(slot)} not booked (queue changed)")
                state = "NEEDS_REVIEW"
            except approvals.Blocked:
                # Dec 23 (round 2 review): another run moved the record in between (e.g. -> UPLOADING); journal and
                # word the abort with the state as it is now instead of dying with a traceback
                state = (approvals._load().get(key) or {}).get("state")
        _journal(op, "abort", state=state, why=f"queue changed during placement: {e}")
        if state in approvals.DONE:  # Dec 23 (round 2 review): an upload took the record; parking can't apply
            raise SystemExit(f"{op}: the queue changed during placement (queue unchanged; gate record is {state}: an "
                             "upload took it: check python -m studio.approvals status / verify): " + str(e))
        raise SystemExit(f"{op}: the queue changed during placement (queue unchanged; gate record left {state} at that "
                         f"slot, park it: python -m studio.reserve parking {slug} --lang {lang}): {e}")
    if fresh != queue:
        _journal(op, "re-planned", why="queue changed during placement")
    _atomic_write(QUEUE, new_q)
    _journal(op, "queued")
    back = json.loads(QUEUE.read_text())
    holders = [i["slug"] for i in back["items"] if i.get(lang) and _key(i[lang]) == slot]
    if holders != [slug] or _bookings(back) != _bookings(new_q) or (slug, "short") in uploaded(lang):
        _journal(op, "read-back-FAILED", holders=holders)
        raise SystemExit(f"{op}: read-back failed: slot holders {holders} (or another booking differs from the plan)")
    _journal(op, "done")
    store = _load(STORE, {"reserves": {}})  # Dec 22 (audit Q7): restore() rewrote it above; never write back the old copy
    reg = store["reserves"].get(op)
    if reg:
        reg["placed"] = {"slot": list(slot), "replaced": replace, "at": dt.datetime.now(approvals.ET).isoformat(timespec="seconds")}
        _atomic_write(STORE, store)
    return {"slot": list(slot), "state": res["state"], "replaced": replace,
            "note": "waits for the 2:04 AM fact recheck within 2 days of the slot" if waiting else ""}


def booked(lang, queue=None):
    """Slugs holding a `lang` slot in the queue: booked, so not a free reserve (plan_queue's own rule). Dec 22: three
    Shorts booked without `reserve place` were counted as reserves once their records were re-registered."""
    q = queue if queue is not None else _load(QUEUE, {"items": []})
    return {i.get("slug") for i in q.get("items", []) if i.get("item", "short") == "short" and i.get(lang)}


def listing(queue=None):
    store = _load(STORE, {"reserves": {}})
    taken = {lang: booked(lang, queue) for lang in ("en", "es")}
    out = []
    for k, rec in store["reserves"].items():
        slug, lang = k.rsplit(":", 1)
        if rec.get("placed") or slug in taken.get(lang, ()):
            continue
        out.append((k, verify(slug, lang, store)))
    return out


STRAY_DAYS = 14  # Dec 23 (upgrade scan round 2 GH-1): how far ahead strays() looks


def strays(appr, queue, today, days=STRAY_DAYS):
    """Dec 23 (upgrade scan round 2 GH-1), report only: gate records (approvals.json) of a YouTube Short on a slot
    within `days` days that their item does not hold in the queue (16 unbooked reserve evaluations sat on Dec 28-Jan 1
    slots). Approved, one counts toward that day's 2-a-day cap and the manual uploaders can send it. Uploaded records
    (UPLOADING/SCHEDULED/PUBLISHED), long videos and "now" approvals are left out. [{key, slug, lang, state, slot}]."""
    holds = {}
    for i in queue.get("items") or []:
        for lang, plat in PLATFORM.items():
            if isinstance(i.get(lang), (list, tuple)) and i[lang]:
                try:
                    holds[(i.get("slug"), i.get("item", "short"), plat)] = norm_slot(i[lang])
                except (TypeError, ValueError):
                    pass
    langs = {v: k for k, v in PLATFORM.items()}
    out = []
    for k, r in appr.items():
        p = r.get("publish") if isinstance(r, dict) else None
        if p is None or r.get("platform") not in langs or r.get("item") == "main" or r.get("state") in approvals.DONE \
                or not isinstance(p, (list, tuple)) or len(p) != 2:
            continue
        try:
            slot = norm_slot(p)
        except (TypeError, ValueError):
            continue
        if not 0 <= (dt.date.fromisoformat(slot[0]) - today).days <= days:
            continue
        if holds.get((r.get("slug"), r.get("item", "short"), r.get("platform"))) == slot:
            continue
        out.append({"key": k, "slug": r.get("slug"), "lang": langs[r["platform"]], "state": r.get("state"),
                    "slot": list(slot)})
    return sorted(out, key=lambda s: (s["slot"][0], dt.datetime.strptime(s["slot"][1], "%I:%M %p"), s["key"]))


def strays_line(rows, days=STRAY_DAYS):
    """(level, one line) for `reserve list` and studio.doctor: ok, warn (held records only: inert, but park them) or
    bad (an AUTO_APPROVED stray: it holds booked Shorts through the cap and can be uploaded)."""
    if not rows:
        return "ok", f"No gate record sits on a slot within {days} days that its Short doesn't hold"
    approved = [s for s in rows if s["state"] == "AUTO_APPROVED"]
    shown = ", ".join(f"{s['slug']}:{s['lang']} {s['state']} {s['slot'][0][5:]} {s['slot'][1]}"
                      for s in (approved or rows)[:4])
    more = f" (+{len(rows) - 4} more: python -m studio.approvals status)" if len(rows) > 4 and not approved else ""
    line = (f"{len(rows)} gate record(s) on a slot within {days} days that the Short doesn't hold in approved_queue.json "
            f"({len(approved)} AUTO_APPROVED): {shown}{more}; park each: python -m studio.reserve parking <slug> "
            f"--lang en|es (prints the evaluate command), or book it")
    return ("bad" if approved else "warn"), line


def strays_now(today=None):
    """strays_line() from the files on disk (never raises: the reserve check and the health check go on)."""
    # Dec 23 (round 2 review): approvals._load() turns an unreadable approvals.json into {}, which printed the green
    # "No gate record sits on a slot..." line; read it here so unreadable says unavailable (missing = no records)
    try:
        appr = json.loads(approvals.STORE.read_text())
    except FileNotFoundError:
        appr = {}
    except (OSError, ValueError):
        return "warn", "Unbooked gate-record check: unavailable (approvals.json unreadable)"
    if not isinstance(appr, dict):
        return "warn", "Unbooked gate-record check: unavailable (approvals.json is not a record map)"
    try:
        rows = strays(appr, _load(QUEUE, {"items": []}), today or dt.datetime.now(approvals.ET).date())
        return strays_line(rows)
    except Exception as e:  # noqa: BLE001
        return "warn", f"Unbooked gate-record check: unavailable ({type(e).__name__})"


BACKFILL_BEFORE, BACKFILL_AFTER = dt.timedelta(minutes=2), dt.timedelta(minutes=1)


def backfill_candidates(store, appr, queue=None):
    """Dec 23 (upgrade scan round 2 GH-3), pure: free reserve records without review.last_evaluate.video_sha256
    (register() records it only since Dec 22) whose registration provably saw the gate's evaluation of that file.
    Every condition must hold (consistent() itself is NOT relaxed): not placed and not booked; the record has an
    artifact hash; approvals.json's video_sha256 equals it; approvals has no blockers; the record's state, blockers and
    reviews equal approvals.json's; and approvals evaluated_at (minute precision) lies within 2 minutes before to
    1 minute after registration, i.e. no evaluation since. [(key, sha256, proof)]."""
    taken = {lang: booked(lang, queue) for lang in PLATFORM}
    out = []
    for k, rec in (store.get("reserves") or {}).items():
        slug, lang = k.rsplit(":", 1)
        last = (rec.get("review") or {}).get("last_evaluate") or {}
        art = (rec.get("artifact") or {}).get("sha256")
        if lang not in PLATFORM or rec.get("placed") or slug in taken[lang] or last.get("video_sha256") or not art:
            continue
        a = appr.get(f"{slug}:short:{PLATFORM[lang]}") or {}
        if a.get("video_sha256") != art or a.get("blockers"):
            continue
        if (last.get("state"), last.get("blockers") or [], last.get("reviews") or []) != \
                (a.get("state"), a.get("blockers") or [], a.get("reviews") or []):
            continue
        try:
            reg = dt.datetime.fromisoformat(rec["registered"])
            ev = dt.datetime.strptime(str(a.get("evaluated_at")), "%Y-%m-%d %H:%M ET").replace(tzinfo=approvals.ET)
        except (KeyError, TypeError, ValueError):
            continue
        if not reg - BACKFILL_BEFORE <= ev <= reg + BACKFILL_AFTER:
            continue
        out.append((k, art, f"approvals.json evaluated_at {a['evaluated_at']}, registered {rec['registered']}"))
    return out


def backfill_sha(apply=False, today=None):
    """`backfill-sha`: lists the candidates; with apply=True writes each sha with its provenance
    (review.last_evaluate.video_sha256_backfilled = {at, from}). Returns the candidates."""
    # Dec 23 (round 2 review): an unreadable file printed "0 record(s)", a 0 for unavailable data; now it stops. The
    # gate store is read through approvals.STORE (it read ROOT/content/learn/approvals.json, which can differ)
    def strict(path):
        try:
            return json.loads(Path(path).read_text())
        except (OSError, ValueError):
            raise SystemExit(f"backfill-sha: {Path(path).name} unreadable: nothing listed or written") from None
    store, appr, queue = strict(STORE), strict(approvals.STORE), strict(QUEUE)
    rows = backfill_candidates(store, appr, queue)
    if apply and rows:
        at = str(today or dt.datetime.now(approvals.ET).date())
        for k, sha, proof in rows:
            last = store["reserves"][k].setdefault("review", {}).setdefault("last_evaluate", {})
            last["video_sha256"] = sha
            last["video_sha256_backfilled"] = {"at": at, "from": proof}
        _atomic_write(STORE, store)
    return rows


def minimum(root=ROOT):
    """Rolling minimum of eligible unbooked reserves per language (owner Dec 8 'Growth phase': 7 each),
    from config/channel.json reserve_minimum; 7 when the key is absent."""
    cfg = _load(root / "config" / "channel.json", {}).get("reserve_minimum") or {}
    return {lang: int(cfg.get(lang, 7)) for lang in ("en", "es")}


def eligible_slugs(rows=None, store=None, fast=False, queue=None):
    """{lang: {slug}} of eligible reserves. Eligible = no problems, or only ones restore() fixes: a missing artifact or
    another container's render of a consistent record (Dec 23, upgrade scan RESERVE-1); renders are not byte-identical
    across environments, so place() evaluates the restored file at the exact slot before booking. fast=True (session
    brief) skips the claims/artifact checks: registered, unplaced, not-uploaded records whose episode is unchanged."""
    out = {"en": set(), "es": set()}
    if fast:
        store = store if store is not None else _load(STORE, {"reserves": {}})
        taken = {lang: booked(lang, queue) for lang in out}
        for k, rec in store["reserves"].items():
            slug, lang = k.rsplit(":", 1)
            if rec.get("placed") or lang not in out or slug in taken[lang] or (slug, "short") in uploaded(lang):
                continue
            try:
                if episode_hash(slug) == rec.get("episode_sha256") or content_hash(slug) == rec.get("episode_content_sha256"):
                    out[lang].add(slug)
            except FileNotFoundError:
                pass
        return {lang: {s for s in v if not in_lane(s)} for lang, v in out.items()}
    for k, probs in (rows if rows is not None else listing(queue)):
        slug, lang = k.rsplit(":", 1)
        if lang in out and eligible(probs):
            out[lang].add(slug)
    return {lang: {s for s in v if not in_lane(s)} for lang, v in out.items()}


def in_lane(slug):
    """A video that isn't about GTA 6 (studio/lanes.py). Never counted as a reserve and never picked by studio.howto
    fill (Dec 24, decision brand-lanes-dec24): it has its own weekly limit and is booked by hand on a fixed date."""
    from . import lanes, trial
    try:
        ep = json.loads((ROOT / "episodes" / f"{slug}.json").read_text())
        return bool(lanes.lane(ep) or trial.kind_of(ep))  # Dec 29: a test Short is booked by hand for its week, too
    except (OSError, ValueError):
        return False


def counts(rows=None, store=None, fast=False, queue=None):
    """Eligible reserves per language (eligible_slugs, counted)."""
    return {lang: len(s) for lang, s in eligible_slugs(rows, store, fast, queue).items()}


# ---- Owner Dec 23 (decision howto-daily-dec23): How-To reserves for the daily How-To slot ---------------------------

def is_howto_reserve(slug, root=None):
    """The reserve's episode is a How-To (its "category" is the configured How-To category, studio/howto.py)."""
    from . import howto
    root = Path(root or ROOT)
    return howto.is_howto_slug(slug, _load(root / "config" / "channel.json", {}), root / "episodes")


def howto_eligible_slugs(lang, rows=None, store=None, fast=False, queue=None, eligible=None, root=None):
    """{slug} of eligible, unbooked How-To reserves for `lang`: eligible_slugs() (or the `eligible` map already
    computed by the caller, e.g. a fresh reserve-check.json) narrowed to How-To episodes. Cheap: no extra checks."""
    elig = eligible if eligible is not None else eligible_slugs(rows, store, fast, queue)
    return {s for s in (elig.get(lang) or ()) if is_howto_reserve(s, root)}


def howto_counts(rows=None, store=None, fast=False, queue=None, eligible=None, root=None):
    """{lang: n} eligible unbooked How-To reserves (the gate-eligible ones `reserve list` counts)."""
    elig = eligible if eligible is not None else eligible_slugs(rows, store, fast, queue)
    return {lang: len(howto_eligible_slugs(lang, eligible=elig, root=root)) for lang in ("en", "es")}


def howto_minimum(root=None):
    """{lang: n} How-To reserve minimum (config `howto.reserve_minimum`, 7 per language); 0 for a language without a
    How-To slot (no How-To block, `howto.on` false or no `howto_slots`): then nothing changes from before (review Dec 23)."""
    from . import howto
    cfg = _load(Path(root or ROOT) / "config" / "channel.json", {})
    return {lang: howto.reserve_minimum(lang, cfg) if howto.howto_slots(lang, cfg) else 0 for lang in ("en", "es")}


def howto_summary_line(have, need):
    """'how-to reserves: EN x / ES y (minimum 7)' (+ BELOW MINIMUM: ... when a language is short)."""
    mins = f"minimum {need['en']}" if need["en"] == need["es"] else f"minimum EN {need['en']} / ES {need['es']}"
    short = shortfall(have, need)
    return (f"how-to reserves: EN {have.get('en', 0)} / ES {have.get('es', 0)} ({mins})"
            + ("  BELOW MINIMUM: " + ", ".join(f"{l.upper()} needs {n}" for l, n in short.items()) if short else ""))


def howto_brief_line(root=ROOT, now=None, check=None, max_age_h=12):
    """Session-brief line for the How-To reserves: the last full `list` when fresh, else the quick count (labelled).
    Never raises (the brief and the doctor go on)."""
    try:
        need = howto_minimum(root)
        now = now or dt.datetime.now(dt.timezone.utc)
        rec = _load(check or CHECK, {})
        try:
            at = dt.datetime.fromisoformat(rec["at"])
            if (now - at).total_seconds() <= max_age_h * 3600 and isinstance(rec.get("eligible"), dict):
                return howto_summary_line(howto_counts(eligible=rec["eligible"], root=root), need) + \
                    f" [full check {at.astimezone(ZoneInfo('America/New_York')).strftime('%b %d %H:%M')} ET]"
        except (KeyError, ValueError, TypeError):
            pass
        return howto_summary_line(howto_counts(fast=True, root=root), need) + " [quick count, not fully checked]"
    except Exception as e:  # noqa: BLE001
        return f"how-to reserves: unavailable ({type(e).__name__})"


def shortfall(have, need):
    """Per-language deficit against the rolling minimum (only languages below it)."""
    return {lang: need[lang] - have.get(lang, 0) for lang in need if have.get(lang, 0) < need[lang]}


def summary_line(have, need):
    short = shortfall(have, need)
    line = f"reserves: EN {have['en']} / ES {have['es']} eligible (rolling minimum EN {need['en']} / ES {need['es']})"
    return line + ("  BELOW MINIMUM: " + ", ".join(f"{l.upper()} needs {n}" for l, n in short.items()) if short else "")


def brief_line(root=ROOT, now=None, check=None, max_age_h=12):
    """Session-brief line. Dec 8: the brief printed the fast count as 'eligible' (ES 8) while the full check said ES 7
    (a render whose file no longer matched its approval). A full check from the last `max_age_h` hours wins; otherwise
    the fast count is labelled as unchecked."""
    need = minimum(root)
    now = now or dt.datetime.now(dt.timezone.utc)
    rec = _load(check or CHECK, {})
    try:
        at = dt.datetime.fromisoformat(rec["at"])
        if (now - at).total_seconds() <= max_age_h * 3600:
            return summary_line(rec["have"], need) + f" [full check {at.astimezone(ZoneInfo('America/New_York')).strftime('%b %d %H:%M')} ET]"
    except (KeyError, ValueError, TypeError):
        pass
    return summary_line(counts(fast=True), need) + " [quick count, not fully checked: python -m studio.reserve list]"


RUNWAY_DAYS = 60       # how far ahead the runway looks for the first empty slot
RUNWAY_LOW_DAYS = 5    # below this many days of cover the line says LOW


def runway(queue, registries, reserves, elig, now, times, days=RUNWAY_DAYS, howto_times=None, is_howto=None,
           slot_tests=None):
    """Dec 23 (upgrade scan RUNWAY-1): per language {covered_slots, days_of_cover, first_gap, reserves_used}: booked
    slots ahead plus eligible reserves filling the free slots in order, over EVERY slot of the day (`times`: since the
    Dec 23 How-To slot 3 a day; days of cover = covered slots / slots a day). Offline and pure: the same timeline as `studio.fallback dryrun` (counting only, no
    gate checks), so the two never disagree on what is covered. `howto_times` {lang: [time]} marks the How-To slots:
    only reserves `is_howto(slug)` fills there (studio.fallback.timeline)."""
    from . import fallback
    tl = fallback.timeline(queue, registries, reserves, now.astimezone(approvals.ET).date(), days, now, times,
                           {lang: set(elig.get(lang) or ()) for lang in ("en", "es")}, howto_times, is_howto,
                           slot_tests=slot_tests)
    out = {}
    for lang, rows in tl.items():
        n, cover_days = fallback.cover(rows, len(set(times.get(lang) or ())) or 2)
        gap = next((r["slot"] for r in rows if r["kind"] == "gap"), None)
        out[lang] = {"covered_slots": n, "days_of_cover": cover_days, "first_gap": gap,
                     "reserves_used": sum(r["kind"] == "reserve" for r in rows)}
    return out


def slots_a_day(root=ROOT):
    """{lang: gate slots a day} (routine + How-To; 3 since Dec 23) from config/channel.json."""
    from . import fallback
    return {lang: len(t) or 2 for lang, t in fallback.slot_times(_load(Path(root) / "config" / "channel.json", {})).items()}


def runway_now(elig, now=None, root=ROOT):
    """runway() from the files on disk (queue, upload registries, reserve records, gate slots incl. How-To)."""
    from . import fallback
    learn = root / "content" / "learn"
    channel = _load(root / "config" / "channel.json", {})
    return runway(_load(learn / "approved_queue.json", {"items": []}),
                  {"en": _load(learn / "uploads.json", {}), "es": _load(learn / "uploads-es.json", {})},
                  _load(learn / "reserves.json", {"reserves": {}}), elig, now or dt.datetime.now(approvals.ET),
                  fallback.slot_times(channel), howto_times=fallback.howto_times(channel),
                  is_howto=lambda s: is_howto_reserve(s, root),
                  slot_tests={lang: (channel.get(key) or {}).get("slot_test")
                              for lang, key in (("en", "auto_publish"), ("es", "auto_publish_es"))})


def runway_text(rw, days=RUNWAY_DAYS, per_day=None):
    """`per_day` {lang: slots a day} (slots_a_day(); the gate's routine + How-To slots, 3 a day since Dec 23)."""
    def one(lang):
        r = rw[lang]
        gap = r["first_gap"]
        when = (dt.date.fromisoformat(gap[0]).strftime("%b %d") + f" {gap[1]}") if gap else f"none in {days} days"
        return f"{lang.upper()} {round(r['days_of_cover'], 1):g} days of cover (first gap {when})"
    low = [lang.upper() for lang in ("en", "es") if rw[lang]["days_of_cover"] < RUNWAY_LOW_DAYS]
    per = per_day if per_day is not None else slots_a_day()
    rate = f"{per['en']} a day" if per["en"] == per["es"] else f"EN {per['en']} / ES {per['es']} a day"
    return (f"reserve runway (booked + eligible reserves, {rate}): " + " / ".join(one(lang) for lang in ("en", "es"))
            + (f"  LOW: {', '.join(low)} under {RUNWAY_LOW_DAYS} days" if low else ""))


def runway_line(root=ROOT, now=None, check=None, max_age_h=12):
    """Session-brief line (never raises). The last full `list`'s eligible reserves when fresh, else the quick count's,
    labelled like brief_line."""
    try:
        now = now or dt.datetime.now(approvals.ET)
        rec = _load(check or CHECK, {})
        tag = ""
        try:
            fresh = (now - dt.datetime.fromisoformat(rec["at"])).total_seconds() <= max_age_h * 3600
            elig = rec["eligible"] if fresh else None
        except (KeyError, ValueError, TypeError):
            elig = None
        if not isinstance(elig, dict):
            elig, tag = eligible_slugs(fast=True), " [quick count]"
        return runway_text(runway_now(elig, now, root), per_day=slots_a_day(root)) + tag
    except Exception as e:  # the brief never fails
        return f"reserve runway: unavailable ({type(e).__name__})"


def backup_tag(ep, acc):
    """Dec 23 (round 2 review, F5-production-backup-signal), INFORMATIONAL only (never a problem, never changes
    eligibility, no instruction to change a source): could the GitHub backup re-check this Short's facts itself on an
    outage day? Its rule (fallback.machine_recheck): every claim quoted, every quote found on the live page, else HELD.
    acc = sourcecheck.backup_access() (read-only; None = no rehearsal data). Host classes as sourcecheck.backup_line:
    only a host the rehearsals recorded "readable" counts; "blocked" = HOLD; "unreadable" (an older failures-only line:
    other pages unknown), partial, dead pages only (not-found/3xx: a page fact, not host access) or never tested =
    unknown, never OK. (kind, text), kind "ok" | "hold" | "unknown"."""
    if acc is None:
        return "unknown", "backup: unknown (no rehearsal readability data)"
    claims = ep.get("claims") or []
    if not claims:
        return "hold", "backup: HOLD (no claims ledger)"
    bare = [i for i, c in enumerate(claims) if not any(e.get("quote") for e in c.get("evidence") or [])]
    if bare:
        return "hold", f"backup: HOLD ({len(bare)} claim(s) without a quoted source)"
    hosts, bad, other = acc.get("hosts") or {}, {}, {}
    quoted = [sourcecheck.host(e["url"]) for c in claims for e in c.get("evidence") or []
              if e.get("quote") and e.get("url")]
    if not quoted:
        return "hold", "backup: HOLD (no quoted page to re-read)"
    for h in quoted:
        x = hosts.get(h) or {}
        st = x.get("status")
        if st == "readable":
            continue
        # Dec 23 (round 2 review): same classes as sourcecheck.backup_line: only "blocked" is a certain HOLD; an
        # older failures-only "unreadable" line may HOLD; a host with dead pages only is untested, not a block
        if sourcecheck.dead_page(x.get("statuses")):
            st = None
        box = bad if st == "blocked" else other
        box[h] = box.get(h, 0) + 1

    def few(box, why):
        top = sorted(box.items(), key=lambda kv: (-kv[1], kv[0]))
        return ", ".join(f"{h} x{n}{why(hosts.get(h) or {})}" for h, n in top[:3]) + (" ..." if len(top) > 3 else "")
    if bad:
        why = few(bad, lambda x: " " + ("/".join(sorted(x.get("statuses") or {})) or str(x.get("status"))))
        return "hold", (f"backup: HOLD ({why}; {sum(bad.values())} of {len(quoted)} quotes unreadable from its runner "
                        "in the rehearsals)")
    if other:
        why = few(other, lambda x: (" partly read" if x.get("status") == "partial" else
                                    " older failures-only line: may HOLD" if x.get("status") == "unreadable"
                                    and not sourcecheck.dead_page(x.get("statuses")) else " untested"))
        return "unknown", f"backup: unknown ({why})"
    return "ok", f"backup: OK (all {len(quoted)} quotes on hosts its runner read in the rehearsals)"


def backup_tags(keys, acc, root=ROOT):
    """{key: (kind, text)} for "<slug>:<lang>" keys (an unreadable episode file reads unknown, never OK)."""
    out = {}
    for k in keys:
        try:
            ep = json.loads((Path(root) / "episodes" / f"{k.rsplit(':', 1)[0]}.json").read_text())
            out[k] = backup_tag(ep, acc)
        except (OSError, ValueError) as e:
            out[k] = ("unknown", f"backup: unknown (episode unreadable: {type(e).__name__})")
    return out


def backup_listing(rows, access=None, root=ROOT):
    """`reserve list`'s backup column (F5, informational): ({key: tag text}, footer line) for listing() rows. The footer
    counts the eligible reserves the backup could re-check itself. Never raises."""
    try:
        acc = sourcecheck.backup_access(access)
        tags = backup_tags([k for k, _ in rows], acc, root)
        if acc is None:
            foot = ("backup-checkable reserves: unavailable (content/learn/backup-access.json missing or unreadable: "
                    "python -m studio.rehearsal import-access)")
        else:
            el = {lang: [k for k, p in rows if k.rsplit(":", 1)[1] == lang and eligible(p)] for lang in PLATFORM}
            foot = "backup-checkable reserves (eligible ones the GitHub backup could re-check itself): " + ", ".join(
                f"{lang.upper()} {sum(tags[k][0] == 'ok' for k in ks)}/{len(ks)}" for lang, ks in el.items())
        return {k: t for k, (_, t) in tags.items()}, foot
    except Exception as e:  # noqa: BLE001 - the reserve check itself goes on
        return {}, f"backup-checkable reserves: unavailable ({type(e).__name__})"


BACKUP_DAYS = 7  # the session brief's backup-checkable window


def backup_checkable_line(root=ROOT, now=None, check=None, access=None, days=BACKUP_DAYS, max_age_h=12):
    """Dec 23 (round 2 review, F5): one short session-brief line: of the booked + reserve slots the next `days` days
    would use (the runway's timeline), how many Shorts the GitHub backup could re-check itself (backup_tag). Says
    'unavailable' when backup-access.json is missing or unreadable. Never raises."""
    try:
        learn = Path(root) / "content" / "learn"
        acc = sourcecheck.backup_access(access or learn / "backup-access.json")
        if acc is None:
            return ("backup-checkable: unavailable (content/learn/backup-access.json missing or unreadable: "
                    "python -m studio.rehearsal import-access)")
        from . import fallback
        now = now or dt.datetime.now(approvals.ET)
        rec, tag = _load(check or learn / "reserve-check.json", {}), ""
        try:
            elig = rec["eligible"] if (now - dt.datetime.fromisoformat(rec["at"])).total_seconds() <= max_age_h * 3600 \
                else None
        except (KeyError, ValueError, TypeError):
            elig = None
        if not isinstance(elig, dict):
            # the quick count reads the live reserve records, so only for this checkout
            elig, tag = (eligible_slugs(fast=True), " [quick count]") if Path(root) == ROOT else (None, " [reserves unchecked]")
        chan = _load(Path(root) / "config" / "channel.json", {})
        tl = fallback.timeline(_load(learn / "approved_queue.json", {"items": []}),
                               {"en": _load(learn / "uploads.json", {}), "es": _load(learn / "uploads-es.json", {})},
                               _load(learn / "reserves.json", {"reserves": {}}), now.astimezone(approvals.ET).date(),
                               days, now, fallback.slot_times(chan),
                               {lang: set(elig.get(lang) or ()) for lang in ("en", "es")} if elig is not None else None,
                               howto_times=fallback.howto_times(chan), is_howto=fallback.howto_pred(chan, root))
        parts = []
        for lang in ("en", "es"):
            keys = [f"{r['slug']}:{lang}" for r in tl[lang] if r["kind"] in ("booked", "reserve")]
            tags = backup_tags(set(keys), acc, root)
            kinds = [tags[k][0] for k in keys]  # per slot
            n = {x: kinds.count(x) for x in ("ok", "hold", "unknown")}
            extra = ", ".join(f"{n[x]} {x}" for x in ("hold", "unknown") if n[x])
            parts.append(f"{lang.upper()} {n['ok']}/{len(keys)}" + (f" ({extra})" if extra else ""))
        return f"backup-checkable (booked + reserves, next {days} days): " + ", ".join(parts) + tag
    except Exception as e:  # the brief never fails
        return f"backup-checkable: unavailable ({type(e).__name__})"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["register", "list", "verify", "parking", "restore", "place", "backfill-sha"])
    ap.add_argument("--check", action="store_true", help="with list: exit 1 when a language is below the minimum")
    ap.add_argument("--apply", action="store_true", help="with backfill-sha: write (default: list only)")
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--lang", default="es")
    ap.add_argument("--replace")
    ap.add_argument("--slot")
    ap.add_argument("--frames-checked", default="")
    a = ap.parse_args()
    if a.cmd == "list":
        rows = listing()
        btag, bfoot = backup_listing(rows)  # Dec 23 (round 2 review, F5): informational, never changes OK/FIX
        for k, probs in rows:  # Dec 23 (upgrade scan RESERVE-1): FIX only for real problems, not ones place() restores
            print(f"{'OK ' if eligible(probs) else 'FIX'} {k}" + ("" if not probs else
                  ("  (counts; place() restores it: " + "; ".join(probs) + ")") if eligible(probs) else "  " + "; ".join(probs))
                  + (f"  [{btag[k]}]" if k in btag else ""))
        print(bfoot)
        elig = eligible_slugs(rows)
        have, need = {lang: len(s) for lang, s in elig.items()}, minimum()
        print(summary_line(have, need))
        # owner Dec 23 (decision howto-daily-dec23): How-To reserves for the daily How-To slot, vs their own minimum
        h_have, h_need = howto_counts(eligible=elig), howto_minimum()
        print(howto_summary_line(h_have, h_need))
        try:  # Dec 23 (upgrade scan RUNWAY-1); a bad queue row must never stop the reserve check itself
            print(runway_text(runway_now(elig)))
        except Exception as e:
            print(f"reserve runway: unavailable ({type(e).__name__})")
        level, line = strays_now()  # Dec 23 (upgrade scan round 2 GH-1): report only
        # Dec 23 (round 2 review): BAD (an AUTO_APPROVED stray, red in studio.doctor) was printed as WARN too
        print({"bad": "BAD ", "warn": "WARN "}.get(level, "") + line)
        _atomic_write(CHECK, {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "have": have,
                              "fix": [k for k, p in rows if not eligible(p)],
                              "eligible": {lang: sorted(s) for lang, s in elig.items()},
                              "howto": h_have})
        if a.check and (shortfall(have, need) or shortfall(h_have, h_need)):
            sys.exit(1)
    elif a.cmd == "parking":  # Dec 23 (upgrade scan CAP-1): never evaluate an unbooked reserve at a real near slot
        if "--lang" not in sys.argv:  # the shared default (es) would print a Spanish command for an English reserve
            sys.exit("give --lang en|es")
        print(_evaluate_cmd(a.slug, a.lang) if a.slug else " ".join(parking_slot(a.lang)))
    elif a.cmd == "backfill-sha":  # Dec 23 (upgrade scan round 2 GH-3): dry run unless --apply
        rows = backfill_sha(apply=a.apply)
        for k, sha, proof in rows:
            print(f"{'backfilled' if a.apply else 'would backfill'} {k} video_sha256 {sha[:12]} ({proof})")
        print(f"{len(rows)} record(s)" + ("" if a.apply else " (dry run: nothing written; --apply writes)"))
    elif a.cmd == "register":
        r = register(a.slug, a.lang, a.frames_checked)
        print(f"registered {a.slug}:{a.lang} artifact {r['artifact']['sha256'][:12]} episode {r['episode_sha256'][:12]}")
    elif a.cmd == "verify":
        probs = verify(a.slug, a.lang)
        print("healthy" if not probs else "\n".join(probs))
        sys.exit(1 if probs else 0)
    elif a.cmd == "restore":
        op = f"{a.slug}:{a.lang}"
        store = _load(STORE, {"reserves": {}})
        before = json.loads(json.dumps((store.get("reserves") or {}).get(op)))
        was_consistent = before is not None and consistent(before, _load(ROOT / "content" / "learn" / "approvals.json", {})
                                                              .get(f"{a.slug}:short:{PLATFORM[a.lang]}") or {})
        if restore(a.slug, a.lang):
            print("restored: identical artifact")
        elif was_consistent:
            # Dec 23 (upgrade review): keep the registered, gate-evaluated hash; the new local file is a RERENDER that
            # place() evaluates at the slot (writing the new hash here made an eligible reserve FIX)
            _put_back(op, before)
            print("restored: hash differs from the registered render; record kept (place() evaluates the new file at the slot)")
        else:
            print("restored: hash differs (re-evaluate at the parking slot before placing: python -m studio.reserve parking "
                  f"{a.slug} --lang {a.lang})")
    else:
        from . import publock   # owner Dec 20: never book from a checkout behind GitHub main
        publock.require_fresh("python -m studio.reserve place")
        print(json.dumps(place(a.slug, a.lang, a.replace, a.slot), ensure_ascii=False))


if __name__ == "__main__":
    main()
