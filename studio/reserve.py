"""Durable reserve Shorts: register, verify, restore, place (owner Dec 2: reserves must survive session resets,
container replacement and interrupted replacements; no large video files in GitHub).

A reserve is a produced, gate-qualified Short that is NOT booked. What survives a container reset is a small record in
content/learn/reserves.json (committed): the episode hash, the claims/evidence state (the evidence itself lives in the
episode's claims ledger, quotes machine-checked), the review record, the exact required assets, the render command and
the artifact hash. The render is deterministic (same code, voice, assets -> same sha256), so the artifact is
reproduced, not stored; restore() re-renders and compares the hash.

    python -m studio.reserve register <slug> [--lang es] [--frames-checked "who/what"]
    python -m studio.reserve list [--check]             # reserves with their health (private/historical uploads never count)
                                                        # + eligible count vs the rolling minimum (config reserve_minimum,
                                                        # 7 per language since owner Dec 8); --check exits 1 below it
    python -m studio.reserve verify <slug> [--lang es]
    python -m studio.reserve restore <slug> [--lang es] # re-render from the record, compare the hash
    python -m studio.reserve place <slug> --lang es [--replace <held-slug>] [--slot "YYYY-MM-DD H:MM AM"]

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
                      "duration_s": _duration(art), "stored": "not stored (deterministic render; hash proves it)"}
                     if art.exists() else None),
        "repro": [f"python -m studio.pronounce_check episodes/{slug}.json",
                  f"python -m studio.make_video episodes/{slug}.json --short" + (" --es" if lang == "es" else ""),
                  f"python -m studio.reserve verify {slug} --lang {lang}"],
    }


def register(slug, lang="es", frames_checked=""):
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


def _evaluate_cmd(slug, lang):
    return (f"python -m studio.approvals evaluate episodes/{slug}.json --platform {PLATFORM[lang]} "
            f"--at \"YYYY-MM-DD H:MM AM\", then re-register")


def verify(slug, lang="es", store=None):
    """Problems list (empty = healthy). Missing artifact is a problem restore() can fix."""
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
        probs.append(f"{UNREADABLE}: {len(blocked)} quote(s) on a page that refused the last automated read "
                     f"({blocked[0]}); place() re-finds every quote, so move them to that claim's limitations when "
                     "2 readable sources remain")
    art = artifact_path(slug, lang)
    if not art.exists():
        probs.append("artifact missing: run restore")
    else:
        sha = _sha(art)
        if rec.get("artifact") and sha != rec["artifact"]["sha256"]:
            probs.append("artifact hash differs from the record: re-evaluate (the gate binds approval to the exact file)")
        # Dec 22 (audit Q6): the gate's last evaluation must be of THIS file, or the reserve never passed QA on it
        appr = _load(ROOT / "content" / "learn" / "approvals.json", {}).get(f"{slug}:short:{PLATFORM[lang]}") or {}
        if appr.get("video_sha256") != sha:
            probs.append(f"{NOT_EVALUATED}: {_evaluate_cmd(slug, lang)}")
    return probs


UNREADABLE = "not placeable as it stands"


def unreadable_quotes(ep, cache_status=None):
    """Dec 22 (lesson L-reserve-unreadable-quote-dec22): quotes whose page refused the last automated read (the site's own
    bot check, or a login). place() re-finds EVERY quote, so a reserve quoting one counted as eligible and was then
    refused at booking (gta6-scuba-gear-where:es, two VGC quotes). Reads only the local copy's status (no network); a
    page never fetched here is left to place()'s live re-read. ["claim N: host (status)", ...]."""
    if cache_status is None:
        def cache_status(url):
            try:
                return json.loads(sourcecheck._cache_path(url).with_suffix(".json").read_text()).get("status")
            except (OSError, ValueError):
                return None
    out = []
    for ci, c in enumerate(ep.get("claims") or []):
        for e in c.get("evidence") or []:
            if e.get("quote") and e.get("url") and cache_status(e["url"]) in ("bot-protected", "login-required"):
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
    new_q, state = plan_queue(queue, slug, lang, slot, replace)  # validates before anything else happens
    if state == "already placed":
        print(f"{op}: already on {list(slot)}; verifying read-back only")
    _journal(op, "start", slot=list(slot), replace=replace)
    probs = verify(slug, lang, store)
    if any("artifact" in p for p in probs):
        same = restore(slug, lang)
        _journal(op, "restored", identical=same)
        probs = verify(slug, lang, store)
    probs = [p for p in probs if "artifact hash differs" not in p  # a re-render is re-evaluated below, not blocked
             and not p.startswith(NOT_EVALUATED)
             and not p.startswith(UNREADABLE)]  # the live quote re-read below decides (the page may read again now)
    if probs:
        _journal(op, "abort", why=probs)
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
        raise SystemExit(f"{op}: gate says {res['state']} for {list(slot)} (nothing changed): "
                         f"{res.get('blockers') or res.get('reviews')}")
    # Dec 22 (audit Q7): restore/requote/evaluate take minutes; plan again on the queue as it is NOW (pure, raises if
    # the slot was taken meanwhile), so a booking another tool wrote in between is never overwritten by the old copy
    fresh = json.loads(QUEUE.read_text())
    try:
        new_q, _ = plan_queue(fresh, slug, lang, slot, replace)
    except ValueError as e:
        _journal(op, "abort", why=f"queue changed during placement: {e}")
        raise SystemExit(f"{op}: the queue changed during placement (nothing changed): {e}")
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


