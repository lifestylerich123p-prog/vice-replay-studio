"""One pass / fail answer for a built website, before it is released (owner Dec 28: fewer credits, better work).

The browser checks already existed, a dozen tools with their own way of starting and long printouts. This runs them on a
local copy, two at a time, writes everything to files and prints one line per check, so a page can be fixed and re-checked
until it is green without reading logs.

    python -m studio.sitegate                          # /home/user/vicereplay-site: visitor functions, accessibility, look
    python -m studio.sitegate <built site> --all       # plus app, challenges, cheats, passport, quick jump, next guide
    python -m studio.sitegate --only a11y,look

Exit 0 = all passed, 1 = a check failed, 2 = a check did not run (never a pass). Nothing is published, counted as a visit or
changed on the site. The tests, `studio.sitecheck` and the release command still do their part.
"""
import argparse
import contextlib
import functools
import http.server
import json
import os
import shutil
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT.parent / "vicereplay-site"
OUT = ROOT / "output" / "sitegate"
BASELINE = ROOT / "docs" / "proposals" / "a11y-baseline-5d74563.json"  # the map pins' size, known since Dec 7

# name: (arguments after "node", how the answer is read); {site} = built folder, {url} = local address, {out} = files
CHECKS = {
    "functions": (["tools/functional_check.js", "--base", "{url}", "--out", "{out}"], "functional"),
    "a11y": (["tools/a11y_check.js", "--base", "{url}", "--out", "{out}", "--baseline", str(BASELINE)], "a11y"),
    "look": (["tools/skin_check.js", "{site}", "base"], "names"),
    "seen": (["tools/skin_check.js", "{site}", "visible"], "names"),
    "contrast": (["tools/skin_check.js", "{site}", "contrast"], "names"),
}
MORE = {
    "app": (["tools/app_check.js", "{site}"], "lines"),
    "challenges": (["tools/challenges_check.js", "{site}"], "names"),
    "cheats": (["tools/cheat_check.js", "{site}"], "names"),
    "passport": (["tools/passport_check.js", "{site}"], "names"),
    "jump": (["tools/quick_jump_check.js", "{site}"], "names"),
    "next": (["tools/guide_next_check.js", "{site}"], "names"),
}
LIMIT = 300


def read_answer(kind, stdout, code, out):
    """(state, [problems], note) from a tool's own answer; anything unreadable or empty is DID NOT RUN, never a pass."""
    try:
        if kind == "names":
            got = json.loads(stdout.strip().splitlines()[-1])
            bad = [f"{k}: {v}" for k, v in got.items() if v is not True]
            total = len(got)
        elif kind == "lines":
            rows = [json.loads(x) for x in stdout.splitlines() if x.startswith("{")]
            rows = [r for r in rows if "name" in r and "ok" in r]
            bad = [f"{r['name']}: {r.get('error', 'failed')}" for r in rows if r["ok"] is not True]
            total = len(rows)
        else:
            r = json.loads((out / "result.json").read_text())
            if kind == "a11y":
                if not r.get("ran"):
                    return "DID NOT RUN", [str(r.get("reason", ""))], ""
                bad, total = r["failing"] + r["problems"], r["count"]
            else:
                rows = r["checks"] if isinstance(r["checks"], list) else [{"name": k, **v} for k, v in r["checks"].items()]
                total = len(rows)
                bad = [str(p) for p in r["problems"]]
                if not r["ok"] and not bad:
                    bad = ["not ok, no reason given"]
    except (ValueError, IndexError, KeyError, OSError, AttributeError, TypeError):
        return "DID NOT RUN", [f"no readable answer (exit {code})"], ""
    if not total:
        return "DID NOT RUN", ["it checked nothing"], ""
    if not bad and code:
        return "DID NOT RUN", [f"it ended with exit {code} without naming a problem"], ""
    skipped = stdout.count("NOT VERIFIED")
    return ("FAIL" if bad else "PASS"), bad, f"{total} checked" + (f", {skipped} only checkable on the live site" if skipped else "")


@contextlib.contextmanager
def served(site):
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(site)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{srv.server_address[1]}"
    finally:
        srv.shutdown()
        srv.server_close()


def run_one(name, spec, site, url, out, env, limit=LIMIT):
    args, kind = spec
    mine = out / name
    mine.mkdir(parents=True, exist_ok=True)
    for old in ("result.json", "log.txt"):  # our own answer of an earlier run must not be read as today's
        (mine / old).unlink(missing_ok=True)
    cmd = ["node", *[a.format(site=site, url=url, out=mine) for a in args]]
    t = time.monotonic()
    try:
        p = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, encoding="utf-8", errors="replace", timeout=limit)
        text, code = p.stdout, p.returncode
        (mine / "log.txt").write_text(p.stdout + "\n--- errors ---\n" + p.stderr, encoding="utf-8")
        state, bad, note = read_answer(kind, text, code, mine)
    except subprocess.TimeoutExpired as e:
        part = [x.decode("utf-8", "replace") if isinstance(x, bytes) else x or "" for x in (e.stdout, e.stderr)]
        (mine / "log.txt").write_text(f"stopped after {limit} s\n" + "\n--- errors ---\n".join(part), encoding="utf-8")
        state, bad, note = "DID NOT RUN", [f"stopped after {limit} s"], ""
    except OSError as e:
        state, bad, note = "DID NOT RUN", [str(e)], ""
    return {"name": name, "state": state, "problems": bad, "note": note, "seconds": round(time.monotonic() - t)}


def show(r):
    head = f"{r['state']:11} {r['name']:10} {r['seconds']:3} s  {r['note']}".rstrip()
    lines = [f"            - {str(b)[:220]}" for b in r["problems"][:5]]
    if len(r["problems"]) > 5:
        lines.append(f"            - and {len(r['problems']) - 5} more")
    return "\n".join([head, *lines])


def code_of(results):
    states = {r["state"] for r in results}
    return 1 if "FAIL" in states else 2 if states != {"PASS"} else 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.sitegate")
    ap.add_argument("site", nargs="?", default=str(SITE))
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    known = {**CHECKS, **MORE}
    names = [n for n in a.only.split(",") if n] or list(known if a.all else CHECKS)
    if set(names) - set(known):
        ap.error(f"unknown check {sorted(set(names) - set(known))}; known: {', '.join(known)}")
    site, out = Path(a.site).resolve(), Path(a.out).resolve()
    if not (site / "index.html").is_file():
        print(f"DID NOT RUN: no built site in {site}")
        return 2
    env = dict(os.environ)
    if not env.get("NODE_PATH") and shutil.which("npm"):
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    with served(site) as url, ThreadPoolExecutor(2) as pool:  # two browsers at a time: more would distort the speed check
        results = list(pool.map(lambda n: run_one(n, known[n], site, url, out, env), names))
    print("\n".join(show(r) for r in results))
    code = code_of(results)
    print(f"{['ALL PASSED', 'FAILED', 'INCOMPLETE'][code]}: {sum(r['state'] == 'PASS' for r in results)} of {len(results)}; full output: {out}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
