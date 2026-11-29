"""Open GTA 6 Map (github.com/fbritoferreira/gta6) as a LEAD source: pinned, hashed, staged, compared; never published
as ours (owner Nov 29, "Research-backed expansion": investigate the open data, pin the commit, keep hashes, separate
community-reported from verified, never overwrite verified data, no thin pages, keep users' progress).

    python -m studio.opendata stage      # clone/fetch the pinned commit, verify hashes, write output/opendata/staging.json
    python -m studio.opendata compare    # match against site/map-pins.json -> content/learn/opendata-compare.md
    python -m studio.opendata pin <sha>  # move the pin to a newer upstream commit (after reading its changes)

Findings that decide how it may be used (Nov 29, read from the repository itself; docs/OPENDATA-2026-11-29.md):
- The repo declares CC BY 4.0 for "the data, tiles and other original material" and says the licence does not cover
  Rockstar's names, map art and in-game screenshots.
- Its own commit notes say new locations are SYNCED from another site's categories ("gtabase's 'easter-egg'
  category"), and the coastline was traced from Rockstar's printable map. A CC BY grant can't cover data the author
  doesn't own, so the licence is not taken as permission to republish those records.
- 5,838 locations, 3,097 marked "community", 2,741 with no confidence, ONE with a source URL; 1,470 in-game
  screenshots (never imported).
So: staging stays local (output/, not committed, not on the site); the comparison and hashes are committed; a record
can only reach our map by OUR verification (2+ independent guides or the official map), with a new stable id, never
by import. Fan/community data never counts as confirmation (CLAUDE.md fact rules).
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_URL = "https://github.com/fbritoferreira/gta6.git"
CACHE = ROOT / "output" / "opendata" / "repo"
STAGING = ROOT / "output" / "opendata" / "staging.json"
MANIFEST = ROOT / "content" / "learn" / "opendata-open-gta6-map.json"
REPORT = ROOT / "content" / "learn" / "opendata-compare.md"
FILES = ("locations.json", "places.json", "categories.json", "districts.json", "removed.json")
POSTER = (5775, 7900)   # Rockstar's printable Leonida map, the space our pins use (x, y as 0..1 of it)


def _git(*a, cwd=None):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, timeout=300)


def manifest():
    return json.loads(MANIFEST.read_text())


def checkout(commit):
    if not (CACHE / ".git").exists():
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        r = _git("clone", "-q", REPO_URL, str(CACHE))
        if r.returncode:
            raise SystemExit("clone failed: " + r.stderr[-300:])
    if _git("cat-file", "-e", commit, cwd=CACHE).returncode:
        _git("fetch", "-q", "origin", cwd=CACHE)
    r = _git("checkout", "-q", commit, cwd=CACHE)
    if r.returncode:
        raise SystemExit(f"commit {commit} not found upstream: " + r.stderr[-200:])


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load_verified(commit=None):
    """The upstream data files at the pinned commit, refused if any hash differs from the manifest."""
    m = manifest()
    checkout(commit or m["commit"])
    data = {}
    for f in FILES:
        p = CACHE / "public" / "data" / f
        got = sha256(p)
        if commit is None and got != m["files"][f]["sha256"]:
            raise SystemExit(f"{f}: hash {got[:12]} != pinned {m['files'][f]['sha256'][:12]}: re-pin after reading the change")
        data[f] = json.loads(p.read_text())
    return data


def to_ours(x, y, T):
    """Upstream map units -> our 0..1 poster coordinates (inverse of the fitted affine T: ours px -> upstream)."""
    import numpy as np
    A = np.array(T)                      # 3x2: [x, y, 1] @ A = [ux, uy]
    M, b = A[:2], A[2]
    px = np.linalg.solve(M.T, np.array([x, y]) - b)
    return round(float(px[0]) / POSTER[0], 5), round(float(px[1]) / POSTER[1], 5)


def stage():
    m = manifest()
    d = load_verified()
    out = []
    for x in d["locations.json"]:
        ox, oy = to_ours(x["x"], x["y"], m["transform"]["T"])
        out.append({"upstream_id": x["id"], "kind": x["kind"], "name": x["name"], "type": x.get("type"),
                    "x": ox, "y": oy, "status": "community-reported (not verified by Vice Replay)",
                    "upstream_confidence": x.get("confidence") or "not stated", "upstream_sources": len(x.get("source_urls") or []),
                    "screenshot": None})                       # never imported: in-game images aren't licensed
    STAGING.parent.mkdir(parents=True, exist_ok=True)
    STAGING.write_text(json.dumps({"source": f"Open GTA 6 Map @ {m['commit']}", "licence_note": m["licence"]["use"],
                                   "records": out}, indent=1, ensure_ascii=False))
    print(f"staged {len(out)} community-reported records -> {STAGING.relative_to(ROOT)} (local only, not committed)")
    return out


def _norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\(.*?\)", "", s.lower())).strip()


def compare():
    m = manifest()
    d = load_verified()
    pins = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]
    built = ROOT.parent / "vicereplay-site" / "guides" / "gta-6-map-leonida-places" / "index.html"
    ours = json.loads(re.search(r'<script type="application/json" id="vrpins">(.*?)</script>', built.read_text(), re.S)
                      .group(1).replace("<\\/", "</"))["pins"] if built.exists() else []
    up = {}
    for x in d["locations.json"] + d["places.json"]:
        up.setdefault(_norm(x["name"]), []).append(x)
    import numpy as np
    T = np.array(m["transform"]["T"])
    rows = []
    for p in ours:
        hit = None
        for cand in (_norm(p["t"]), _norm(p["t"].split("(")[0]), _norm(re.sub(r".*\((.*)\).*", r"\1", p["t"]))):
            if cand in up:
                hit = up[cand][0]
                break
        if not hit:
            rows.append((p, None, None))
            continue
        ux, uy = np.array([p["x"] * POSTER[0], p["y"] * POSTER[1], 1]) @ T
        rows.append((p, hit, float(np.hypot(ux - hit["x"], uy - hit["y"]))))
    kinds = {}
    for x in d["locations.json"]:
        kinds[x["kind"]] = kinds.get(x["kind"], 0) + 1
    cats = {c["key"]: c for c in d["categories.json"]["kinds"]} if isinstance(d["categories.json"]["kinds"], list) else d["categories.json"]["kinds"]
    collect = {k: v for k, v in kinds.items() if (cats.get(k) or {}).get("group") == "Collectibles"}
    L = [f"# Open GTA 6 Map vs our verified pins (upstream {m['commit'][:10]}, {m['commit_date']})", "",
         "Upstream = community-reported lead data (not verified by us; partly synced from another site). Distances use the fitted",
         f"affine transform (1 upstream unit = {m['transform']['poster_px_per_unit']} poster px). Neither side is assumed right: a",
         "disagreement means 'check in game or in 2+ guides', never 'overwrite'.", "",
         "| # | Our pin | Upstream id | Distance (units) | Verdict |", "|---|---|---|---|---|"]
    for p, hit, dist in rows:
        if p.get("cat") == "places":
            continue
        verdict = "no upstream match" if not hit else ("agrees (< 8 units)" if dist < 8 else "near (8-20)" if dist < 20 else "DISAGREES (20+): check")
        L.append(f"| {p['n']} | {p['t']} | {hit['id'] if hit else '-'} | {round(dist, 1) if hit else '-'} | {verdict} |")
    L += ["", f"Upstream collectible categories (research leads only; none verified by us): " +
          ", ".join(f"{k} {v}" for k, v in sorted(collect.items(), key=lambda kv: -kv[1])), ""]
    REPORT.write_text("\n".join(L) + "\n")
    print(f"compare -> {REPORT.relative_to(ROOT)}: {sum(1 for r in rows if r[1])} of {len(rows)} of our pins have an upstream match")
    return rows


def pin(commit):
    checkout(commit)
    m = manifest()
    m["commit"] = commit
    m["commit_date"] = _git("show", "-s", "--format=%cI", commit, cwd=CACHE).stdout.strip()
    for f in FILES:
        p = CACHE / "public" / "data" / f
        m["files"][f] = {"sha256": sha256(p), "bytes": p.stat().st_size}
    MANIFEST.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n")
    print(f"pinned {commit[:10]}; re-run stage/compare")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["stage", "compare", "pin"])
    ap.add_argument("commit", nargs="?")
    a = ap.parse_args(argv)
    if a.cmd == "pin":
        if not a.commit:
            ap.error("pin needs a commit")
        pin(a.commit)
    elif a.cmd == "stage":
        stage()
    else:
        compare()
    return 0


if __name__ == "__main__":
    sys.exit(main())
