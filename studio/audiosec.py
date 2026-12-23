"""Package security for the local audio-review tools (owner Dec 7 executive handoff review, section 4).

The audio director's heavy models run in an isolated venv outside the repo (studio.audiodirector VENV). This module
keeps that venv honest without touching production rendering:

    python -m studio.audiosec lock      # exact versions + PyPI sha256 for every package, model-file hashes
                                        #   -> config/audio-venv.lock (pip --require-hashes) + config/audio-models.lock.json
    python -m studio.audiosec verify    # installed versions and model files still match the lock (exit 1 on drift)
    python -m studio.audiosec audit     # pip-audit of the venv (needs pip-audit in PIP_AUDIT_VENV); accepted risks
                                        #   come from config/audio-director.json security.accepted_risks
    python -m studio.audiosec offline   # load all three models + review one clip with HF_HUB_OFFLINE=1 and a dead
                                        #   proxy: proves no network is needed once the cache is warm
    python -m studio.audiosec clean     # delete regenerable temporary audio (output/audiolab/_work); never a set
                                        #   folder that holds key.json / review.json (the blind-test evidence)
    python -m studio.audiosec audit-lock [--lock requirements-lock.txt]
                                        # Dec 23: every name==version pin of requirements-lock.txt (the set the
                                        #   backup publisher installs next to its keys) and config/audio-venv.lock
                                        #   against PyPI's advisory list (pypi.org/pypi/<name>/<version>/json
                                        #   'vulnerabilities'; no venv, no pip-audit needed) ->
                                        #   content/learn/dependency-advisories.json. Accepted risks:
                                        #   config/dependency-risks.json ("<pkg>==<ver>:<id>" + reason + recheck_by;
                                        #   past recheck_by = unaccepted). Exit 0 clean, 1 an unaccepted advisory,
                                        #   2 some package could not be checked (listed 'unavailable', never clean).
                                        #   Report-only: it never upgrades a package or edits a requirements file.

Results go to content/learn/audio-security.json. Rebuild the venv exactly:
    python -m venv <dir> && <dir>/bin/pip install --require-hashes --no-deps -r config/audio-venv.lock
Report-only: nothing here changes the publishing gate, and the audio approval type stays inactive.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
VENV_DIR = Path.home() / ".cache" / "vice-replay" / "venvs" / "audio"
PY = VENV_DIR / "bin" / "python"
PIP_AUDIT_VENV = Path(os.environ.get("PIP_AUDIT_VENV", Path.home() / ".cache" / "vice-replay" / "venvs" / "pipaudit"))
LOCK = ROOT / "config" / "audio-venv.lock"
MODELS_LOCK = ROOT / "config" / "audio-models.lock.json"
REPORT = ROOT / "content" / "learn" / "audio-security.json"
# Dec 23: advisory check of the hash-locked sets (audit-lock). REQ_LOCK is what publish-fallback, the rehearsal and CI
# install (pip --require-hashes); LOCK (above) is the audio-review venv. No other lock file is invented here.
REQ_LOCK = ROOT / "requirements-lock.txt"
KNOWN_LOCKS = (REQ_LOCK, LOCK)
RISKS = ROOT / "config" / "dependency-risks.json"
ADVISORIES = ROOT / "content" / "learn" / "dependency-advisories.json"
ET = ZoneInfo("America/New_York")
ADVISORY_MAX_AGE_DAYS = 8
LAB = ROOT / "output" / "audiolab"
HF = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
# the model files the reviewer actually loads (studio/audiodirector.review)
MODEL_FILES = {
    "resemblyzer": "site-packages/resemblyzer/pretrained.pt",
    "audiobox-aesthetics": "hf:models--facebook--audiobox-aesthetics/model.safetensors",
    "faster-whisper-small": "hf:models--Systran--faster-whisper-small/model.bin",
}


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def norm(name):
    return name.lower().replace("_", "-").replace(".", "-")


def parse_freeze(text):
    """'pkg==1.2' lines -> {normalized name: (name, version)}; editable/URL installs are refused (can't be pinned)."""
    out = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "==" not in line or "@" in line:
            raise ValueError(f"not a plain pinned requirement: {line}")
        name, ver = line.split("==", 1)
        out[norm(name)] = (name, ver)
    return out


def parse_lock(text):
    """config/audio-venv.lock -> {normalized name: (version, [sha256...])}."""
    out, cur = {}, None
    for line in text.splitlines():
        s = line.strip().rstrip("\\").strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("--hash=sha256:"):
            out[cur][1].append(s.split(":", 1)[1])
            continue
        name, ver = s.split("==", 1)
        cur = norm(name)
        out[cur] = (ver.strip(), [])
    return out


def drift(installed, lock):
    """Differences between parse_freeze() and parse_lock() results."""
    problems = []
    for k, (name, ver) in sorted(installed.items()):
        if k not in lock:
            problems.append(f"{name}=={ver} installed but not in the lock")
        elif lock[k][0] != ver:
            problems.append(f"{name}: installed {ver}, lock {lock[k][0]}")
    for k in sorted(set(lock) - set(installed)):
        problems.append(f"{k}=={lock[k][0]} in the lock but not installed")
    return problems


def freeze():
    return subprocess.run([str(PY), "-m", "pip", "freeze", "--all"], capture_output=True, text=True, check=True).stdout


def site_packages():
    return Path(subprocess.run([str(PY), "-c", "import site;print(site.getsitepackages()[0])"],
                               capture_output=True, text=True, check=True).stdout.strip())


def model_path(spec):
    if spec.startswith("site-packages/"):
        return site_packages() / spec.split("/", 1)[1]
    repo, fname = spec[3:].split("/", 1)
    snaps = sorted((HF / repo / "snapshots").glob(f"*/{fname}"))
    return snaps[-1] if snaps else None


def pypi_hashes(name, ver):
    with urllib.request.urlopen(f"https://pypi.org/pypi/{name}/{ver}/json", timeout=30) as r:
        data = json.load(r)
    return sorted({u["digests"]["sha256"] for u in data.get("urls", [])})


def lock():
    pkgs = parse_freeze(freeze())
    lines = ["# Audio-review venv, exact versions + PyPI sha256 (python -m studio.audiosec lock). Rebuild:",
             "#   pip install --require-hashes --no-deps -r config/audio-venv.lock",
             f"# python {subprocess.run([str(PY), '-V'], capture_output=True, text=True).stdout.strip()}"
             f", {len(pkgs)} packages, locked {time.strftime('%Y-%m-%d')}"]
    missing = []
    for k in sorted(pkgs):
        name, ver = pkgs[k]
        try:
            hs = pypi_hashes(name, ver)
        except Exception as e:  # noqa: BLE001 - record and keep going; verify still checks versions
            hs, _ = [], missing.append(f"{name}=={ver}: {type(e).__name__}")
        lines.append(f"{name}=={ver}" + "".join(f" \\\n    --hash=sha256:{h}" for h in hs))
    LOCK.write_text("\n".join(lines) + "\n")
    models = {}
    for key, spec in MODEL_FILES.items():
        p = model_path(spec)
        models[key] = {"spec": spec, "revision": p.parent.name if p and spec.startswith("hf:") else None,
                       "sha256": sha256(p) if p and p.exists() else None, "bytes": p.stat().st_size if p else None}
    MODELS_LOCK.write_text(json.dumps({"_note": "model files the audio reviewer loads; studio.audiosec verify checks "
                                       "them", "locked": time.strftime("%Y-%m-%d"), "models": models}, indent=1) + "\n")
    print(f"locked {len(pkgs)} packages -> {LOCK.relative_to(ROOT)}; {len(models)} model files -> "
          f"{MODELS_LOCK.relative_to(ROOT)}" + (f"; no PyPI hashes for {missing}" if missing else ""))
    return {"packages": len(pkgs), "no_hashes": missing}


def verify():
    problems = drift(parse_freeze(freeze()), parse_lock(LOCK.read_text()))
    for key, m in json.loads(MODELS_LOCK.read_text())["models"].items():
        p = model_path(m["spec"])
        if not p or not p.exists():
            problems.append(f"model {key}: file missing ({m['spec']})")
        elif sha256(p) != m["sha256"]:
            problems.append(f"model {key}: sha256 changed")
    print("audio venv matches the lock" if not problems else "DRIFT:\n  " + "\n  ".join(problems))
    return problems


def audit():
    pa = PIP_AUDIT_VENV / "bin" / "pip-audit"
    if not pa.exists():
        raise SystemExit(f"pip-audit not found at {pa}: python -m venv {PIP_AUDIT_VENV} && "
                         f"{PIP_AUDIT_VENV}/bin/pip install pip-audit (kept outside the audited venv)")
    env = dict(os.environ, PIPAPI_PYTHON_LOCATION=str(PY))
    r = subprocess.run([str(pa), "--progress-spinner", "off", "-f", "json"], capture_output=True, text=True, env=env)
    data = json.loads(r.stdout or "{}")
    accepted = json.loads((ROOT / "config" / "audio-director.json").read_text()).get("security", {}).get(
        "accepted_risks", {})
    found, open_ = [], []
    for d in data.get("dependencies", []):
        for v in d.get("vulns", []):
            item = {"package": d["name"], "version": d["version"], "id": v["id"], "fix": v.get("fix_versions")}
            found.append(item)
            if v["id"] not in accepted:
                open_.append(item)
    out = {"packages": len(data.get("dependencies", [])), "vulnerabilities": found,
           "unaccepted": open_, "tool": "pip-audit (PyPI advisory service)"}
    print(f"pip-audit: {out['packages']} packages, {len(found)} advisories, {len(open_)} not covered by an accepted "
          "risk" + "".join(f"\n  {i['package']} {i['version']} {i['id']} fix {i['fix']}" for i in open_))
    return out


# ---- audit-lock (Dec 23): PyPI advisories for every pin of the hash-locked sets, no venv needed -------------------

def parse_pins(text):
    """A pip requirements/lock file -> (pins, unpinned).

    pins: [(name, version)] for every 'name==version' requirement (extras and environment markers stripped, backslash
    continuations and --hash options joined to their requirement, comments and option lines skipped); unpinned: the
    requirement lines that are not an exact '==' pin (ranges, URLs, '===', editable): they can't be looked up, so
    the caller lists them as unavailable, never as clean."""
    logical, buf = [], ""
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.endswith("\\"):
            buf += line[:-1] + " "
            continue
        logical.append(buf + line)
        buf = ""
    if buf.strip():
        logical.append(buf)
    pins, unpinned, seen = [], [], set()
    for line in logical:
        s = re.split(r"\s#", line, maxsplit=1)[0].strip() if not line.lstrip().startswith("#") else ""
        if not s or s.startswith("-"):  # comments, blank, --hash on its own, -r/-c/--index-url/-e options
            if s.startswith(("-e", "--editable")):
                unpinned.append(s)
            continue
        req = re.split(r";|\s--", s, maxsplit=1)[0].strip()  # drop environment markers and per-line options
        if "==" not in req or "===" in req or "@" in req or any(op in req for op in ("<", ">", "!=", "~=", ",")):
            unpinned.append(req)
            continue
        name, ver = (x.strip() for x in req.split("==", 1))
        name = name.split("[", 1)[0].strip()
        if not name or not ver or " " in ver:
            unpinned.append(req)
            continue
        if (norm(name), ver) not in seen:
            seen.add((norm(name), ver))
            pins.append((name, ver))
    return pins, unpinned


class Unavailable(Exception):
    """PyPI gave no usable answer for one pin (network, HTTP error, bad JSON): the pin stays unchecked."""


def fetch_pypi_vulns(name, ver, timeout=20, tries=3, pause=1.5, opener=None):
    """PyPI's advisory list for one exact release: GET https://pypi.org/pypi/<name>/<ver>/json -> 'vulnerabilities'.
    A small retry on network/5xx errors; a 404 (no such release) is not retried. Raises Unavailable, never returns
    an empty list for an answer it didn't get."""
    url = f"https://pypi.org/pypi/{urllib.parse.quote(name)}/{urllib.parse.quote(ver)}/json"
    opener = opener or urllib.request.urlopen
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "lock-audit"})
            with opener(req, timeout=timeout) as r:
                data = json.load(r)
            vulns = data.get("vulnerabilities")
            if not isinstance(vulns, list):
                raise Unavailable("answer has no 'vulnerabilities' list")
            return vulns
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code}"
            if 400 <= e.code < 500 and e.code != 429:  # 404 = no such release: asking again won't help
                break
        except Unavailable:
            raise
        except Exception as e:  # noqa: BLE001 - URLError, timeout, bad JSON: retry, then report unavailable
            last = type(e).__name__
        if attempt + 1 < tries:
            time.sleep(pause * (attempt + 1))
    raise Unavailable(last or "no answer")


