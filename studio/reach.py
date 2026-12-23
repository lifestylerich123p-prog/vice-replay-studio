"""YouTube "reach" reports (thumbnail impressions + impression click-through) for both channels (Dec 23, 2026).

    python -m studio.reach types [--lang en|es]            # report types the channel can use (read-only)
    python -m studio.reach jobs [--lang en|es]             # the channel's existing reporting jobs (read-only)
    python -m studio.reach setup [--lang en|es] [--dry-run]  # ONE job for the reach report type per channel
    python -m studio.reach fetch [--lang en|es]            # new reports -> content/learn/reach/<lang>-<date>.csv
    python -m studio.reach status                          # jobs + last report date per language (no network)

Official YouTube Reporting API only (youtubereporting.googleapis.com), our own small urllib client, read-only data.
The Data API and the Analytics API don't give impressions per video per day; the Reporting API's reach report does,
once a job exists: YouTube posts one report per day, the first ones about 24-48 h after the job is created.
Tokens: English = studio.youtube_upload.token() (the key that belongs to the English channel); Spanish =
studio.youtube_es.token_for() + check_channel() (refuses any key that isn't the registered Spanish channel), the
same guard as studio.learn.analytics_es. Tokens are never printed or saved, and report downloads only ever go to
youtubereporting.googleapis.com. Reporting calls don't use YouTube Data API quota (getting a key costs 1-2 units).

setup lists the jobs first and never makes a second job for a reach report type; jobs for other report types are
listed and left alone. fetch asks only for reports created after the last one it read, skips report ids it already
has, and keeps one compact file per day: date,video_id,impressions,ctr,views (ctr = impression click-through as a
ratio, weighted by impressions; a blank cell = not in the report, never 0). No job or no report yet = "not available
yet", never 0. Job ids, report types and fetch progress: content/learn/reach-jobs.json (no channel ids, no tokens).
fetch and status never raise: a daily run that calls them can't fail because of them.
"""
import argparse
import csv
import datetime as dt
import gzip
import http.client
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
JOBS = ROOT / "content" / "learn" / "reach-jobs.json"
DIR = ROOT / "content" / "learn" / "reach"
HOST = "youtubereporting.googleapis.com"
BASE = f"https://{HOST}/v1"
LANGS = ("en", "es")
PT = ZoneInfo("America/Los_Angeles")  # YouTube report days are Pacific days
FIRST_REPORT_HOURS = 48  # YouTube: the first reports appear about 24-48 h after a job is created
KEEP_IDS = 400  # report ids remembered for dedupe (one a day per job, plus backfills)
COLUMNS = ["date", "video_id", "impressions", "ctr", "views"]
IMPRESSIONS = ("video_thumbnail_impressions", "thumbnail_impressions", "impressions")
CTR = ("video_thumbnail_impressions_ctr", "thumbnail_impressions_ctr", "impressions_ctr", "ctr")
VIEWS = ("views",)
NOTE = ("YouTube Reporting API reach jobs (studio.reach). Job ids + report type per language and what fetch has "
        "read; no channel ids, no tokens. Day files: content/learn/reach/<lang>-<date>.csv.")


class ReachError(Exception):
    """A Reporting API call failed; the message is already scrubbed and says what to do."""


def _scrub(text):
    """No tokens, channel ids, project numbers or e-mail addresses in anything we print or save."""
    t = str(text or "")
    t = re.sub(r"ya29\.[\w.-]+", "[token]", t)
    t = re.sub(r"(?i)(bearer\s+)[\w.-]+", r"\1[token]", t)
    t = re.sub(r"UC[\w-]{22}", "[channel]", t)
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]", t)
    t = re.sub(r"(?i)(projects?[=/:])[\w-]+", r"\1[project]", t)
    t = re.sub(r"\d{7,}", "[number]", t)
    return t