RESTORABLE = "artifact missing: run restore"


def minimum(root=ROOT):
    """Rolling minimum of eligible unbooked reserves per language (owner Dec 8 'Growth phase': 7 each),
    from config/channel.json reserve_minimum; 7 when the key is absent."""
    cfg = _load(root / "config" / "channel.json", {}).get("reserve_minimum") or {}
    return {lang: int(cfg.get(lang, 7)) for lang in ("en", "es")}


def counts(rows=None, store=None, fast=False, queue=None):
    """Eligible reserves per language. Eligible = no problems, or only a missing artifact (restore() rebuilds it
    deterministically). fast=True (session brief) skips the claims/artifact checks and counts registered, unplaced,
    not-uploaded records whose episode is unchanged."""
    out = {"en": 0, "es": 0}
    if fast:
        store = store if store is not None else _load(STORE, {"reserves": {}})
        taken = {lang: booked(lang, queue) for lang in out}
        for k, rec in store["reserves"].items():
            slug, lang = k.rsplit(":", 1)
            if rec.get("placed") or lang not in out or slug in taken[lang] or (slug, "short") in uploaded(lang):
                continue
            try:
                if episode_hash(slug) == rec.get("episode_sha256") or content_hash(slug) == rec.get("episode_content_sha256"):
                    out[lang] += 1
            except FileNotFoundError:
                pass
        return out
    for k, probs in (rows if rows is not None else listing(queue)):
        lang = k.rsplit(":", 1)[1]
        if lang in out and all(p == RESTORABLE for p in probs):
            out[lang] += 1
    return out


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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["register", "list", "verify", "restore", "place"])
    ap.add_argument("--check", action="store_true", help="with list: exit 1 when a language is below the minimum")
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--lang", default="es")
    ap.add_argument("--replace")
    ap.add_argument("--slot")
    ap.add_argument("--frames-checked", default="")
    a = ap.parse_args()
    if a.cmd == "list":
        rows = listing()
        for k, probs in rows:
            print(f"{'OK ' if not probs else 'FIX'} {k}" + ("" if not probs else "  " + "; ".join(probs)))
        have, need = counts(rows), minimum()
        print(summary_line(have, need))
        _atomic_write(CHECK, {"at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "have": have,
                              "fix": [k for k, p in rows if p and not all(x == RESTORABLE for x in p)]})
        if a.check and shortfall(have, need):
            sys.exit(1)
    elif a.cmd == "register":
        r = register(a.slug, a.lang, a.frames_checked)
        print(f"registered {a.slug}:{a.lang} artifact {r['artifact']['sha256'][:12]} episode {r['episode_sha256'][:12]}")
    elif a.cmd == "verify":
        probs = verify(a.slug, a.lang)
        print("healthy" if not probs else "\n".join(probs))
        sys.exit(1 if probs else 0)
    elif a.cmd == "restore":
        print("restored: identical artifact" if restore(a.slug, a.lang) else "restored: hash differs (re-evaluate before placing)")
    else:
        from . import publock   # owner Dec 20: never book from a checkout behind GitHub main
        publock.require_fresh("python -m studio.reserve place")
        print(json.dumps(place(a.slug, a.lang, a.replace, a.slot), ensure_ascii=False))


if __name__ == "__main__":
    main()
