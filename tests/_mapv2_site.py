"""Shared site builds for the Dec 7 map release tests (tests/test_map_v2_build.py, tests/test_map_v2_browser.py).

Builds, once per test session and in parallel, three copies of the site from the same seed (a copy of the vicereplay-site
checkout, never the checkout itself):
  base = the CURRENT MAIN CODE (tools/, studio/, site/assets/ from `git merge-base HEAD main`, or VR_BASELINE_REF)
         with this checkout's data,
  off  = this checkout, VR_MAP_V2=0 (what production builds today: the default is off until the release),
  on   = this checkout, VR_MAP_V2=1 (the Dec 7 staging build).
Skips (unittest.SkipTest) when no seed checkout exists or VR_SKIP_SITE_BUILDS=1. Temp dirs are removed at exit unless
VR_KEEP_BUILDS=1 (then their path is printed)."""
import atexit
import io
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ("tools", "studio", "site/assets")   # what "the main code" means; everything else is shared data
_CACHE = {}


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


def seed_dir():
    cands = [Path(os.environ["VR_SITE_SEED"])] if os.environ.get("VR_SITE_SEED") else []
    cands.append(ROOT.parent / "vicereplay-site")
    try:   # a worktree: the site checkout sits next to the main checkout
        common = Path(_git("rev-parse", "--path-format=absolute", "--git-common-dir").decode().strip())
        cands.append(common.parent.parent / "vicereplay-site")
    except (OSError, subprocess.CalledProcessError):
        pass
    return next((c for c in cands if (c / "index.html").exists() and (c / "img" / "map").is_dir()), None)


def baseline_ref():
    ref = os.environ.get("VR_BASELINE_REF")
    if ref:
        return ref
    for main in ("main", "origin/main"):
        try:
            return _git("merge-base", "HEAD", main).decode().strip()
        except subprocess.CalledProcessError:
            continue
    return None


def baseline_has_v2(ref):
    try:
        return b"VR_MAP_V2" in _git("show", f"{ref}:tools/site_guides.py")
    except subprocess.CalledProcessError:
        return True


def _baseline_tree(dst, ref):
    """dst = this checkout's files (symlinks) with the code dirs replaced by `ref`'s tracked files."""
    dst.mkdir()
    (dst / "site").mkdir()
    for e in ROOT.iterdir():
        if e.name in (".git", "tools", "studio", "site"):
            continue
        (dst / e.name).symlink_to(e)
    for e in (ROOT / "site").iterdir():
        if e.name != "assets":
            (dst / "site" / e.name).symlink_to(e)
    with tarfile.open(fileobj=io.BytesIO(_git("archive", "--format=tar", ref, *CODE))) as t:
        t.extractall(dst, filter="data") if sys.version_info >= (3, 12) else t.extractall(dst)
    return dst


def _copy_seed(seed, dst):
    shutil.copytree(seed, dst, ignore=shutil.ignore_patterns(".git"), symlinks=True)


def builds():
    """{'on': Path, 'off': Path, 'base': Path or None, 'ref': str or None, 'base_note': str}; builds once per session."""
    if "b" in _CACHE:
        if isinstance(_CACHE["b"], Exception):
            raise _CACHE["b"]
        return _CACHE["b"]
    if os.environ.get("VR_SKIP_SITE_BUILDS") == "1":
        raise unittest.SkipTest("VR_SKIP_SITE_BUILDS=1")
    seed = seed_dir()
    if not seed:
        raise unittest.SkipTest("no vicereplay-site checkout to seed the builds (set VR_SITE_SEED)")
    tmp = Path(tempfile.mkdtemp(prefix="vr-mapv2-"))
    if os.environ.get("VR_KEEP_BUILDS") == "1":
        print("map v2 test builds kept in", tmp, file=sys.stderr)
    else:
        atexit.register(shutil.rmtree, tmp, True)
    ref = baseline_ref()
    note = ""
    jobs = {"off": (ROOT, {"VR_MAP_V2": "0"}), "on": (ROOT, {"VR_MAP_V2": "1"})}
    if not ref:
        note = "no main branch to compare with"
    elif baseline_has_v2(ref):
        note = f"baseline {ref[:10]} already contains the map v2 code (merged); set VR_BASELINE_REF to a pre-merge commit"
    else:
        jobs["base"] = (_baseline_tree(tmp / "code-base", ref), {"VR_MAP_V2": None})
    procs = {}
    for name, (code, env_extra) in jobs.items():
        out = tmp / name
        _copy_seed(seed, out)
        env = dict(os.environ, VICEREPLAY_SITE=str(out), PYTHONDONTWRITEBYTECODE="1")
        for k, v in env_extra.items():
            env.pop(k, None) if v is None else env.__setitem__(k, v)
        log = open(tmp / f"{name}.log", "w")
        procs[name] = (subprocess.Popen([sys.executable, str(code / "tools" / "site_guides.py")], cwd=code, env=env,
                                        stdout=log, stderr=subprocess.STDOUT), log, out)
    result = {"on": None, "off": None, "base": None, "ref": ref, "base_note": note, "tmp": tmp}
    errors = []
    for name, (p, log, out) in procs.items():
        try:
            rc = p.wait(timeout=900)
        except subprocess.TimeoutExpired:
            p.kill()
            rc = "timeout"
        log.close()
        if rc != 0:
            errors.append(f"{name} build failed ({rc}): " + (tmp / f"{name}.log").read_text()[-1500:])
        result[name] = out
    if errors:
        _CACHE["b"] = AssertionError("\n".join(errors))
        raise _CACHE["b"]
    _CACHE["b"] = result
    return result


def files(site):
    """{relative path: sha256} of every file in a built site."""
    import hashlib
    site = Path(site)
    return {str(p.relative_to(site)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(site.rglob("*")) if p.is_file()}