# ---- HTTP (tests replace _urlopen) -------------------------------------------------------------------------------
class _SameHostRedirect(urllib.request.HTTPRedirectHandler):
    """urllib copies the Authorization header to a redirect target on ANY host: refuse a redirect off the Reporting API
    host so the key is only ever sent to youtubereporting.googleapis.com (Google's own media redirects stay there)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        u = urllib.parse.urlparse(newurl)
        if u.scheme != "https" or u.netloc != HOST:  # never the key over plain http or to another host
            raise ReachError(f"refused a redirect to {u.scheme or '?'}://{u.netloc or '?'}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_SameHostRedirect)


def _urlopen(request, timeout=60):
    return _OPENER.open(request, timeout=timeout)


def _brief(text):
    """One scrubbed line from a Google error body: 'STATUS: message' when it's JSON, else the text squeezed."""
    try:
        e = json.loads(text).get("error") or {}
        text = ": ".join(str(x) for x in (e.get("status"), e.get("message")) if x)
    except (ValueError, AttributeError):
        pass
    return _scrub(" ".join(str(text or "").split()))[:240]


def _explain(code, body):
    b = body or ""
    if code == 403 and ("SERVICE_DISABLED" in b or "accessNotConfigured" in b or "has not been used" in b):
        return ("the YouTube Reporting API is not enabled in the Google Cloud project that holds YT_CLIENT_ID. Owner "
                "step: Google Cloud Console -> APIs & Services -> Library -> 'YouTube Reporting API' -> Enable (free), "
                "then run this again")
    if code == 403 and ("insufficient" in b.lower() or "ACCESS_TOKEN_SCOPE_INSUFFICIENT" in b):
        return ("the YouTube key lacks the yt-analytics.readonly permission: reconnect with tools/youtube_auth.py "
                "(it asks for that permission) and save the new refresh token")
    if code == 401:
        return "YouTube refused the key (401): reconnect with tools/youtube_auth.py"
    if code == 404:
        return "not found (404): the job or report no longer exists on YouTube"
    if code == 429 or "RESOURCE_EXHAUSTED" in b:
        return "rate-limited by YouTube (429): try again later"
    return f"YouTube Reporting API error {code}"


def api(method, url, tok, body=None, raw=False):
    """One Reporting API call. Returns parsed JSON (or bytes with raw=True). Raises ReachError, never prints a token."""
    u = urllib.parse.urlparse(url)
    if u.scheme != "https" or u.netloc != HOST:
        raise ReachError(f"refused: {u.netloc or url[:40]} is not {HOST} (the key is only sent to the Reporting API)")
    data = json.dumps(body).encode() if body is not None else None
    h = {"Authorization": f"Bearer {tok}", **({"Content-Type": "application/json"} if data is not None else {})}
    try:
        with _urlopen(urllib.request.Request(url, data=data, method=method, headers=h)) as r:
            out = r.read()
    except urllib.error.HTTPError as e:
        try:
            text = e.read().decode(errors="ignore")
        except Exception:  # noqa: BLE001 - an unreadable error body still gets the status line
            text = ""
        raise ReachError(f"{_explain(e.code, text)}. YouTube said: {_brief(text) or e.code}") from None
    except (urllib.error.URLError, OSError) as e:
        raise ReachError(f"{HOST} unreachable ({_scrub(getattr(e, 'reason', e))}): the network or its proxy refused "
                         "the connection") from None
    except http.client.HTTPException as e:  # IncompleteRead & co: a cut-off download, kept as a per-report failure
        raise ReachError(f"{HOST} download cut off ({type(e).__name__})") from None
    if raw:
        return out
    return json.loads(out) if out else {}


def paged(path, tok, key, params=None, limit=50):
    """Every item of a list call, following nextPageToken (at most `limit` pages)."""
    out, page = [], None
    for _ in range(limit):
        q = {**(params or {}), **({"pageToken": page} if page else {})}
        d = api("GET", f"{BASE}/{path}" + (("?" + urllib.parse.urlencode(q)) if q else ""), tok)
        out += d.get(key) or []
        page = d.get("nextPageToken")
        if not page:
            break
    return out


