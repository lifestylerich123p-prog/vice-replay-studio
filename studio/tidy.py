"""Keep the project tidy and write content/INDEX.md, the one small map every run reads first. Free: no AI, no network.

    python -m studio.tidy            # clean + rebuild the index
    python -m studio.tidy --dry-run  # only show what would be removed

What it does:
- output/: removes render work folders; removes videos already uploaded (uploaded.json) after 2 days and any other
  render after 7 days (uploaded.json is always kept, so nothing gets uploaded twice). A Short with a slot in the next
  7 days in either language keeps its renders (booked_slugs).
- media/gameplay/raw/: removes downloaded recordings older than 14 days (their highlights stay in media/gameplay/).
- content/learn/market-*.md: keeps the newest 14, moves older ones to content/archive/learn/.
- site/live.json: keeps the newest 40 updates.
- YouTube API data about other channels (market-*.md, research/competitors/, competitor tables + API cache in
  database/vice.db) is deleted after 30 days (YouTube API Services Developer Policies: refresh or delete
  non-authorized data within 30 days). Our own channels' numbers are kept.
- __pycache__ folders and stray .DS_Store files.
- Footage: once the owner's own gameplay reaches GAMEPLAY_TARGET highlights in media/gameplay/, retires the stock
  library: trailer clips and screenshots go to media/_retired/ (not committed; re-downloadable from
  rockstargames.com/VI/downloads), except a small core kept for website share cards, thumbnails and news about a
  specific character (anything referenced in tools/ or site/, plus the first shot of each place/character).
- Writes content/INDEX.md: every episode (date, title, YouTube ids), every website guide, the latest learning
  files and where each kind of thing lives, so runs don't spend time searching.
- Video identities (Impl 002.3, owner Dec 6): the YouTube ids come from the COMMITTED publishing receipts written at
  upload time (content/learn/uploads.json = English channel, uploads-es.json = Spanish channel), not from
  output/<slug>/uploaded.json, which exists only in the container that did the upload. A local receipt may add an id
  (flagged "local receipt only"), never remove or replace a registry record; an id the previous index showed is never
  dropped by a rebuild (kept and flagged when no receipt is found); conflicts and wrong-channel records are listed
  under "Receipt problems" instead of being shown as verified. Nothing here writes to a registry.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import shutil
import time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DAY = 86400
ET = ZoneInfo("America/New_York")


def age_days(p):
    return (time.time() - p.stat().st_mtime) / DAY


GAMEPLAY_TARGET = 30


RETENTION_DAYS = 30  # YouTube API Services Developer Policies: other channels' data is refreshed or deleted within 30 days


def youtube_retention(dry, gone, today=None):
    """Delete YouTube API data about OTHER channels older than 30 days (Nov 23, before the quota-extension audit):
    dated research files (market-*.md, market-es-*.md, research/competitors/*-YYYY-MM-DD.*, their archive copies)
    and the competitor/API-cache rows in database/vice.db. Our own channels' data (authorized) is not touched."""
    import datetime as dt
    import re
    import sqlite3
    today = today or dt.date.today()
    cutoff = today - dt.timedelta(days=RETENTION_DAYS)
    files = []
    for folder, pat in ((ROOT / "content" / "learn", "market-*.md"), (ROOT / "content" / "archive" / "learn", "market-*.md"),
                        (ROOT / "research" / "competitors", "*")):
        files += [f for f in folder.glob(pat) if f.is_file()] if folder.exists() else []
    for f in files:
        m = re.search(r"(\d{4}-\d{2}-\d{2})", f.name)
        if m and dt.date.fromisoformat(m.group(1)) < cutoff:
            gone.append(f"{f.relative_to(ROOT)} (other channels' YouTube data, over {RETENTION_DAYS} days)")
            if not dry:
                f.unlink()
    db = ROOT / "database" / "vice.db"
    if db.exists():
        con = sqlite3.connect(db)
        stamp = cutoff.isoformat()
        for table in ("competitor_videos", "competitor_channels", "cache"):
            try:
                n = con.execute(f"SELECT COUNT(*) FROM {table} WHERE fetched_at < ?", (stamp,)).fetchone()[0]
            except sqlite3.OperationalError:
                continue
            if n:
                gone.append(f"database/vice.db {table}: {n} rows over {RETENTION_DAYS} days")
                if not dry:
                    con.execute(f"DELETE FROM {table} WHERE fetched_at < ?", (stamp,))
        con.commit()
        con.close()


def retire_stock(dry, gone):
    gp = ROOT / "media" / "gameplay"
    clips = [p for p in gp.glob("*") if p.suffix.lower() in {".mp4", ".mov", ".mkv", ".webm", ".m4v"}] if gp.exists() else []
    if len(clips) < GAMEPLAY_TARGET:
        return
    refs = ""
    for f in list((ROOT / "tools").glob("*.py")) + list((ROOT / "site").rglob("*.json")):
        refs += f.read_text(errors="ignore")
    seen, keep = set(), set()
    for p in sorted((ROOT / "media" / "official").glob("*")):
        group = re.sub(r"-\d+$", "", p.stem)
        if p.name in refs or group not in seen:
            keep.add(p.name)
        seen.add(group)
    dest = ROOT / "media" / "_retired"
    stock = [p for p in (ROOT / "media" / "official").glob("*") if p.name not in keep]
    stock += list((ROOT / "media" / "trailer").glob("*")) if (ROOT / "media" / "trailer").exists() else []
    for p in stock:
        gone.append(f"{p.relative_to(ROOT)} -> media/_retired/ (gameplay replaces it)")
        if not dry:
            dest.mkdir(exist_ok=True)
            shutil.move(str(p), dest / p.name)


def queued_files():
    """Files the Instagram queue (content/learn/reels_queue.json) still has to post: never clean these."""
    qf = ROOT / "content" / "learn" / "reels_queue.json"
    keep = set()
    if qf.exists():
        for it in json.loads(qf.read_text()):
            if it.get("posted"):
                continue
            if it.get("video"):
                keep.add((ROOT / it["video"]).resolve())
            elif it.get("episode"):
                slug = Path(it["episode"]).stem
                name = f"{slug}-short" + ("" if it.get("item") in (None, "short") else f"-{it['item']}")
                keep.add((ROOT / "output" / slug / f"{name}.mp4").resolve())
    return keep


def booked_slugs(today=None, days=7):
    """Slugs with a slot from today to `days` ahead in either language (approved_queue.json): their renders may still be
    waiting for the other language's upload. Jan 1: the English upload's cleanup took the Spanish file one step before
    its own upload. None = the queue can't be read (then no render is deleted)."""
    today = today or dt.datetime.now(ET).date()
    last = today + dt.timedelta(days=days)
    try:
        items = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text())["items"]
        return {i["slug"] for i in items for lang in ("en", "es")
                if i.get(lang) and today <= dt.date.fromisoformat(i[lang][0]) <= last}
    except FileNotFoundError:
        return set()
    except (ValueError, KeyError, TypeError, IndexError):
        return None


def clean(dry):
    gone, freed = [], 0

    def rm(p):
        nonlocal freed
        size = sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.is_dir() else p.stat().st_size
        freed += size
        gone.append(str(p.relative_to(ROOT)))
        if not dry:
            shutil.rmtree(p) if p.is_dir() else p.unlink()

    out = ROOT / "output"
    keep = queued_files()  # videos still waiting in the Instagram queue
    booked = booked_slugs()  # and folders with a YouTube slot still ahead
    if out.exists():
        for d in out.iterdir():
            if not d.is_dir():
                if d.suffix == ".mp4" and age_days(d) > 2:
                    rm(d)
                continue
            for w in d.glob("work*"):
                # a render still running writes here: leave folders touched in the last hour alone
                if any(age_days(f) < 1 / 24 for f in [w, *w.rglob("*")]):
                    continue
                rm(w)
            if booked is None or d.name in booked:
                continue
            uploaded = (d / "uploaded.json").exists()
            for f in d.rglob("*"):
                if f.is_file() and f.name != "uploaded.json" and f.exists() and f.resolve() not in keep:
                    if age_days(f) > 7 or (uploaded and age_days(f) > 2):
                        rm(f)
            for sub in sorted((p for p in d.rglob("*") if p.is_dir()), reverse=True):
                # an empty folder made in the last hour can be a second render's, about to be written to (Dec 25)
                if sub.exists() and not any(sub.iterdir()) and age_days(sub) >= 1 / 24 and not dry:
                    sub.rmdir()
    raw = ROOT / "media" / "gameplay" / "raw"
    if raw.exists():
        for f in raw.iterdir():
            if f.is_file() and age_days(f) > 14:
                rm(f)
    learn = ROOT / "content" / "learn"
    markets = sorted(learn.glob("market-*.md"))
    for f in markets[:-14]:
        gone.append(f"{f.relative_to(ROOT)} -> content/archive/learn/")
        if not dry:
            dest = ROOT / "content" / "archive" / "learn"
            dest.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), dest / f.name)
    live = ROOT / "site" / "live.json"
    if live.exists():
        items = json.loads(live.read_text())
        if len(items) > 40:
            gone.append(f"site/live.json: {len(items) - 40} old updates")
            if not dry:
                live.write_text(json.dumps(items[:40], ensure_ascii=False, indent=1))
    youtube_retention(dry, gone)
    retire_stock(dry, gone)
    for p in list(ROOT.rglob("__pycache__")) + list(ROOT.rglob(".DS_Store")):
        if ".git" not in p.parts and p.exists():
            rm(p)
    return gone, freed


def episode_rows():
    log = (ROOT / "content" / "log.md").read_text() if (ROOT / "content" / "log.md").exists() else ""
    dates = {}
    for line in log.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) >= 2 and re.match(r"\d{4}-\d{2}-\d{2}", cells[0]):
            dates.setdefault(cells[1], cells[0])
    # Episodes the log doesn't name (made in a batch, or in a helper chat): the day the file entered git.
    try:
        added = subprocess.run(["git", "log", "--diff-filter=A", "--format=@%as", "--name-only", "--", "episodes/"],
                               cwd=ROOT, capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        added = ""
    first, day = {}, None
    for line in added.splitlines():
        if line.startswith("@"):
            day = line[1:]
        elif line.endswith(".json") and day:
            first[Path(line).stem] = day  # git log runs newest first, so the last one seen is the first add
    for slug, d in first.items():
        dates.setdefault(slug, d)
    ids, _ = receipts()
    rows = []
    for f in sorted((ROOT / "episodes").glob("*.json")):
        try:
            ep = json.loads(f.read_text())
        except ValueError:
            continue
        slug = ep.get("slug", f.stem)
        kind = "video" if ep.get("segments") else "Short"
        rows.append((dates.get(slug, "?"), slug, kind, ep.get("title", ""), ids_text(ids.pop(slug, []))))
    for slug, entries in ids.items():  # receipts whose episode file is gone: still listed, never hidden
        day = next((e["day"] for e in entries if e.get("day")), "?")
        rows.append((day, slug, "receipt only", next((e["title"] for e in entries if e.get("title")), ""), ids_text(entries)))
    return sorted(rows, reverse=True)


VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
REGISTRIES = (("en", "uploads.json", ""), ("es", "uploads-es.json", "es "))  # channel, committed file, label prefix


def _load(f):
    try:
        return json.loads(f.read_text()) if f.exists() else {}, None
    except (ValueError, OSError) as e:
        return {}, f"{f.name} unreadable ({str(e)[:60]}): its ids are missing from this rebuild, fix the file"


def receipts(root=None):
    """({slug: [entry]}, [problem]) from the committed publishing receipts, plus flagged local receipts.
    entry = {"label", "id", "note", "day", "title", "source"}. Authoritative: content/learn/uploads.json (English channel)
    and uploads-es.json (Spanish channel). Local output/<slug>/uploaded.json (English uploader, this container only)
    never replaces or removes a registry record: an id it has that no registry has is shown as "local receipt only";
    an id it files under another slug, or that the Spanish registry owns, is a problem, not a verified id."""
    root = Path(root or ROOT)
    learn = root / "content" / "learn"
    by_slug, problems, owner = {}, [], {}
    for ch, name, prefix in REGISTRIES:
        reg, err = _load(learn / name)
        if err:
            problems.append(err)
        for vid, r in (reg or {}).items():
            if not isinstance(r, dict) or not r.get("slug") or not VIDEO_ID.fullmatch(vid):
                problems.append(f"{name}: record {vid!r} has no slug or is not a YouTube id: not shown")
                continue
            if vid in owner:
                problems.append(f"{vid} is in both channel registries ({owner[vid][0]}: {owner[vid][1]}, {ch}: {r['slug']}): "
                                f"wrong-channel record, check which channel owns it on YouTube")
                for e in by_slug.get(owner[vid][1], []):
                    if e["id"] == vid:
                        e["note"] = "CONFLICT: in both channel registries"
                note = "CONFLICT: in both channel registries"
            else:
                note = "retired" if r.get("retired") else "private" if r.get("hidden") else ""
                owner[vid] = (ch, r["slug"])
            by_slug.setdefault(r["slug"], []).append({"label": prefix + (r.get("item") or "video"), "id": vid, "note": note,
                                                      "day": str(r.get("uploaded") or "")[:10], "title": r.get("title", ""),
                                                      "source": name})
    for up in sorted((root / "output").glob("*/uploaded.json")):
        slug = up.parent.name
        done, err = _load(up)
        if err:
            problems.append(f"output/{slug}/{err}")
            continue
        for k, v in (done or {}).items():
            vid = v.get("id") if isinstance(v, dict) else None
            if not vid:
                continue
            if not VIDEO_ID.fullmatch(str(vid)):
                problems.append(f"output/{slug}/uploaded.json {k}: {vid!r} is not a YouTube id: not shown")
            elif vid not in owner:
                by_slug.setdefault(slug, []).append({"label": k, "id": vid, "note": "local receipt only, not in uploads.json",
                                                     "day": "", "title": v.get("title", ""), "source": "local"})
                problems.append(f"{vid} ({slug} {k}) has a local receipt but no registry record: add it to uploads.json "
                                f"after checking it on YouTube")
                owner[vid] = ("local", slug)
            elif owner[vid][0] == "es":
                problems.append(f"{vid}: English uploader receipt (output/{slug}) for a video the Spanish registry owns "
                                f"({owner[vid][1]}): wrong-channel record, registry kept")
            elif owner[vid][1] != slug:
                problems.append(f"{vid}: local receipt says {slug}, uploads.json says {owner[vid][1]}: registry kept, "
                                f"check on YouTube")
    return by_slug, problems


def ids_text(entries):
    seen, out = set(), []
    for e in entries:
        if e["id"] in seen:
            continue
        seen.add(e["id"])
        out.append(f"{e['label']}: {e['id']}" + (f" ({e['note']})" if e.get("note") else ""))
    return ", ".join(out) or "-"


def previous_index_ids(text):
    """{id: (slug, shown text)} from the episode table of the index this rebuild replaces."""
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 5 or not re.match(r"(\d{4}-\d{2}-\d{2}|\?)$", cells[0]):
            continue
        for m in re.finditer(r"([\w -]+?): ([A-Za-z0-9_-]{11})\b", cells[4]):
            out.setdefault(m.group(2), (cells[1], m.group(1).strip()))
    return out


def previous_index_dates(text):
    """{slug: date} from the episode table of the index this rebuild replaces."""
    out = {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and re.match(r"\d{4}-\d{2}-\d{2}$", cells[0]):
            out.setdefault(cells[1], cells[0])
    return out


def keep_previous_ids(rows, previous, problems, previous_dates=None):
    """An id the previous index showed is never erased by a rebuild: if no receipt in this checkout has it, it stays
    on its row (or a row of its own), flagged, and the rebuild reports it. Dates keep the earlier value: a shallow
    clone (fresh container, clone depth 50) sees an episode's first commit later than it was, never earlier."""
    shown = {m.group(1) for r in rows for m in re.finditer(r": ([A-Za-z0-9_-]{11})\b", r[4])}
    rows = [list(r) for r in rows]
    for r in rows:
        before = (previous_dates or {}).get(r[1])
        if before and (r[0] == "?" or before < r[0]):
            r[0] = before
    for vid, (slug, label) in previous.items():
        if vid in shown:
            continue
        add = f"{label}: {vid} (kept from the previous index; no receipt in this checkout)"
        row = next((r for r in rows if r[1] == slug), None)
        if row is None:
            rows.append(["?", slug, "receipt only", "", add])
        else:
            row[4] = add if row[4] == "-" else row[4] + ", " + add
        problems.append(f"{vid} ({slug}) was in the previous index but no receipt here has it: kept; check the registry")
    return sorted((tuple(r) for r in rows), reverse=True)


def guide_rows():
    rows = []
    for f in sorted((ROOT / "site" / "guides").glob("*.json")):
        g = json.loads(f.read_text())
        prefix = "es/guias" if g.get("lang") == "es" else "guides"
        rows.append((g.get("date", "?"), f"/{prefix}/{g['slug']}/", g.get("title", "")))
    src = (ROOT / "tools" / "site_guides.py").read_text() if (ROOT / "tools" / "site_guides.py").exists() else ""
    for chunk in src.split('\nguide("')[1:]:
        m = re.match(r'([a-z0-9-]+)", "([^"]+)"', chunk)
        if m:
            es = 'lang="es"' in chunk.split("\nguide(")[0].split("\n# ")[0]
            rows.append(("built-in", f"/{'es/guias' if es else 'guides'}/{m.group(1)}/", m.group(2)))
    return rows


def write_index():
    learn = ROOT / "content" / "learn"
    markets = sorted(learn.glob("market-*.md"))
    lines = ["# Vice Replay index (auto-generated by `python -m studio.tidy`; don't edit by hand)", "",
             "Read this first instead of searching the repo.", "",
             "## Where things live",
             "- Rules: `CLAUDE.md` · settings, links, approvals, chats: `content/owner.md` · plan: `content/launch-plan.md`",
             "- What was made: `content/log.md` · numbers: `content/performance.md`, `content/learn/channel.json`, "
             "`content/learn/analytics.json` · lessons: `content/learn/lessons.md`, `content/learn/patterns.md`",
             f"- Latest market report: `{markets[-1].relative_to(ROOT)}`" if markets else "- Latest market report: none yet",
             "- Routines: `.claude/commands/` · code: `studio/` · website: `site/` + `tools/site_guides.py` (repo vicereplay-site)",
             "- Screenshots: `media/official/` (names = place/character/car; 4K copies in `media/official-hd/`, fetched by `studio/officialhd.py`) · gameplay: `media/gameplay/` (+ processed.json)",
             "- Map (Nov 24): spots `site/map-pins.json` (2+ guides each) · map labels + pictures `studio/mappins.py`, `tools/map_pictures.py` · website tiles `tools/map_tiles.py` · Short card `chart` type `map` · photo picks `studio/cardphotos.py`",
             "- Ready to upload? `python -m studio.readiness` (every booked video: rendered, 30 fps, checks passed) · search: `content/learn/search-terms.json` (YouTube searches that find us), `content/learn/search-demand-*.md` (Google/Bing) · channel page `tools/channel_branding.py`",
             "- Owner-only tasks: `docs/OWNER-TODO.md` · gameplay capture plan: `rights/gameplay-capture-plan.md` · competitor audit, formats, 30-day plan: `docs/COMPETITOR-AUDIT.md` · long-form pilot draft: `docs/LONGFORM-PILOT-VEHICLES.md` · map pin -> our video: `site/pin-videos.json` (`studio.related`)",
             "- Renders: `output/<slug>/` (videos auto-deleted 2 days after upload; `uploaded.json` kept)",
             "- Live status: `content/learn/status.md` (`python -m studio.status`) · health: `content/learn/health.md`",
             "- Instagram: queue `content/learn/reels_queue.json`, carousels `content/carousels/`, how-to "
             "`.claude/commands/instagram.md`",
             "- Campaigns: `content/campaigns/<name>.json` (approved = owner_approved), `tracker.md`, latest scan "
             "`content/campaigns/scan-*.md`, how-to `.claude/commands/campaign-clips.md`",
             "- Channels (Vice Replay / ClipCircuit / What If Arena, who does what): `content/channels.md` (Drive copy: Creator HQ)",
             "- Learning: `content/learn/scorecard.md` (fair 24 h numbers, DO MORE / DO LESS), `content/learn/ideas.md` (researched next topics), "
             "`history.jsonl` (view snapshots) · fresh streamer moments: `python -m studio.moments <name>`",
             "- How a Short is built (Nov 22): own `chart` graphics (`studio/charts.py`: bars, counter, line, quote) or owner gameplay, "
             "statement hook, 35-55 words: `content/episode-format.md` · hook data `content/learn/hooks-2026-11-22.md` · "
             "pre-upload check `python -m studio.vice publish` · 48 h flop review `python -m studio.flops`",
             "- Fun to watch (Dec 23): new Shorts carry `\"sound\": 2` + `\"look\": 2` (not English map/location Shorts while en-route-card / en-named-next run; content/episode-format.md 'Fun to watch') · "
             "report-only render check `python -m studio.rendercheck <mp4>` (studio.ship runs it) · planned tests `docs/EXPERIMENT-BACKLOG.md`",
             "- Spanish channel (Vice Replay en Español): `content/spanish-channel.md`, registry `content/learn/uploads-es.json`, "
             "`studio/youtube_es.py` · both home pages: `python -m studio.channel_layout` · tags on old videos: `python -m studio.retag`",
             "- Night clock (Dec 27): `/night/` + `/es/noche/` and the play-along bar: data `site/night.json`, code `studio/nightclock.py`, off switch `config/night-clock.json`, pictures `node tools/night_poster.mjs`",
             "- Reference pack (playbooks, hooks, topic bank): `resources/README.md` (channel rules win over it)",
             "- Finished one-off files: `content/archive/`", "",
             "## Episodes (newest first)", "| Date | Slug | Kind | Title | YouTube ids |", "|---|---|---|---|---|"]
    idx = ROOT / "content" / "INDEX.md"
    _, problems = receipts()
    before = idx.read_text() if idx.exists() else ""
    rows = keep_previous_ids(episode_rows(), previous_index_ids(before), problems, previous_index_dates(before))
    lines += [f"| {d} | {s} | {k} | {t} | {i} |" for d, s, k, t, i in rows]
    if problems:
        lines += ["", "## Receipt problems (ids not shown as verified until fixed)"] + [f"- {p}" for p in problems]
    ch = learn / "channel.json"
    if ch.exists():
        d = json.loads(ch.read_text())
        vids = d.get("videos") or d.get("uploads") or []
        lines += ["", f"## Channel uploads (from the last learn run{', ' + d['updated'] if d.get('updated') else ''})",
                  "| YouTube id | Title | Views |", "|---|---|---|"]
        lines += [f"| {v.get('id')} | {v.get('title', '')} | {v.get('views', '')} |" for v in vids]
    lines += ["", "## Website guides", "| Date | Page | Title |", "|---|---|---|"]
    lines += [f"| {d} | {p} | {t} |" for d, p, t in guide_rows()]
    shots = sorted({re.sub(r"-\d+$", "", p.stem) for p in (ROOT / "media" / "official").glob("*.jpg")})
    lines += ["", "## Screenshot groups in media/official/", ", ".join(shots), ""]
    idx.write_text("\n".join(lines))
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    gone, freed = clean(a.dry_run)
    problems = [] if a.dry_run else write_index()
    for p in problems:
        print("RECEIPT PROBLEM:", p)
    verb = "Would remove" if a.dry_run else "Removed"
    print(f"{verb} {len(gone)} item(s), {freed / 1e6:.1f} MB" + ("" if a.dry_run else "; content/INDEX.md updated"))
    for g in gone[:30]:
        print("  -", g)


if __name__ == "__main__":
    main()