def load_risks(path=None):
    """config/dependency-risks.json 'accepted' -> {key: entry}; a missing or unreadable file accepts nothing."""
    try:
        data = json.loads(Path(path or RISKS).read_text())
        acc = data.get("accepted") or {}
        return acc if isinstance(acc, dict) else {}
    except (OSError, ValueError):
        return {}


def acceptance(pkg, ver, ids, risks, today):
    """(status, key, entry) for one advisory: 'accepted' when a '<pkg>==<ver>:<id>' key (the advisory's id or any
    alias, package name normalized) has a reason and a recheck_by on or after today; 'expired' when the only match is
    past recheck_by or malformed (counts as unaccepted); 'unaccepted' when nothing matches."""
    want = {f"{norm(pkg)}=={ver}:{i}".lower() for i in ids if i}
    best = ("unaccepted", None, None)
    for key, entry in (risks or {}).items():
        k = str(key).strip()
        if ":" not in k or "==" not in k:
            continue
        kp, kid = k.rsplit(":", 1)
        kn, kv = kp.split("==", 1)
        if f"{norm(kn.strip())}=={kv.strip()}:{kid.strip()}".lower() not in want:
            continue
        entry = entry if isinstance(entry, dict) else {}
        try:
            until = dt.date.fromisoformat(str(entry.get("recheck_by", "")))
        except ValueError:
            until = None
        if str(entry.get("reason") or "").strip() and until and until >= today:
            return "accepted", key, entry
        best = ("expired", key, entry)
    return best