# ---- tokens --------------------------------------------------------------------------------------------------------
def get_token(lang):
    """Access token for one channel. Spanish: only a key that studio.youtube_es.check_channel accepts."""
    try:
        if lang == "es":
            from . import youtube_es as y
            tok = y.token_for(y.config().get("vice-replay-es", {}).get("channel_id"), y.ENV)
            y.check_channel(tok)  # sys.exit unless this is the registered Spanish channel (never the English one)
            return tok
        if lang == "en":
            from .youtube_upload import token
            return token()
    except SystemExit as e:
        raise ReachError(f"no usable {lang} key: {_scrub(e)}") from None
    except (urllib.error.URLError, OSError, ValueError, KeyError) as e:
        raise ReachError(f"no usable {lang} key: {_scrub(e)}") from None
    raise ReachError(f"unknown language {lang!r}")


# ---- saved state -----------------------------------------------------------------------------------------------------
def load():
    try:
        got = json.loads(JOBS.read_text())
    except (OSError, ValueError):
        return {}
    if not isinstance(got, dict):
        return {}
    return {k: v for k, v in got.items() if k == "note" or isinstance(v, dict)}  # a damaged language entry = no state


def save(state):
    state = {"note": NOTE, **{k: v for k, v in state.items() if k != "note"}}
    JOBS.parent.mkdir(parents=True, exist_ok=True)
    JOBS.write_text(json.dumps(state, indent=1, ensure_ascii=False) + "\n")


def _ts(s):
    """RFC3339 (YouTube sends up to 9 fractional digits) -> aware datetime, or None."""
    if not s:
        return None
    m = re.match(r"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?(Z|[+-]\d\d:\d\d)?$", str(s))
    if not m:
        return None
    frac = (m.group(2) or "")[:7]
    tz = m.group(3) or "Z"
    return dt.datetime.fromisoformat(m.group(1) + frac + ("+00:00" if tz == "Z" else tz))


EPOCH = dt.datetime(1970, 1, 1, tzinfo=dt.timezone.utc)


def _now():
    return dt.datetime.now(dt.timezone.utc)


# ---- report types + jobs -------------------------------------------------------------------------------------------
def report_types(tok):
    return paged("reportTypes", tok, "reportTypes")


def list_jobs(tok):
    return paged("jobs", tok, "jobs")


def is_reach(type_id):
    return "reach" in str(type_id or "").lower()


def pick_reach_type(types):
    """The reach report type to use: not deprecated, not system-managed; the 'basic' one first (smallest files)."""
    ok = [t for t in types if is_reach(t.get("id")) and not t.get("deprecateTime") and not t.get("systemManaged")]
    ok.sort(key=lambda t: (0 if "basic" in t["id"] else 1, t["id"]))
    return ok[0]["id"] if ok else None


def ensure_job(lang, tok, dry_run=False, now=None):
    """(job dict, how, other jobs). Lists jobs first: an existing job for ANY reach type is reused, never duplicated;
    other report types' jobs are only reported. Creates one job only when no reach job exists."""
    jobs = list_jobs(tok)
    reach = [j for j in jobs if is_reach(j.get("reportTypeId"))]
    others = [j for j in jobs if not is_reach(j.get("reportTypeId"))]
    saved = (load().get(lang) or {}).get("job_id")
    if reach:
        reach.sort(key=lambda j: (j.get("id") != saved, "basic" not in str(j.get("reportTypeId")), j.get("createTime", "")))
        return reach[0], "existing job reused", others
    wanted = pick_reach_type(report_types(tok))
    if not wanted:
        return None, "no reach report type is offered for this channel", others
    if dry_run:
        return {"reportTypeId": wanted}, "would create (dry run)", others
    job = api("POST", f"{BASE}/jobs", tok, {"reportTypeId": wanted, "name": f"Vice Replay reach ({lang})"})
    return job, "created", others


def record_job(lang, job, how, now=None):
    state = load()
    entry = state.get(lang) or {}
    if entry.get("job_id") != job.get("id"):
        entry = {}  # a different job: its fetch progress doesn't carry over
    entry.update({"job_id": job.get("id"), "report_type": job.get("reportTypeId"), "job_created": job.get("createTime"),
                  "how": how, "recorded": (now or _now()).isoformat(timespec="seconds")})
    state[lang] = entry
    save(state)
    return entry


# ---- CSV -> compact rows -----------------------------------------------------------------------------------------
def _num(v):
    v = (v or "").strip()
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _col(header, names):
    low = {h.strip().lower(): h for h in header}
    for n in names:
        if n in low:
            return low[n]
    return None


