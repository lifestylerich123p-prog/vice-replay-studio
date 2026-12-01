"""Dec 7 map release, unattended (owner Dec 1: "Schedule the map activation automatically for December 7, subject to
accessibility, mobile usability, factual accuracy, saved-progress compatibility, security, backup and regression checks.
If all mandatory checks pass, activate, publish and verify both language versions automatically. If anything materially
fails, keep the existing website live and report the blocker." docs/DEC7-RELEASE.md).

    python -m studio.mapv2_release precheck   # daily until Dec 7 (ops worker): every mandatory check on staging builds;
                                              # publishes nothing, changes nothing outside output/
    python -m studio.mapv2_release activate   # Dec 7 (ops worker): checks -> backup -> switch on (config/map-v2.json) ->
                                              # build -> release studio + site -> live check EN + ES; any failure before
                                              # the push keeps today's site, any failure after it restores today's site
    python -m studio.mapv2_release status

The switch is config/map-v2.json "enabled" (tools/site_guides.py reads it; VR_MAP_V2 in the environment still wins, for
tests and staging). Results: content/learn/map-v2-release.json; owner-facing lines: content/learn/ops-alerts.jsonl (the
1:05 PM report prints them through studio.status)."""
import datetime as dt
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
LEARN = ROOT / "content" / "learn"
CONFIG = ROOT / "config" / "map-v2.json"
STATE = LEARN / "map-v2-release.json"
ALERTS = LEARN / "ops-alerts.jsonl"
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
ET = ZoneInfo("America/New_York")
RELEASE_DATE = dt.date(2026, 12, 7)
DOMAIN = "https://vicereplay.com"
MAP_PAGES = {"en": "/guides/gta-6-map-leonida-places/", "es": "/es/guias/mapa-gta-6/"}
V2_MARKER = "vr-map-v2"            # the v2 script name appears on both map pages only when the switch is on
AXE_VERSION = "4.10.2"             # MPL-2.0; installed into output/node (git-ignored), never shipped
AXE_DIR = ROOT / "output" / "node"
AXE_JS = AXE_DIR / "node_modules" / "axe-core" / "axe.min.js"
BAD_IMPACTS = ("critical", "serious")
MAP_TESTS = ["tests/test_map_v2_unit.py", "tests/test_map_v2_build.py", "tests/test_map_v2_browser.py",
             "tests/test_map_directions.py", "tests/test_locintel.py"]
LIVE_WAIT_S = 900


def now():
    return dt.datetime.now(ET)


# ---------- switch + state ----------
def switch():
    try:
        return json.loads(CONFIG.read_text())
    except (OSError, ValueError):
        return {"enabled": False}


def set_switch(on, why):
    cfg = switch()
    cfg.update({"enabled": bool(on), "changed_at": now().isoformat(timespec="minutes"), "why": why})
    CONFIG.write_text(json.dumps(cfg, indent=1, ensure_ascii=False) + "\n")


def state():
    try:
        return json.loads(STATE.read_text())
    except (OSError, ValueError):
        return {"prechecks": [], "activation": None}


def save_state(s):
    s["prechecks"] = s.get("prechecks", [])[-20:]
    STATE.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n")


def alert(what, needs_owner):
    with ALERTS.open("a") as f:
        f.write(json.dumps({"at": now().isoformat(timespec="minutes"), "job": "map-v2", "what": what,
                            "needs_owner": bool(needs_owner)}, ensure_ascii=False) + "\n")


def _rel(p):
    try:
        return str(Path(p).relative_to(ROOT))
    except ValueError:
        return str(p)


def _run(cmd, cwd=ROOT, env=None, timeout=1800):
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, errors="replace", timeout=timeout)
        return r.returncode, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s: {' '.join(map(str, cmd))[:120]}"


# ---------- pure decision helpers (tested) ----------
def bad_skips(pytest_output):
    """Skipped tests that hide a mandatory check. Only the pre-merge baseline comparison may skip after the merge."""
    return [ln for ln in pytest_output.splitlines() if ln.startswith("SKIPPED") and "baseline" not in ln]


