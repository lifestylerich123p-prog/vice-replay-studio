"""Every read-only step of the 1:05 PM report in one command (owner Dec 28: run on fewer credits, work better).

    python -m studio.dailyrun            # run today's steps, print the digest
    python -m studio.dailyrun --list     # today's steps, nothing runs
    python -m studio.dailyrun --show <step>   # the full output of one step of the last run today

docs/DAILY-REPORT.md stays the checklist; this runs its deterministic reads, side by side where they don't touch the same
files, and prints problems plus the key lines only. Each full output is kept in output/daily/<date>/ (not in git). A
step that crashes, times out or can't be read is printed as FAILED, never as "no problems". It posts nothing, fixes
nothing and publishes nothing: Instagram, fixes, mail, website changes and the owner message stay with the person or
session running the report.
"""
import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "daily"
PROBLEM = re.compile(r"🔴|🟡|\bNOT PUBLIC\b|\bPROBLEM|\bFAIL|\bERROR|\bBLOCKED\b|\bBELOW\b|\bMISSED\b|\bBAD VIDEO|"
                     r"\bAMBIGUOUS\b|\bREFUSED\b|\bPAUSED\b|\bREMINDER\b|\bUNVERIFIED\b|^OLD |^SOON |^REREAD|^STALE|^! |Traceback|"
                     r"slot gap|site-down")
CALM = re.compile(r"\b0 (problem|stale|ambiguous|found|fail|error)|\bno (problem|empty|gap|fail)|ambiguous[^:]*: 0\b", re.I)

# (step, module + arguments, key lines (regex or None; "only:" = no problem search), days it runs on: None = daily, else weekday numbers, Mon = 0)
YOUTUBE = [  # one after another: they share the YouTube allowance and content/learn/quota.json
    ("learn", ["studio.learn", "--mine"], r"views|saved|wrote", None),
    ("verify", ["studio.approvals", "verify"], r"^PUBLISHED|held private", None),
    ("calcheck", ["studio.calcheck", "--live"], r"only:^\s+- |calendar OK", None),
    ("affscan", ["studio.affscan", "--live"], r"found|scanned|: \d", None),
    ("doctor", ["studio.doctor"], None, None),
    ("targets-fetch", ["studio.targets", "fetch"], r".", None),
]
LOCAL = [  # after the YouTube steps, so they read today's numbers
    ("status", ["studio.status"], r"only:youtu\.?be|views\b.*\bh\b", None),
    ("openslots", ["studio.openslots"], r".", None),
    ("howto", ["studio.howto", "status"], r"reserve", None),
    ("howto-learn", ["studio.howto", "learn", "--save"], r"only:(?<!pre)(?<!un)\bverdict|above baseline|NON-PRELIMINARY", None),
    ("watchreadout", ["studio.watchreadout", "--save"], r"only:(?<!pre)(?<!un)\bverdict|above baseline|NON-PRELIMINARY", None),
    ("targets", ["studio.targets"], r"only:by area|MISS", None),
    ("targets-review", ["studio.targets", "review"], r"only:by area|MISS", (0, 2)),
    ("targets-set", ["studio.targets", "set"], r"set", (0,)),
    ("expreadout", ["studio.expreadout", "--save"], r"only:verdict|EVIDENCE|NON-PRELIMINARY|Analytics unavailable", (0, 3)),
    ("searchwins", ["studio.searchwins"], r"only:EN: |ES: |typed in", (0, 3)),
    ("trial", ["studio.trial"], r"only:TYPE|vs our normal", None),
    ("quota", ["studio.quota"], r"^YouTube quota", None),
]
LAST = [("guidelaunch", ["studio.guidelaunch", "--due"], r".", None)]  # reads the days webstats just stored
WEB = [  # website and money: no YouTube, own files
    ("sitecheck", ["studio.sitecheck", "--live"], r"problem", None),
    ("site-stale", ["studio.site_stale"], r"stale", None),
    ("pageweight", ["studio.pageweight"], r"LIMIT", None),
    ("webstats", ["studio.webstats"], r"^Website|^Previous|^Without|yesterday|today", None),
    ("funnel", ["studio.funnel"], r"^Funnel|^Money", None),
    ("revenue", ["studio.revenue", "report"], r"only:snapshot|imported|unavailable \(", None),
    ("affiliate", ["studio.affiliate", "status"], r"activation gate", None),
    ("credits", ["studio.credits", "show"], r"only:^Everygen", None),
    ("linkhealth", ["studio.linkhealth"], r"ACTION", (0,)),
    ("audio-lock", ["studio.audiosec", "audit-lock"], r"advisor|vulnerab", (0,)),
]