def _day(v):
    v = (v or "").strip()
    if re.fullmatch(r"\d{8}", v):
        return f"{v[:4]}-{v[4:6]}-{v[6:]}"
    return v[:10] if re.match(r"\d{4}-\d\d-\d\d", v) else ""


def compact(raw, default_day=""):
    """Report CSV (bytes or text, gzip allowed) -> {day: [row dicts]}, one row per video per day: impressions summed,
    ctr weighted by impressions, views summed. A metric the report lacks stays None (blank), never 0."""
    if isinstance(raw, bytes):
        if raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        raw = raw.decode("utf-8-sig", errors="replace")
    rd = csv.reader(io.StringIO(raw))
    header = next(rd, None)
    if not header:
        return {}
    idx = {h: i for i, h in enumerate(header)}
    c_day, c_vid = _col(header, ("date", "day")), _col(header, ("video_id", "video"))
    c_imp, c_ctr, c_views = _col(header, IMPRESSIONS), _col(header, CTR), _col(header, VIEWS)
    agg = {}
    for row in rd:
        if not row or all(not x.strip() for x in row):
            continue
        get = lambda c: row[idx[c]] if c is not None and idx[c] < len(row) else ""  # noqa: E731
        day = _day(get(c_day)) or default_day
        key = (day, get(c_vid).strip())
        a = agg.setdefault(key, {"imp": None, "clicks": None, "imp_ctr": 0, "views": None})
        imp, ctr, views = _num(get(c_imp)), _num(get(c_ctr)), _num(get(c_views))
        if imp is not None:
            a["imp"] = (a["imp"] or 0) + imp
            if ctr is not None:  # CTR is weighted only over the rows that report one (a blank CTR is unknown, not 0)
                a["clicks"] = (a["clicks"] or 0) + imp * ctr
                a["imp_ctr"] += imp
        if views is not None:
            a["views"] = (a["views"] or 0) + views
    out = {}
    for (day, vid), a in sorted(agg.items()):
        ctr = None
        if a["imp_ctr"] and a["clicks"] is not None:
            ctr = round(a["clicks"] / a["imp_ctr"], 5)
        # no impressions with a CTR: click-through is undefined (None), never 0
        out.setdefault(day, []).append({"date": day, "video_id": vid,
                                        "impressions": None if a["imp"] is None else int(round(a["imp"])),
                                        "ctr": ctr, "views": None if a["views"] is None else int(round(a["views"]))})
    return out


def write_day(lang, day, rows):
    """content/learn/reach/<lang>-<day>.csv, most impressions first (a newer report for the same day replaces it)."""
    DIR.mkdir(parents=True, exist_ok=True)
    rows = sorted(rows, key=lambda r: (-(r["impressions"] or 0), r["video_id"]))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(COLUMNS)
    for r in rows:
        w.writerow(["" if r[c] is None else r[c] for c in COLUMNS])
    path = DIR / f"{lang}-{day}.csv"
    path.write_text(buf.getvalue())
    return path


def read_day(path):
    with open(path, newline="") as f:
        return [{k: (None if v == "" else v) for k, v in r.items()} for r in csv.DictReader(f)]


# ---- fetch -----------------------------------------------------------------------------------------------------------
def _not_yet(entry, now):
    made = _ts(entry.get("job_created"))
    if made:
        h = (now - made).total_seconds() / 3600
        if h < FIRST_REPORT_HOURS:
            return (f"not available yet (the job is {h:.0f} h old; YouTube posts the first reports about 24-48 h "
                    "after a job is created)")
        return f"not available yet (no report from YouTube {h:.0f} h after the job was created)"
    return "not available yet (no report from YouTube so far)"


def fetch(lang, tok=None, now=None):
    """Download the job's new reports into day files. Returns a short summary line and never raises: any failure is
    returned (and saved as last_error) instead."""
    try:
        return _fetch(lang, tok=tok, now=now)
    except Exception as e:  # noqa: BLE001 - report-only: a non-JSON body or a cut-off download must not escape
        now = now or _now()
        state = load()
        entry = state.get(lang) or {}
        entry["last_error"] = _scrub(e)[:300]
        entry["last_try"] = now.isoformat(timespec="seconds")
        state[lang] = entry
        try:
            save(state)
        except OSError:
            pass
        return f"reach {lang}: unavailable: {_scrub(e)[:200]}"