def _advisory(v):
    """The fields we keep from one PyPI 'vulnerabilities' entry (the long 'details' text shortened to one line)."""
    text = v.get("summary") or next((ln.strip() for ln in (v.get("details") or "").splitlines()
                                     if ln.strip() and not ln.lstrip().startswith("#")), "")
    return {"id": v.get("id"), "aliases": sorted(v.get("aliases") or []), "fixed_in": v.get("fixed_in") or [],
            "withdrawn": v.get("withdrawn"), "summary": text[:200] or None, "link": v.get("link"),
            "source": v.get("source")}


def audit_locks(locks=None, fetch=None, risks=None, now=None, workers=8):
    """Check every pin of each lock file against PyPI's advisory list. Pure apart from `fetch` (injectable: tests
    pass a fixture). Returns the report written to content/learn/dependency-advisories.json."""
    fetch = fetch or fetch_pypi_vulns
    now = now or dt.datetime.now(ET)
    today = now.astimezone(ET).date()
    risks = load_risks() if risks is None else risks
    locks = [Path(p) for p in (locks or KNOWN_LOCKS)]
    per_lock, wanted = {}, {}
    for p in locks:
        rel = str(p.relative_to(ROOT)) if p.is_absolute() and p.is_relative_to(ROOT) else str(p)
        try:
            pins, unpinned = parse_pins(p.read_text())
        except OSError as e:
            per_lock[rel] = {"packages": 0, "error": f"{type(e).__name__}: lock not readable"}
            continue
        per_lock[rel] = {"packages": len(pins), "unpinned": unpinned}
        for name, ver in pins:
            wanted.setdefault((norm(name), ver), {"name": name, "version": ver, "locks": []})["locks"].append(rel)

    def one(key):
        item = wanted[key]
        try:
            return key, fetch(item["name"], item["version"]), None
        except Exception as e:  # noqa: BLE001 - any failure leaves the pin unchecked, never clean
            return key, None, str(e) or type(e).__name__

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        answers = list(ex.map(one, sorted(wanted)))
    packages, findings, unavailable = {}, [], []
    for key, vulns, err in answers:
        item = wanted[key]
        label = f"{item['name']}=={item['version']}"
        if vulns is None:
            unavailable.append({"package": item["name"], "version": item["version"], "locks": item["locks"],
                                "error": err})
            packages[label] = {"locks": item["locks"], "status": "unavailable", "error": err}
            continue
        advs = []
        for v in vulns:
            a = _advisory(v if isinstance(v, dict) else {})
            if a["withdrawn"]:
                a["status"] = "withdrawn"
            else:
                status, akey, entry = acceptance(item["name"], item["version"], [a["id"], *a["aliases"]], risks, today)
                a["status"] = status
                if akey:
                    a["acceptance"] = {"key": akey, "reason": (entry or {}).get("reason"),
                                       "recheck_by": (entry or {}).get("recheck_by")}
            advs.append(a)
            findings.append({"package": item["name"], "version": item["version"], "locks": item["locks"], **a})
        live = [a for a in advs if a["status"] != "withdrawn"]
        status = ("clean" if not live else "accepted-risk" if all(a["status"] == "accepted" for a in live)
                  else "unaccepted")
        packages[label] = {"locks": item["locks"], "status": status, "advisories": advs}
    for rel, info in per_lock.items():
        names = [k for k, v in wanted.items() if rel in v["locks"]]
        labels = [f"{wanted[k]['name']}=={wanted[k]['version']}" for k in names]
        info["checked"] = sum(packages[x]["status"] != "unavailable" for x in labels)
        info["unavailable"] = sum(packages[x]["status"] == "unavailable" for x in labels) + len(info.get("unpinned",
                                                                                                         []))
        info["advisories"] = sum(len([a for a in packages[x].get("advisories", []) if a["status"] != "withdrawn"])
                                 for x in labels)
    for rel, info in per_lock.items():
        if info.get("error"):  # a lock we couldn't read was not checked at all: never clean
            info["unavailable"] = 1
            unavailable.append({"package": f"(whole lock file {rel})", "version": None, "locks": [rel],
                                "error": info["error"]})
        for req in info.get("unpinned", []):
            unavailable.append({"package": req, "version": None, "locks": [rel], "error": "not an exact == pin"})
    unaccepted = [f for f in findings if f["status"] in ("unaccepted", "expired")]
    summary = {"packages": len(wanted), "checked": sum(p["status"] != "unavailable" for p in packages.values()),
               "unavailable": len(unavailable), "advisories": sum(f["status"] != "withdrawn" for f in findings),
               "withdrawn_ignored": sum(f["status"] == "withdrawn" for f in findings),
               "accepted": sum(f["status"] == "accepted" for f in findings),
               "expired_acceptances": sum(f["status"] == "expired" for f in findings),
               "unaccepted": len(unaccepted),
               "severity": "not provided by the PyPI JSON API (see each advisory's link)"}
    return {"_note": "Advisory check of the hash-locked dependency sets (python -m studio.audiosec audit-lock): every "
                     "name==version pin looked up at pypi.org/pypi/<name>/<version>/json 'vulnerabilities' (the "
                     "OSV/PyPA advisory data pip-audit also uses). Withdrawn advisories are ignored; accepted risks "
                     "come from config/dependency-risks.json (past recheck_by = unaccepted); a package PyPI did not "
                     "answer for is 'unavailable', never clean. Report-only: nothing is upgraded or edited.",
            "checked_at": now.astimezone(ET).isoformat(timespec="seconds"),
            "source": "PyPI JSON API (pypi.org/pypi/<name>/<version>/json)",
            "ok": not unaccepted and not unavailable, "summary": summary, "locks": per_lock,
            "unaccepted": [{k: f.get(k) for k in ("package", "version", "locks", "id", "aliases", "fixed_in",
                                                    "status", "summary", "link")} for f in unaccepted],
            "unavailable": unavailable, "packages": packages}