def todays(steps, day):
    return [s for s in steps if s[3] is None or day.weekday() in s[3]]


def pick(text, keep, most=7):
    """The lines worth reading: problems first, then the step's key lines, each once and shortened."""
    rows = [ln.rstrip() for ln in text.splitlines() if ln.strip() and not ln.startswith("GUARD")]
    only, keep = bool(keep and keep.startswith("only:")), (keep or "").removeprefix("only:")
    bad = [] if only else [ln for ln in rows if PROBLEM.search(ln) and ("🔴" in ln or not CALM.search(ln))]
    key = [ln for ln in rows if keep and re.search(keep, ln, re.I) and ln not in bad]
    lines = list(dict.fromkeys(bad))[:most]
    lines += list(dict.fromkeys(key))[:max(2, most - len(lines))]
    more = len(set(bad)) - most
    out = [ln.strip()[:230] for ln in lines]
    return out + ([f"... {more} more problem line(s)"] if more > 0 else [])


def one(step, folder, timeout=420, runner=subprocess.run):
    name, args, keep, _ = step
    t = time.time()
    try:
        r = runner([sys.executable, "-m", *args], cwd=ROOT, capture_output=True, text=True, timeout=timeout)
        code, text = r.returncode, (r.stdout or "") + (r.stderr or "")
    except subprocess.TimeoutExpired:
        code, text = None, f"no answer after {timeout} s"
    except Exception as e:  # noqa: BLE001 - a step that can't start is a failed step
        code, text = None, f"{type(e).__name__}: {e}"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.txt").write_text(text)
    crashed = code is None or "Traceback (most recent call last)" in text
    lines = [text.strip().splitlines()[-1][:230]] if crashed and text.strip() else pick(text, keep)
    if code and not lines and text.strip():  # it stopped with an error and nothing matched: show how it ended
        lines = [text.strip().splitlines()[-1][:230]]
    return {"step": name, "code": code, "crashed": crashed, "lines": lines, "s": round(time.time() - t)}


def run(day, do=one, folder=None):
    folder = folder or OUT / day.isoformat()

    def chain(steps):
        return [do(s, folder) for s in todays(steps, day)]
    with ThreadPoolExecutor(1) as pool:
        web = pool.submit(chain, WEB)
        rows = chain(YOUTUBE) + chain(LOCAL)
        rows += web.result() + chain(LAST)
    (folder / "steps.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    return rows


def digest(rows):
    out = []
    for r in rows:
        head = "FAILED" if r["crashed"] else ("ok" if r["code"] == 0 else f"look (exit {r['code']})")
        out.append(f"[{head}] {r['step']}" + (f" {r['s']}s" if r.get("s", 0) >= 15 else "") + ("" if r["lines"] else ": nothing to report"))
        out += [f"    {ln}" for ln in r["lines"]]
    failed = [r["step"] for r in rows if r["crashed"]]
    out.append(f"{len(rows)} steps, {len(failed)} failed" + (f" ({', '.join(failed)}): say unavailable, never 0" if failed else ""))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.dailyrun")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--show")
    a = ap.parse_args(argv)
    from .wakeup import ET
    day = dt.datetime.now(ET).date()
    if a.list:
        print("\n".join(f"{n}: python -m {' '.join(m)}" for n, m, *_ in todays(YOUTUBE + LOCAL + WEB + LAST, day)))
        return 0
    if a.show:
        f = OUT / day.isoformat() / f"{Path(a.show).name}.txt"
        print(f.read_text() if f.exists() else f"no output of {a.show} today")
        return 0 if f.exists() else 1
    rows = run(day)
    print(digest(rows))
    return 1 if any(r["crashed"] for r in rows) else 0


if __name__ == "__main__":
    raise SystemExit(main())