def axe_regressions(old, new, pair):
    """old/new: {url: {ok, violations: [{id, impact, nodes}]}} from tools/map_v2_axe.js; pair: {new_url: old_url or None}.
    A blocker = a scan that failed, a critical/serious rule on a new page that today's pages don't have, or more failing
    elements for a rule than the same page has today. Problems today's site already has are reported, not blocking."""
    def bad(r):
        return {v["id"]: v["nodes"] for v in r.get("violations", []) if v.get("impact") in BAD_IMPACTS}
    base_rules = set()
    for r in old.values():
        if not r.get("ok"):
            return [f"baseline scan failed: {r.get('error', '?')}"]
        base_rules |= set(bad(r))
    out = []
    for url, r in new.items():
        if not r.get("ok"):
            out.append(f"{url}: scan failed: {r.get('error', '?')}")
            continue
        was = bad(old.get(pair.get(url), {})) if pair.get(url) else {}
        for rule, n in bad(r).items():
            if rule not in base_rules:
                out.append(f"{url}: new {rule} ({n} element(s))")
            elif pair.get(url) and n > was.get(rule, 0):
                out.append(f"{url}: {rule} {was.get(rule, 0)} -> {n} element(s)")
    return out


def new_problems(on, off):
    return sorted(set(on) - set(off))


def script_hosts(html):
    import re
    return {m.group(1).lower() for m in re.finditer(r'<script[^>]+src="https?://([^/"]+)', html)}


def decide(checks):
    """checks: [{name, ok, detail}] -> (ok, failed names)."""
    failed = [c["name"] for c in checks if not c["ok"]]
    return not failed, failed


# ---------- staging builds + local server ----------
def build_copy(dst, flag):
    shutil.copytree(SITE, dst, ignore=shutil.ignore_patterns(".git"), symlinks=True)
    env = dict(os.environ, VICEREPLAY_SITE=str(dst), VR_MAP_V2=flag, PYTHONDONTWRITEBYTECODE="1")
    code, out = _run([sys.executable, "tools/site_guides.py"], env=env, timeout=1200)
    if code:
        raise RuntimeError(f"build VR_MAP_V2={flag} failed: {out[-600:]}")
    return dst


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def serve(directory):
    handler = lambda *a, **k: _Quiet(*a, directory=str(directory), **k)  # noqa: E731
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def category_pages(built):
    built = Path(built)
    return sorted("/" + str(p.parent.relative_to(built)) + "/" for p in
                  list(built.glob("map/*/index.html")) + list(built.glob("es/mapa/*/index.html")))


def ensure_axe():
    if AXE_JS.exists():
        return True, f"axe-core in {AXE_DIR.relative_to(ROOT)}"
    AXE_DIR.mkdir(parents=True, exist_ok=True)
    code, out = _run(["npm", "install", "--prefix", str(AXE_DIR), "--no-audit", "--no-fund", "--silent",
                      f"axe-core@{AXE_VERSION}"], timeout=300)
    return AXE_JS.exists(), ("installed axe-core " + AXE_VERSION) if AXE_JS.exists() else f"npm failed: {out[-300:]}"