def audit_lock_exit(report):
    """0 = every pin checked, no unaccepted advisory; 1 = an unaccepted (or expired) advisory; 2 = nothing unaccepted
    among what was checked, but some pin could not be checked."""
    return 1 if report["unaccepted"] else 2 if report["unavailable"] else 0


def print_lock_report(report):
    s = report["summary"]
    print(f"audit-lock: {s['packages']} pins in {len(report['locks'])} lock file(s), {s['checked']} checked, "
          f"{s['unavailable']} unavailable; {s['advisories']} advisories ({s['accepted']} accepted, "
          f"{s['unaccepted']} unaccepted incl. {s['expired_acceptances']} expired acceptance(s)), "
          f"{s['withdrawn_ignored']} withdrawn ignored")
    for f in report["unaccepted"]:
        print(f"  UNACCEPTED {f['package']} {f['version']} {f['id']} ({', '.join(f['aliases']) or 'no aliases'}) "
              f"fixed in {', '.join(f['fixed_in']) or 'no fixed version listed'} [{', '.join(f['locks'])}]")
    for u in report["unavailable"]:
        print(f"  UNAVAILABLE {u['package']} {u['version'] or ''} ({u['error']}) [{', '.join(u['locks'])}]")


def advisory_line(path=None, risks_path=None, now=None, max_age_days=ADVISORY_MAX_AGE_DAYS, required_locks=None):
    """(level, line) for studio.doctor: reads content/learn/dependency-advisories.json and config/dependency-risks.json
    only (no network). Acceptances are re-judged with today's date, so one that ran past recheck_by after the last
    run warns too. Warns when the file is missing/unreadable, older than max_age_days, lists an unaccepted advisory or
    an unchecked package. Never raises, never green for data it couldn't read."""
    fix = "python -m studio.audiosec audit-lock"
    try:
        p = Path(path or ADVISORIES)
        if not p.exists():
            return "warn", f"Dependency advisories: {p.name} missing (lock files never checked): {fix}"
        rep = json.loads(p.read_text())
        now = now or dt.datetime.now(ET)
        at = dt.datetime.fromisoformat(rep["checked_at"])
        at = at if at.tzinfo else at.replace(tzinfo=ET)
        age = (now - at).total_seconds() / 86400
        risks = load_risks(risks_path)
        today = now.astimezone(ET).date()
        open_ = []
        for label, pkg in (rep.get("packages") or {}).items():
            name, ver = label.split("==", 1)
            for a in pkg.get("advisories") or []:
                if a.get("withdrawn") or a.get("status") == "withdrawn":
                    continue
                if acceptance(name, ver, [a.get("id"), *(a.get("aliases") or [])], risks, today)[0] != "accepted":
                    fixed = ', '.join(a.get('fixed_in') or [])
                    open_.append(f"{name} {ver} {a.get('id')} ({'fixed in ' + fixed if fixed else 'no fixed release yet'})")
        unavailable = len(rep.get("unavailable") or [])
        problems = []
        covered = set(rep.get("locks") or {})
        missing = []
        if required_locks is None:  # the canonical report must cover every known lock; a test report names its own
            required_locks = KNOWN_LOCKS if path is None else ()
        for lk in required_locks:  # review Dec 23: a run with --lock X must never read as the full check
            try:
                rel = str(Path(lk).relative_to(ROOT))
            except ValueError:
                rel = str(lk)
            if rel not in covered:
                missing.append(rel)
        if missing:
            problems.append("partial run: " + ", ".join(missing) + " not checked")
        if age > max_age_days:
            problems.append(f"STALE ({age:.0f} days old, max {max_age_days})")
        if open_:
            problems.append(f"{len(open_)} unaccepted advisor{'y' if len(open_) == 1 else 'ies'}: "
                            + "; ".join(open_[:3]) + (" ..." if len(open_) > 3 else ""))
        if unavailable:
            problems.append(f"{unavailable} package(s) not checked (unavailable)")
        s = rep.get("summary") or {}
        if problems:
            return "warn", (f"Dependency advisories ({at.date().isoformat()}): " + ", ".join(problems)
                            + f": upgrade in requirements.txt + regenerate the lock, or record an accepted risk in "
                              f"config/dependency-risks.json; then {fix}")
        return "ok", (f"Dependency advisories ({at.date().isoformat()}): {s.get('checked', '?')} pinned packages "
                      f"checked, 0 unaccepted ({s.get('accepted', 0)} accepted risk(s))")
    except Exception as e:  # noqa: BLE001 - the health check must not crash
        return "warn", f"Dependency advisories: report unreadable ({type(e).__name__}): {fix}"