def _fetch(lang, tok=None, now=None):
    now = now or _now()
    state = load()
    entry = state.get(lang) or {}
    job = entry.get("job_id")
    if not job:
        return f"reach {lang}: not available yet (no reach job: run python -m studio.reach setup --lang {lang})"
    try:
        tok = tok or get_token(lang)
        params = {"pageSize": 100, **({"createdAfter": entry["last_report_created"]}
                                      if entry.get("last_report_created") else {})}
        reports = paged(f"jobs/{urllib.parse.quote(job, safe='')}/reports", tok, "reports", params)
    except ReachError as e:
        entry["last_error"] = str(e)[:300]
        entry["last_try"] = now.isoformat(timespec="seconds")
        state[lang] = entry
        save(state)
        return f"reach {lang}: unavailable: {e}"
    seen = set(entry.get("report_ids") or [])
    new = sorted((r for r in reports if r.get("id") and r["id"] not in seen),
                 key=lambda r: (_ts(r.get("createTime")) or EPOCH, _ts(r.get("startTime")) or EPOCH))
    days, err, done = [], None, 0
    for r in new:
        start = _ts(r.get("startTime"))
        default_day = start.astimezone(PT).date().isoformat() if start else ""
        try:
            raw = api("GET", r.get("downloadUrl") or "", tok, raw=True)
        except ReachError as e:
            err = e
            break  # keep what's done; the next fetch resumes from here (createdAfter = last one that worked)
        try:
            by_day = compact(raw, default_day) or ({default_day: []} if default_day else {})
        except (csv.Error, ValueError, OSError, EOFError) as e:  # truncated gzip, NUL bytes: retried next fetch
            err = ReachError(f"report {r['id']} could not be read ({type(e).__name__})")
            break
        for day, rows in by_day.items():
            if day:
                write_day(lang, day, rows)
                days.append((day, rows))
        seen.add(r["id"])
        done += 1
        entry["report_ids"] = (entry.get("report_ids") or []) + [r["id"]]
        if _ts(r.get("createTime")) and (_ts(r["createTime"]) > (_ts(entry.get("last_report_created")) or EPOCH)):
            entry["last_report_created"] = r["createTime"]  # kept exactly as YouTube wrote it, for createdAfter
        if days:
            entry["last_data_date"] = max(entry.get("last_data_date") or "", max(d for d, _ in days))
    entry["report_ids"] = (entry.get("report_ids") or [])[-KEEP_IDS:]
    entry["last_fetch"] = now.isoformat(timespec="seconds")
    if err:
        entry["last_error"] = str(err)[:300]
    else:
        entry.pop("last_error", None)
    state[lang] = entry
    save(state)
    if not new:
        if not entry.get("last_data_date"):
            return f"reach {lang}: {_not_yet(entry, now)}"
        return f"reach {lang}: no new report since the last fetch (latest day {entry['last_data_date']})"
    return _summary(lang, done, days, err)


def _summary(lang, done, days, err):
    line = f"reach {lang}: {done} new report(s), {len({d for d, _ in days})} day file(s) written"
    if days:
        latest = {}
        for d, r in days:  # oldest report first: a newer report for the same day replaces the older one, as in the file
            latest[d] = r
        day = max(latest)
        rows = latest[day]
        imp = [r["impressions"] for r in rows if r["impressions"] is not None]
        if imp:
            clicks = sum((r["impressions"] or 0) * r["ctr"] for r in rows if r["ctr"] is not None)
            with_ctr = sum(r["impressions"] or 0 for r in rows if r["ctr"] is not None)
            ctr = f"{100 * clicks / with_ctr:.1f}%" if with_ctr else "not in the report"
            line += (f"; {day}: {sum(imp):,} impressions over {len(rows)} videos, click-through {ctr}")
            top = sorted((r for r in rows if r["impressions"]), key=lambda r: (-r["impressions"], r["video_id"]))[:3]
            if top:
                line += "; top: " + ", ".join(
                    f"{r['video_id']} {r['impressions']:,}" + (f" ({100 * r['ctr']:.1f}%)" if r["ctr"] is not None else "")
                    for r in top)
        else:
            line += f"; {day}: no impression rows in the report (not available, not 0)"
        if all(r["views"] is None for r in rows):
            line += "; views: not in this report type"
    if err:
        line += f"; stopped early: {err}"
    return line