# ---------- the mandatory checks ----------
def run_checks(work):
    """Every mandatory check; returns [{name, ok, detail}]. Builds staging copies under `work`; publishes nothing."""
    checks = []

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:600]})

    # regression: the full suite on this exact code (reuses a passing run from the last 36 h) + the map tests, no skips
    from studio import release
    ok, msg = release.tests(reuse=True)
    add("regression: full test suite", ok, msg.splitlines()[-1] if msg else "")
    code, out = _run([sys.executable, "-m", "pytest", "-q", "-rs", *MAP_TESTS], timeout=1800)
    skips = bad_skips(out)
    add("regression: map v2 + map data tests", code == 0 and not skips,
        (out.strip().splitlines() or ["?"])[-1] + (f"; hidden by skips: {skips[:2]}" if skips else ""))

    on, off = work / "on", work / "off"
    try:
        build_copy(on, "1")
        build_copy(off, "0")
        add("build: staging (on) + today's site (off)", True, f"{len(category_pages(on))} category pages")
    except Exception as e:  # noqa: BLE001
        add("build: staging (on) + today's site (off)", False, e)
        return checks
    cats = category_pages(on)
    add("build: EN + ES category pages", any(c.startswith("/map/") for c in cats) and any(c.startswith("/es/mapa/") for c in cats),
        ", ".join(cats))

    # factual accuracy: the site checker (cut claims, links, pairs, labels) finds nothing new on the v2 build
    from studio import sitecheck
    p_on = sitecheck.check_site(on)["problems"]
    p_off = sitecheck.check_site(off)["problems"]
    fresh = new_problems(p_on, p_off)
    add("factual accuracy: site check (cut claims, links, EN/ES pairs)", not fresh,
        ("new: " + "; ".join(fresh[:4])) if fresh else f"no new problems ({len(p_off)} already on today's site)")

    srv_on, base_on = serve(on)
    srv_off, base_off = serve(off)
    try:
        # mobile usability + saved progress: the browser checks (iPhone 13), incl. a backup from today's map imported in v2
        review = work / "review"
        code, out = _run(["node", "tools/map_v2_check.js", "--base", base_on, "--old", base_off, "--out", str(review)],
                         timeout=900)
        try:
            res = json.loads((review / "result.json").read_text())
        except (OSError, ValueError):
            res = {"ok": False, "checks": [{"name": "browser checks", "ok": False, "error": out[-400:]}]}
        by = {c["name"]: c for c in res.get("checks", [])}
        prog = by.get("backup-from-today-imports-into-v2", {"ok": False, "error": "check missing"})
        mob = [c for n, c in by.items() if n not in ("backup-from-today-imports-into-v2", "axe-core")]
        add("saved progress: a backup from today's map imports into v2", prog.get("ok"), prog.get("error") or "3/3 spots kept")
        add("mobile usability: popups, search, full screen, tap targets, crowded pins, copy link, no console errors",
            mob and all(c.get("ok") for c in mob),
            "; ".join(f"{c['name']}: {c.get('error', '')[:120]}" for c in mob if not c.get("ok")) or f"{len(mob)} checks OK")

        # accessibility: axe-core WCAG 2.1 A/AA on the map pages (EN + ES) and the category pages vs today's map pages
        ok, msg = ensure_axe()
        if not ok:
            add("accessibility: axe-core WCAG 2.1 A/AA", False, msg)
        else:
            old_urls = {lang: base_off + p for lang, p in MAP_PAGES.items()}
            new_urls = {base_on + p: old_urls[lang] for lang, p in MAP_PAGES.items()}
            new_urls.update({base_on + c: None for c in cats})
            res_old, res_new = work / "axe-old.json", work / "axe-new.json"
            c1, o1 = _run(["node", "tools/map_v2_axe.js", "--axe", str(AXE_JS), "--out", str(res_old), *old_urls.values()], timeout=600)
            c2, o2 = _run(["node", "tools/map_v2_axe.js", "--axe", str(AXE_JS), "--out", str(res_new), *new_urls], timeout=900)
            try:
                old, new = json.loads(res_old.read_text()), json.loads(res_new.read_text())
                regress = axe_regressions(old, new, new_urls)
                known = sorted({v["id"] for r in old.values() for v in r.get("violations", []) if v.get("impact") in BAD_IMPACTS})
                add("accessibility: axe-core WCAG 2.1 A/AA (no new critical/serious issue)", not regress,
                    ("; ".join(regress[:5])) if regress else
                    f"{len(new)} pages scanned; already on today's site (not blocking): {', '.join(known) or 'none'}")
            except (OSError, ValueError):
                add("accessibility: axe-core WCAG 2.1 A/AA", False, (o1 + o2)[-400:])
    finally:
        srv_on.shutdown()
        srv_off.shutdown()

    # security: no new third-party script hosts on map/category pages, privacy unit checks passed above, guard scan clean
    hosts_off = set().union(*[script_hosts((off / p.strip("/") / "index.html").read_text()) for p in MAP_PAGES.values()])
    hosts_on = set().union(*[script_hosts((on / p.strip("/") / "index.html").read_text()) for p in [*MAP_PAGES.values(), *cats]])
    extra = sorted(hosts_on - hosts_off)
    ok_guard, msg_guard = release.security(ROOT)
    add("security: no new script hosts + secrets scan", not extra and ok_guard,
        (f"new script hosts: {extra}; " if extra else "") + msg_guard)
    return checks


