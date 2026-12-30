"""The test week (owner Dec 29, decision test-week-dec29: "This week we can post more [types] of videos and more video to
test them out ... next week we go back to normal").

A few extra Shorts a day at times of their own, for a fixed week, each marked with the KIND of video it tries
(`"trial": "<type>"` in the episode). config/channel.json `trial_week` holds the dates, times, cap and allowed types.
Nothing in the gate gets weaker: facts, rights, QA, duplicates and titles decide as for any Short. The routine, How-To
and 9:00 PM slots keep their Shorts and their caps; a test Short goes nowhere else, alerts no subscriber and isn't a
reserve. After the last day the slots are gone by themselves: no change is needed to go back to normal.

    python -m studio.trial          # the views checker: every test Short next to our normal Short at the SAME age,
                                    # then per type (reads our own view snapshots; costs nothing)
    python -m studio.trial --page out.html   # the same as a page for the owner
"""
import datetime as dt
import json
import os
import statistics
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
TRIAL_ONLY = "is a test-week slot"  # the gate's wording
FEW = 50  # views: the same floor as studio.growth's hours comparison


def _config(config=None):
    if config is None:
        try:
            config = json.loads((ROOT / "config" / "channel.json").read_text())
        except (OSError, ValueError):
            config = {}
    return config


def cfg(config=None):
    c = _config(config).get("trial_week") or {}
    return {"on": bool(c.get("on")) and bool(c.get("from")) and bool(c.get("to")), "from": str(c.get("from") or ""),
            "to": str(c.get("to") or ""), "slots": c.get("slots") or {}, "per_day": int(c.get("per_day", 0)),
            "types": list(c.get("types") or [])}


def kind_of(ep):
    return str((ep or {}).get("trial") or "").strip().lower() or None


def is_trial_slug(slug, episodes=None):
    try:
        return bool(kind_of(json.loads((Path(episodes or ROOT / "episodes") / f"{slug}.json").read_text())))
    except (OSError, ValueError):
        return False


def slots(lang="en", config=None, today=None):
    """The extra times of the week ("3:00 PM" style); [] when it is off or its last day has passed."""
    from . import howto
    c = cfg(config)
    today = today or dt.datetime.now(ET).date()
    if not c["on"] or today.isoformat() > c["to"]:
        return []
    return list(dict.fromkeys(t for t in (howto.norm_time(x) for x in c["slots"].get(howto.lang_of(lang)) or []) if t))


def problem(ep, day, at_trial_slot, config=None):
    """Why this Short may not take this slot, or "": test Shorts and test slots belong together, inside the dates."""
    c, kind = cfg(config), kind_of(ep)
    if not at_trial_slot:
        return f"a test Short (\"trial\": {kind!r}) goes only in a test-week slot" if kind else ""
    if not c["from"] <= day <= c["to"]:
        return f"{day} is outside the test week ({c['from']} to {c['to']})"
    if not kind:
        return f"this {TRIAL_ONLY}: only an episode marked \"trial\": \"<type>\" may take it"
    if kind not in c["types"]:
        return f"\"trial\": {kind!r} is not one of the week's types ({', '.join(c['types'])})"
    return ""


AGES = (3, 6, 12, 24, 48, 72, 168)  # hours after posting


def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs)) if xs else None