def audit_lock(locks=None):
    report = audit_locks(locks)
    ADVISORIES.parent.mkdir(parents=True, exist_ok=True)
    ADVISORIES.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    print_lock_report(report)
    print(f"-> {ADVISORIES.relative_to(ROOT)}")
    return report


OFFLINE_PROBE = r"""
import json, sys, time, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, %(root)r)
from studio import audiodirector as a
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder
from audiobox_aesthetics.infer import initialize_predictor
t = time.time()
w = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4)
enc = VoiceEncoder("cpu", verbose=False)
aes = initialize_predictor()
inp = json.loads((a.LAB / %(set)r / "inputs.json").read_text())
c = inp["clips"][0]
x = a.decode(a.ROOT / c["path"])
r = {"speech": a.speech_measures(x, c["segments"], c["lang"], w)["heard_words"],
     "speaker": bool(a.speaker_measures(x, c["segments"], c["reference_voice"], enc)),
     "aesthetics": a.aesthetics(x, aes)["whole"]}
print(json.dumps({"clip": c["id"], "ok": True, "seconds": round(time.time() - t, 1), **r}))
"""


def offline(set_name="holdout2"):
    """Run the reviewer's three models on one clip with every network path closed."""
    dead = "http://127.0.0.1:9"
    env = dict(os.environ, HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_DATASETS_OFFLINE="1",
               HTTPS_PROXY=dead, HTTP_PROXY=dead, ALL_PROXY=dead, https_proxy=dead, http_proxy=dead,
               all_proxy=dead, NO_PROXY="", no_proxy="")
    r = subprocess.run([str(PY), "-W", "ignore", "-c", OFFLINE_PROBE % {"root": str(ROOT), "set": set_name}],
                       capture_output=True, text=True, env=env, timeout=900)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    ok = r.returncode == 0 and last.startswith("{")
    out = json.loads(last) if ok else {"ok": False, "error": (r.stderr.strip().splitlines() or ["?"])[-1][:300]}
    out["env"] = "HF_HUB_OFFLINE=1, TRANSFORMERS_OFFLINE=1, all proxies -> 127.0.0.1:9 (closed)"
    print("offline run:", "PASS" if ok else "FAIL", json.dumps(out)[:400])
    return out