# ---------- backup + live checks ----------
def backup():
    """The site as it is live now: its pushed commit (git revert target) + a tar.gz of the checkout, read back."""
    code, head = _run(["git", "rev-parse", "HEAD"], cwd=SITE)
    _, remote = _run(["git", "ls-remote", "origin", "refs/heads/main"], cwd=SITE)   # the checkout has no origin/main ref
    remote = (remote.split() or [""])[0]
    if code or head.strip() != remote.strip():
        return False, f"site checkout not in sync with origin/main ({head.strip()[:10]} vs {remote.strip()[:10]})", {}
    dst = ROOT / "output" / "backups" / f"site-before-map-v2-{now():%Y%m%d-%H%M}.tar.gz"
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(dst, "w:gz") as t:
        t.add(SITE, arcname="vicereplay-site", filter=lambda ti: None if ".git" in ti.name.split("/") else ti)
    with tarfile.open(dst) as t:   # read it back
        names = [m.name for m in t.getmembers() if m.isfile()]
    n = len(names)
    ok = n > 100 and any(x.endswith("/index.html") for x in names)
    info = {"site_commit": head.strip(), "archive": str(dst.relative_to(ROOT)), "files": n}
    return ok, f"site commit {head.strip()[:10]} + {n} files in {info['archive']}", info


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "vicereplay-release-check", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status, r.read().decode("utf-8", "replace")


def live_state(cats):
    """{page: (ok, why)} for both map pages (v2 script present) and every category page (200)."""
    out = {}
    for lang, p in MAP_PAGES.items():
        try:
            code, html = fetch(f"{DOMAIN}{p}?v2check={int(time.time())}")
            out[p] = (code == 200 and V2_MARKER in html, f"{code}, v2 {'on' if V2_MARKER in html else 'off'}")
        except Exception as e:  # noqa: BLE001
            out[p] = (False, str(e)[:120])
    for c in cats:
        try:
            code, _ = fetch(f"{DOMAIN}{c}")
            out[c] = (code == 200, str(code))
        except Exception as e:  # noqa: BLE001
            out[c] = (False, str(e)[:120])
    return out


def wait_live(cats, want_on=True, wait=LIVE_WAIT_S):
    """Poll until the live site shows the wanted state (on: v2 on both map pages + every category page 200;
    off: both map pages 200 without v2) or `wait` seconds pass."""
    t0 = time.time()
    while True:
        st = live_state(cats if want_on else [])
        good = all(ok for ok, _ in st.values()) if want_on else all(why == "200, v2 off" for _, why in st.values())
        if good:
            return True, st
        if time.time() - t0 > wait:
            return False, st
        time.sleep(30)


def publish(why):
    """Rebuild the real site checkout from the switch, commit both repos, release studio then site."""
    steps = [([sys.executable, "tools/site_guides.py"], ROOT), (["git", "add", "-A"], SITE),
             (["git", "commit", "-q", "-m", f"Website: {why}"], SITE),
             (["git", "add", _rel(CONFIG), "content/learn", "database/vice.db"], ROOT),
             (["git", "commit", "-q", "-m", f"Map v2: {why}"], ROOT),
             ([sys.executable, "-m", "studio.release", "studio"], ROOT),
             ([sys.executable, "-m", "studio.release", "site"], ROOT)]
    for cmd, cwd in steps:
        code, out = _run(cmd, cwd=cwd, timeout=2400)
        if code and not (cmd[:2] == ["git", "commit"] and "nothing to commit" in out):
            return False, f"{' '.join(cmd[:4])}: {out.strip().splitlines()[-1] if out.strip() else code}"
    return True, "both repos released"


# ---------- commands ----------
def precheck():
    s = state()
    with tempfile.TemporaryDirectory(prefix="vr-map-v2-release-") as tmp:
        checks = run_checks(Path(tmp))
    ok, failed = decide(checks)
    s["prechecks"].append({"at": now().isoformat(timespec="minutes"), "ok": ok, "failed": failed, "checks": checks})
    save_state(s)
    for c in checks:
        print(f"[{'PASS' if c['ok'] else 'FAIL'}] {c['name']}: {c['detail']}")
    print("PRECHECK", "READY for Dec 7" if ok else f"BLOCKED: {', '.join(failed)}")
    if not ok:
        alert(f"Dec 7 map precheck blocked: {'; '.join(failed)} (details: content/learn/map-v2-release.json)",
              needs_owner=(RELEASE_DATE - now().date()).days <= 1)
    return 0 if ok else 1