def board(lang, now=None, config=None, snaps=None, registry=None, publish=None, episodes=None, base_days=28):
    """[{slug, type, title, video, hours, views, age, at_age, normal, times}] for one channel, oldest first. `normal` = the
    median of our own GTA 6 Shorts of the 28 days before the test week AT THE SAME AGE (at least 5 of them, else None);
    `times` = this Short / normal. A number we don't have is None, never 0. publish: {video: aware datetime}."""
    from . import growth
    c, now = cfg(config), now or dt.datetime.now(ET)
    snaps = growth.snapshots() if snaps is None else snaps
    if registry is None:
        f = ROOT / "content" / "learn" / ("uploads-es.json" if lang == "es" else "uploads.json")
        registry = json.loads(f.read_text())
    publish = published(lang) if publish is None else publish
    start, end = (dt.date.fromisoformat(c[k]) for k in ("from", "to"))
    tests, normal = [], []
    for vid, r in registry.items():
        at = publish.get(vid)
        if at is None or at > now or r.get("item", "short") == "main":
            continue
        try:
            ep = json.loads((Path(episodes or ROOT / "episodes") / f"{r.get('slug')}.json").read_text())
        except (OSError, ValueError):
            continue
        day = at.astimezone(ET).date()
        if kind_of(ep) and start <= day <= end:
            tests.append((at, vid, r, kind_of(ep)))
        elif not kind_of(ep) and not ep.get("lane") and start - dt.timedelta(days=base_days) <= day < start:
            normal.append((vid, at))
    rows = []
    for at, vid, r, kind in sorted(tests, key=lambda x: x[0]):
        seen = [(t, v[vid]) for t, v in snaps if vid in v]
        row = {"slug": r.get("slug"), "type": kind, "title": r.get("title"), "video": vid, "posted": at.isoformat(),
               "hours": round((now - at).total_seconds() / 3600, 1), "views": seen[-1][1] if seen else None,
               "read_at": seen[-1][0].isoformat() if seen else None, "age": None, "at_age": None, "normal": None, "times": None}
        for h in AGES:
            v = growth.views_at(snaps, vid, at, h)
            n = [x for x in (growth.views_at(snaps, k, p, h) for k, p in normal) if x is not None]
            if v is not None and len(n) >= 5:
                row.update(age=h, at_age=v, normal=_med(n), times=round(v / _med(n), 1) if _med(n) else None)
        rows.append(row)
    return rows