def fetch_all(langs=LANGS, now=None):
    out = []
    for lang in langs:
        try:
            out.append(fetch(lang, now=now))
        except Exception as e:  # noqa: BLE001 - report-only: a daily run must never fail because of this
            out.append(f"reach {lang}: unavailable: {_scrub(e)[:200]}")
    return out


# ---- status ----------------------------------------------------------------------------------------------------------
def status(now=None):
    now = now or _now()
    state, lines = load(), []
    for lang in LANGS:
        e = state.get(lang) or {}
        if not e.get("job_id"):
            lines.append(f"reach {lang}: no job (python -m studio.reach setup --lang {lang})")
            continue
        files = sorted(DIR.glob(f"{lang}-*.csv")) if DIR.exists() else []
        last = e.get("last_data_date") or (files[-1].stem[len(lang) + 1:] if files else None)
        try:
            line = (f"reach {lang}: job {e['job_id']} ({e.get('report_type')}, {e.get('how')}, created "
                    f"{str(e.get('job_created') or '?')[:16]}); ")
            line += f"last report day {last}, {len(files)} day file(s)" if last else _not_yet(e, now)
            if e.get("last_fetch"):
                line += f"; last fetch {str(e['last_fetch'])[:16]}"
            if e.get("last_error"):
                line += f"; last error: {str(e['last_error'])[:160]}"
        except Exception:  # noqa: BLE001 - status never raises (a hand-edited or damaged state file)
            line = f"reach {lang}: state unreadable in {JOBS.name}"
        lines.append(line)
    return lines


# ---- CLI -------------------------------------------------------------------------------------------------------------
def _langs(a):
    return [a.lang] if a.lang else list(LANGS)


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m studio.reach", description=__doc__.split("\n\n")[0])
    p.add_argument("cmd", choices=["types", "jobs", "setup", "fetch", "status"])
    p.add_argument("--lang", choices=LANGS)
    p.add_argument("--dry-run", action="store_true", help="setup: show what it would create, create nothing")
    a = p.parse_args(argv)
    if a.cmd == "status":
        print("\n".join(status()))
        return 0
    if a.cmd == "fetch":
        print("\n".join(fetch_all(_langs(a))))
        return 0
    rc = 0
    for lang in _langs(a):
        try:
            tok = get_token(lang)
            if a.cmd == "types":
                ts = report_types(tok)
                print(f"{lang}: {len(ts)} report type(s)")
                for t in sorted(ts, key=lambda t: t.get("id", "")):
                    flags = [x for x in ("deprecated" if t.get("deprecateTime") else "",
                                         "system-managed" if t.get("systemManaged") else "",
                                         "REACH" if is_reach(t.get("id")) else "") if x]
                    print(f"  {t.get('id')}" + (f"  [{', '.join(flags)}]" if flags else ""))
            elif a.cmd == "jobs":
                js = list_jobs(tok)
                print(f"{lang}: {len(js)} job(s)" + ("" if js else " (none yet)"))
                for j in js:
                    print(f"  {j.get('id')}  {j.get('reportTypeId')}  created {(j.get('createTime') or '')[:16]}")
            else:
                job, how, others = ensure_job(lang, tok, dry_run=a.dry_run)
                for j in others:
                    print(f"{lang}: other job left untouched: {j.get('id')} {j.get('reportTypeId')} "
                          f"(created {(j.get('createTime') or '')[:16]})")
                if not job:
                    print(f"{lang}: {how}: nothing created")
                    continue
                if not a.dry_run:
                    record_job(lang, job, how)
                print(f"{lang}: {how}: {job.get('id', '(new)')} {job.get('reportTypeId')}"
                      + (f" created {job['createTime'][:16]}" if job.get("createTime") else ""))
        except ReachError as e:
            print(f"{lang}: {a.cmd} failed: {e}")
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main())