def clean(dry=False):
    """Remove regenerable intermediates only; refuse anything that looks like blind-test evidence."""
    removed, freed = [], 0
    for p in [LAB / "_work"]:
        if not p.exists():
            continue
        if any(p.rglob("key.json")) or any(p.rglob("review.json")):
            raise SystemExit(f"refusing to clean {p}: it holds blind-test evidence")
        size = sum(f.stat().st_size for f in p.rglob("*") if f.is_file())
        if not dry:
            shutil.rmtree(p)
        removed.append(str(p.relative_to(ROOT)))
        freed += size
    print(("would remove" if dry else "removed"), removed or "nothing", f"({freed / 1e6:.0f} MB)")
    return {"removed": removed, "freed_mb": round(freed / 1e6, 1)}


def save(section, result):
    data = json.loads(REPORT.read_text()) if REPORT.exists() else {
        "_note": "Audio-review venv security checks (studio.audiosec). Report-only; the audio approval type is "
                 "inactive and nothing here touches production rendering or the publishing gate."}
    data[section] = {"at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **result}
    REPORT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.audiosec", description=__doc__.split("\n\n")[0])
    ap.add_argument("cmd", choices=["lock", "verify", "audit", "offline", "clean", "audit-lock"])
    ap.add_argument("--dry-run", action="store_true", help="clean: list only")
    ap.add_argument("--lock", action="append", metavar="FILE",
                    help="audit-lock: lock file(s) to check (repeatable; default requirements-lock.txt and "
                         "config/audio-venv.lock)")
    a = ap.parse_args(argv)
    if a.cmd == "audit-lock":  # needs no venv: reads the lock files and PyPI only
        locks = [Path(x) if Path(x).is_absolute() else (Path.cwd() / x).resolve() for x in a.lock] if a.lock else None
        sys.exit(audit_lock_exit(audit_lock(locks)))
    if not PY.exists():
        raise SystemExit(f"audio venv not found ({PY}); nothing to check in this container")
    if a.cmd == "lock":
        save("lock", lock())
    elif a.cmd == "verify":
        problems = verify()
        save("verify", {"ok": not problems, "problems": problems})
        sys.exit(1 if problems else 0)
    elif a.cmd == "audit":
        save("audit", audit())
    elif a.cmd == "offline":
        out = offline()
        save("offline", out)
        sys.exit(0 if out.get("ok") else 1)
    else:
        out = clean(a.dry_run)
        if not a.dry_run:
            save("clean", out)


if __name__ == "__main__":
    main()