def activate():
    s = state()
    today = now().date()
    if today < RELEASE_DATE:
        print(f"Not before {RELEASE_DATE} (feature freeze). Nothing changed.")
        return 2
    if switch().get("enabled"):
        ok, st = wait_live([], want_on=True, wait=60)
        print("Already on;", "live OK" if ok else f"live check: {st}")
        return 0 if ok else 1
    act = {"started": now().isoformat(timespec="minutes"), "result": None}
    s["activation"] = act
    code, out = _run(["git", "status", "--porcelain"], cwd=SITE)
    if code or out.strip():
        act.update(result="BLOCKED", why="site checkout has uncommitted files; today's site stays live")
    else:
        from studio import release
        release.sync(ROOT)
        release.sync(SITE)
        with tempfile.TemporaryDirectory(prefix="vr-map-v2-release-") as tmp:
            checks = run_checks(Path(tmp))
        ok, failed = decide(checks)
        act["checks"] = checks
        if not ok:
            act.update(result="BLOCKED", why="checks failed: " + "; ".join(failed))
        else:
            ok, msg, info = backup()
            act["backup"] = info or msg
            if not ok:
                act.update(result="BLOCKED", why="backup failed: " + msg)
            else:
                cats = category_pages_from_checks(checks)
                set_switch(True, "Dec 7 release: every mandatory check passed")
                save_state(s)
                ok, msg = publish("Dec 7 map release (verification labels, category pages, search, share links, mobile)")
                live_ok, st = wait_live(cats) if ok else (False, {})
                act["live"] = {k: v[1] for k, v in st.items()}
                if ok and live_ok:
                    _run([sys.executable, "tools/site_guides.py", "--ping"], timeout=300)
                    act.update(result="ACTIVATED", why=f"live on EN + ES ({len(cats)} category pages)")
                else:
                    act["failure"] = msg if not ok else "live check failed: " + json.dumps(act["live"])[:300]
                    set_switch(False, "rollback: " + act["failure"][:120])
                    save_state(s)
                    rok, rmsg = publish("restore the map as it was (Dec 7 release rolled back)")
                    back, _ = wait_live([], want_on=False, wait=LIVE_WAIT_S if rok else 60)   # a failed push = still old
                    act.update(result="ROLLED_BACK" if back else "ROLLBACK_FAILED",
                               why=act["failure"] + (" | restored, today's map is live" if back else f" | rollback: {rmsg}"))
    act["finished"] = now().isoformat(timespec="minutes")
    save_state(s)
    needs = act["result"] != "ACTIVATED"
    alert(f"Dec 7 map release {act['result']}: {act['why']}", needs_owner=needs)
    print(f"{act['result']}: {act['why']}")
    if act["result"] in ("BLOCKED", "ROLLED_BACK", "ROLLBACK_FAILED"):   # keep the record of what happened
        _run(["git", "add", _rel(CONFIG), "content/learn", "database/vice.db"])
        _run(["git", "commit", "-q", "-m", f"Map v2 release: {act['result']}"])
        _run([sys.executable, "-m", "studio.release", "studio"], timeout=2400)
    return 0 if act["result"] == "ACTIVATED" else 1


def category_pages_from_checks(checks):
    for c in checks:
        if c["name"] == "build: EN + ES category pages":
            return [x.strip() for x in c["detail"].split(",") if x.strip().startswith("/")]
    return []


def status_line():
    """One line for studio.status (the 1:05 PM report)."""
    s, cfg = state(), switch()
    act = s.get("activation") or {}
    if cfg.get("enabled") and act.get("result") == "ACTIVATED":
        return f"- Map v2: live since {act.get('finished', '?')}"
    last = (s.get("prechecks") or [None])[-1]
    pre = ("never run" if not last else
           f"last precheck {last['at']}: " + ("READY" if last["ok"] else "BLOCKED (" + ", ".join(last["failed"]) + ")"))
    if now().date() >= RELEASE_DATE:
        return (f"- ⚠️ Map v2: release due since {RELEASE_DATE} and not live ({act.get('result') or 'not run'}: "
                f"{str(act.get('why', ''))[:120]}); {pre}. Run python -m studio.mapv2_release activate")
    return f"- Map v2 (switches on automatically {RELEASE_DATE:%a %b %-d}): {pre}"


def main(argv=None):
    a = sys.argv[1:] if argv is None else argv
    cmd = a[0] if a else "status"
    if cmd == "precheck":
        return precheck()
    if cmd == "activate":
        return activate()
    print(status_line())
    return 0


if __name__ == "__main__":
    sys.exit(main())