def published(lang):
    """{video: when it went public} from the read-backs (publish-verify.jsonl: only PUBLIC rows count)."""
    out, f = {}, ROOT / "content" / "learn" / "publish-verify.jsonl"
    for line in f.read_text().splitlines() if f.exists() else []:
        try:
            r = json.loads(line)
            if r.get("result") == "PUBLIC" and r.get("platform") == ("youtube-es" if lang == "es" else "youtube-en"):
                out[r["video"]] = dt.datetime.strptime(r["slot"], "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)
        except (ValueError, KeyError, TypeError):
            continue
    return out


def by_type(rows):
    """{type: {n, read, times, verdict}}: the median of `times` over the Shorts read at 24 h or later. Under 2 read = "too
    early"; both sides under FEW views = no comparison (25 against 12 is not a success); the words are a hint, never a
    verdict (2-3 videos per type)."""
    out = {}
    for k in dict.fromkeys(r["type"] for r in rows):
        mine = [r for r in rows if r["type"] == k]
        x = [r["times"] for r in mine if r["times"] is not None and r["age"] >= 24]
        m = round(statistics.median(x), 1) if x else None
        few = max([r["at_age"] for r in mine if r["age"]] + [r["normal"] for r in mine if r["age"]] or [0]) < FEW
        word = "too early" if len(x) < 2 else "too few views to compare" if few else "promising: worth more" if m >= 2 else "about normal" if m >= 0.7 else "weak so far"
        out[k] = {"n": len(mine), "read": len(x), "times": m, "verdict": word}
    return out


def page(data, now=None):
    """The owner's page: one card per test Short, a bar for its views against our normal Short at the same age."""
    from html import escape as e
    now = now or dt.datetime.now(ET)
    names = {"en": "English channel", "es": "Spanish channel"}
    out = []
    for lang, rows in data.items():
        out.append(f"<h2>{names[lang]}</h2>")
        if not rows:
            out.append("<p class=dim>No test video is public yet.</p>")
        kinds = by_type(rows)
        if kinds:
            out.append("<table><tr><th>Kind of video</th><th>Videos</th><th>Against our normal</th><th>So far</th></tr>" + "".join(
                f"<tr><td>{e(k.replace('-', ' '))}</td><td>{x['n']}</td><td>{str(x['times']) + '×' if x['times'] is not None else '–'}</td>"
                f"<td>{x['verdict']}</td></tr>" for k, x in kinds.items()) + "</table>")
        for r in reversed(rows):
            top = max(r["at_age"] or 0, r["normal"] or 0) or 1
            bars = "" if r["age"] is None else (
                f"<div class=bar><i style='width:{100 * r['at_age'] / top:.0f}%'></i><b>{r['at_age']:,} this video</b></div>"
                f"<div class='bar n'><i style='width:{100 * r['normal'] / top:.0f}%'></i><b>{r['normal']:,} our normal</b></div>"
                f"<p class=dim>Both {r['age']} hours after posting" + (f": {r['times']}× our normal" if r["times"] is not None else "") + "</p>")
            views = "views not read yet" if r["views"] is None else f"{r['views']:,} views"
            out.append(f"<article><span>{e(r['type'].replace('-', ' '))}</span><h3><a href='https://www.youtube.com/shorts/{e(r['video'])}'>"
                       f"{e(r['title'] or r['slug'])}</a></h3><p>{views} · posted {r['hours']:.0f} hours ago</p>{bars}</article>")
    return PAGE.replace("@@BODY@@", "\n".join(out)).replace("@@AT@@", now.strftime("%a %b %-d, %-I:%M %p ET"))


PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vice Replay test week</title><style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#0d0716;color:#f4eefc;font:16px/1.5 system-ui,sans-serif}
main{max-width:760px;margin:auto;padding:28px 18px 60px}h1{font-size:30px;line-height:1.15;margin:0 0 6px}h2{margin:36px 0 12px;font-size:21px}
h3{margin:4px 0;font-size:18px;overflow-wrap:anywhere}a{color:#00e5d2}.dim{color:#b9aecb;font-size:14px;margin:6px 0}
table{width:100%;border-collapse:collapse;margin:0 0 16px;font-size:15px}th,td{text-align:left;padding:8px 6px;border-bottom:1px solid #33254a;vertical-align:top}
article{background:#190f29;border:1px solid #33254a;border-radius:12px;padding:14px 16px;margin:0 0 12px}article p{margin:4px 0 10px}
article span{color:#ff7dbf;font-size:14px}.bar{position:relative;height:28px;background:#251739;border-radius:6px;margin:6px 0;overflow:hidden}
.bar i{position:absolute;inset:0 auto 0 0;background:#b3126a}.bar.n i{background:#0b6b66}.bar b{position:relative;padding:0 10px;line-height:28px;font-size:14px}
</style></head><body><main><h1>Test week: how the new kinds of video are doing</h1>
<p class="dim">Updated @@AT@@. Each video is compared with our own usual Shorts at the same age. 2 or 3 videos per kind give a hint, not a final answer.</p>
@@BODY@@
</main></body></html>
"""


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return
    c = cfg()
    print(f"Test week {c['from']} to {c['to']} ({'on' if c['on'] else 'off'}), max {c['per_day']} extra a day per channel")
    q = json.loads((ROOT / "content" / "learn" / "approved_queue.json").read_text())["items"]
    data = {lang: board(lang) for lang in ("en", "es")}
    for lang, rows in data.items():
        out = {r["slug"] for r in rows}
        for it in sorted((i for i in q if i.get(lang) and i["slug"] not in out and is_trial_slug(i["slug"])),
                         key=lambda i: dt.datetime.strptime(" ".join(i[lang]), "%Y-%m-%d %I:%M %p")):
            print(f"  {lang.upper()} booked {' '.join(it[lang])}: {it['slug']}")
        for r in rows:
            cmp_ = "too early to compare" if r["age"] is None else f"at {r['age']} h: {r['at_age']} vs our normal {r['normal']} = {r['times']}x"
            print(f"  {lang.upper()} {r['type']}: {r['slug']} {r['views']} views after {r['hours']} h; {cmp_}")
        for k, x in by_type(rows).items():
            print(f"  {lang.upper()} TYPE {k}: {x['n']} videos, {x['read']} read at 24 h+, {x['times']}x our normal: {x['verdict']}")
    if "--page" in argv:
        Path(argv[argv.index("--page") + 1]).write_text(page(data))
        print(f"page: {argv[argv.index('--page') + 1]}")


if __name__ == "__main__":
    os.chdir(ROOT)
    main()
