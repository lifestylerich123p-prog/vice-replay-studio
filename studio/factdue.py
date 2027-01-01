"""Which Shorts need a fact re-check now (Jan 1). Read-only: it never stamps and never changes the gate.

The publishing gate holds a Short whose facts were last re-checked more than 2 days before its slot. The nightly prep
picked its list by reading the schedule, and on Dec 31 it left out two Shorts stamped on Dec 30 for a January 2 slot (one
language was already up; the other still waited). This prints the exact list with the gate's own rule.

    python -m studio.factdue            # slots from now to the end of the day after tomorrow
    python -m studio.factdue --days 3
"""
import argparse
import datetime as dt
import json
from pathlib import Path
from zoneinfo import ZoneInfo

from . import spend

ROOT = Path(__file__).resolve().parent.parent
ET = ZoneInfo("America/New_York")
WINDOW = 2  # days, the gate's number (studio/approvals.py condition 1); tests/test_factdue.py compares the two


def slot(pair):
    return dt.datetime.strptime(f"{pair[0]} {pair[1]}", "%Y-%m-%d %I:%M %p").replace(tzinfo=ET)


def due(items, stamps, now, days=2, uploaded=None):
    """[(slug, lang, slot, last check or None)] for every slot from `now` to the end of day today + `days` that isn't
    uploaded in that language and whose last re-check is missing, in the future or more than WINDOW days older."""
    uploaded = uploaded or spend._registered
    last, out = now.date() + dt.timedelta(days=days), []
    for it in items:
        for lang, platform in (("en", "youtube-en"), ("es", "youtube-es")):
            if not it.get(lang):
                continue
            at = slot(it[lang])
            if at < now or at.date() > last or uploaded(it, platform):
                continue
            fc = (stamps.get(it["slug"]) or {}).get("date")
            day = dt.date.fromisoformat(fc) if fc else None
            if day is None or day > now.date() or (at.date() - day).days > WINDOW:
                out.append((it["slug"], lang, at, fc))
    return sorted(out, key=lambda r: (r[2], r[0], r[1]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=2)
    a = ap.parse_args(argv)
    learn = ROOT / "content" / "learn"
    rows = due(json.loads((learn / "approved_queue.json").read_text())["items"],
               json.loads((learn / "factchecks.json").read_text()), dt.datetime.now(ET), a.days)
    for slug, lang, at, fc in rows:
        print(f"RE-CHECK {slug}  {lang.upper()} {at:%b %-d %-I:%M %p} ET  last check: {fc or 'never'}")
    print(f"{len({r[0] for r in rows})} Short(s) to re-check before the upload run" if rows else
          "Nothing to re-check: every waiting slot has a check within 2 days")


if __name__ == "__main__":
    main()
