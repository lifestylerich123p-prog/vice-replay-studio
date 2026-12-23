"""Backup publisher rehearsal: does the GitHub Actions fallback's render + QA chain work on GitHub's runner, how long
does it take, and are its downloads cached for an outage day? (Dec 23, upgrade scan GHA-1 / FALLBACK-1)

The publish job of .github/workflows/publish-fallback.yml (owner Dec 22, decision backup-publisher-dec22) had never run
on GitHub: its first real run would have been an outage day, cold (about 1 GB of voices, speech models and HD
pictures to download), on a runner image nothing had rendered on, with render and QA times never measured.
.github/workflows/fallback-rehearsal.yml repeats that job's setup twice a week WITHOUT keys (no environment, no
secrets, a read-only token) and runs:

    python -m studio.rehearsal run [--github-output F]     # render + QA the next booked EN and ES Short (the publish
                                                           # job's own commands), re-render the reserve each language
                                                           # would place first, then the outage dry-run with the
                                                           # machine re-check from GitHub's network; timed per step
    python -m studio.rehearsal models-ready [--fetch] [--github-output F]   # voices, speech models, HD pictures all
                                                           # there? (--fetch downloads what's missing, same code/URLs)
    python -m studio.rehearsal issue                       # report job (no keys): result -> ONE issue labelled
                                                           # backup-rehearsal, closed by the next clean run

It never uploads, books, places, commits or pushes: every command is a render, a QA check or a read-only dry-run, and
the workflow's token can't write code. What it changes on the runner (renders, drafts, the reserve record a re-render
updates, the source cache) is thrown away with the runner. The model cache it saves is the one the publish job
restores, saved only when every download is complete (a cache key is written once and never overwritten).
"""
import argparse
import ast
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABEL = "backup-rehearsal"
# The channel check's line on a machine without the YouTube keys (studio/vice/channels.py): expected here by design
NO_KEYS = re.compile(r"^(?:[\w-]+: )?upload token unavailable or expired")
WHISPER_MODELS = ("base", "small")  # studio/make_video.py caption timing (base); studio/vice/qc.py EN base, ES small
TIMEOUT_MIN = {"render": 40, "qa": 25, "tests": 60, "dryrun": 30, "restore": 40}
TESTS = ["studio.approvals", "tests"]  # the publish job's step 0b, here WITH the models (un-skips the model-gated tests)
EOF_MARK = "REHEARSAL_EOF"


def _reader(root):
    from . import fallback
    return lambda name: fallback._read(name, root=root)


def pick(now=None, root=ROOT, read=None):
    """{lang: slug or None}: the next booked Short per language with its slot ahead and its episode committed,
    preferring one not uploaded yet (what an outage-day run renders); else the next booked one (still a render test)."""
    from . import fallback as F
    read = read or _reader(root)
    now = now or dt.datetime.now(F.ET)
    queue, out = read("queue"), {}
    for lang in ("en", "es"):
        up, rows = F.uploaded(read(lang)), []
        for s, it in F.booked(queue, lang).items():
            try:
                when = F.slot_dt(*s)
            except (TypeError, ValueError):
                continue
            if it.get("item", "short") == "short" and when > now and (root / "episodes" / f"{it['slug']}.json").exists():
                rows.append((when, it["slug"]))
        rows.sort()
        fresh = [slug for _, slug in rows if (slug, "short") not in up]
        out[lang] = (fresh or [slug for _, slug in rows] or [None])[0]
    return out


def first_reserves(root=ROOT, eligible=None, read=None):
    """{lang: slug or None}: the reserve the fallback would place first (oldest eligible, not booked, not uploaded)."""
    from . import fallback as F
    read = read or _reader(root)
    eligible = eligible if eligible is not None else F.eligible_reserves()
    queue, res, out = read("queue"), read("reserves"), {}
    for lang in ("en", "es"):
        taken = {it["slug"] for it in F.booked(queue, lang).values()}
        pool = [s for s in F.reserve_pool(res, read(lang), lang, eligible.get(lang, set())) if s not in taken]
        out[lang] = pool[0] if pool else None
    return out


def render_cmd(slug, lang):
    """The publish job's own render command (studio.spend.renders_needed on a runner, where output/ starts empty)."""
    return ["studio.make_video", f"episodes/{slug}.json", "--short"] + (["--es"] if lang == "es" else [])


def qa_cmd(slug, lang):
    """The gate's QA command (studio.approvals.gate): the Spanish channel's QA runs on the Spanish render."""
    return ["studio.vice", "publish", f"episodes/{slug}.json"] + (["--lang", "es"] if lang == "es" else [])


def restore_cmd(slug, lang):
    """What studio.reserve place runs when a reserve's render is missing (the fallback places reserves this way)."""
    return ["studio.reserve", "restore", slug, "--lang", lang]


DRYRUN = ["studio.fallback", "dryrun", "--days", "4", "--recheck", "--json"]  # 4 days: Claude uploads 48 h ahead, so
# days 3-4 hold the booked Shorts and free slots whose quotes the fallback would re-check (2 days often have none left)


def _tail(out, n=220):
    lines = [x.strip() for x in (out or "").strip().splitlines() if x.strip()]
    return (" | ".join(lines[-3:]) if lines else "no output")[-n:]


def _fresh(path, since):
    try:
        return path.stat().st_mtime >= since - 1
    except OSError:
        return False


def video_path(slug, lang, root=ROOT):
    return root / "output" / slug / (f"{slug}-short-es.mp4" if lang == "es" else f"{slug}-short.mp4")


def qa_blockers(slug, lang, out="", root=ROOT, since=0.0):
    """Blockers of this run's `studio.vice publish` draft, without the channel check's no-keys line (the rehearsal
    holds no keys by design). None = no draft from this run (the QA step didn't finish)."""
    draft = root / "output" / slug / ("draft-es.json" if lang == "es" else "draft.json")
    d = None
    if _fresh(draft, since):
        try:
            d = json.loads(draft.read_text())
        except (OSError, ValueError):
            d = None
    if d is None and out:  # the gate's own way of reading it (studio.approvals.gate)
        try:
            d = json.loads(out[out.find("{"):out.rfind("}") + 1])
        except ValueError:
            d = None
    if not isinstance(d, dict):
        return None
    return [str(b) for b in d.get("blockers") or [] if not NO_KEYS.match(str(b))]


def dryrun_summary(out):
    """(info lines, problems) from `studio.fallback dryrun --json`. A crash of the gate's checks on the runner, or no
    quoted page readable at all from GitHub's network, is a problem; single quotes not found are only reported (on an
    outage day those Shorts are HELD, which is the designed behaviour)."""
    start = 0 if out.startswith("{") else out.find("\n{\n") + 1
    try:
        res = json.loads(out[start:out.rfind("}") + 1])
        langs = res["langs"]
    except (ValueError, KeyError, TypeError):
        return [], [f"outage dry-run gave no readable result: {_tail(out)}"]
    info, problems, quotes, missing, blocked, changed = [], [], 0, 0, {}, {}
    for lang, d in langs.items():
        rows = d.get("rows") or []
        info.append(f"dry-run {lang.upper()}: {d.get('covered_slots', 0)} slot(s) covered before the first gap/hold "
                    f"(~{d.get('days_of_cover', 0):g} days)")
        for r in rows:
            rc = r.get("recheck") or {}
            quotes += int(rc.get("quotes") or 0)
            missing += len(rc.get("not_found") or [])
            unread = rc.get("unreadable") or {}
            for u in rc.get("not_found") or []:
                h = urllib.parse.urlsplit(str(u)).hostname or str(u)
                if u in unread:
                    blocked.setdefault(h, set()).add(str(unread[u]))
                else:
                    changed[h] = changed.get(h, 0) + 1
            for h in r.get("holds") or []:
                if str(h).startswith("check failed:"):
                    problems.append(f"the gate's checks crashed on the runner for {r.get('slug')}: {str(h)[:160]}")
            if r.get("holds"):
                info.append(f"  HOLD {' '.join(r.get('slot') or [])} {r.get('slug')}: {str(r['holds'][0])[:140]}")
    if quotes:
        info.append(f"machine re-check from GitHub's network: {quotes - missing} of {quotes} quotes found")
        if blocked:
            info.append("  pages GitHub's runner could not read: " + ", ".join(
                f"{h} ({'/'.join(sorted(v))})" for h, v in sorted(blocked.items())))
        if changed:
            info.append("  pages read without the quote (changed since it was recorded? re-check them): " + ", ".join(
                f"{h} x{n}" for h, n in sorted(changed.items())))
        if missing == quotes:
            problems.append(f"machine re-check: none of {quotes} quotes was found from GitHub's runner (sources "
                            "blocked from GitHub's network?): every booked Short would be HELD on an outage day")
    return info, problems


def _step(name, cmd, runner, timeout_min, clock):
    t0 = clock()
    r = runner([sys.executable, "-m", *cmd], cwd=ROOT, capture_output=True, text=True, timeout=int(timeout_min * 60))
    out = (r.stdout or "") + (r.stderr or "")
    mins = (clock() - t0) / 60
    print(f"$ python -m {' '.join(cmd)}  (exit {r.returncode}, {mins:.1f} min)\n{out[-1500:]}\n", flush=True)
    return {"step": name, "cmd": " ".join(cmd), "rc": r.returncode, "min": round(mins, 1)}, out


def run(runner=None, now=None, picks=None, reserves=None, root=ROOT, wall=time.time, clock=time.monotonic):
    """The rehearsal. Returns {ok, problems, info, steps, picks, reserves}. Never uploads or writes anything kept."""
    if runner is None:
        from . import fallback
        runner = fallback._group_run
    steps, problems, info = [], [], []
    if picks is None:
        try:
            picks = pick(now, root)
        except Exception as e:  # report, never guess
            picks = {}
            problems.append(f"could not read the booked queue: {type(e).__name__}: {str(e)[:160]}")
    if reserves is None:
        try:
            reserves = first_reserves(root)
        except Exception as e:
            reserves = {}
            problems.append(f"could not list the reserves: {type(e).__name__}: {str(e)[:160]}")
    for lang in ("en", "es"):
        L, slug = lang.upper(), picks.get(lang)
        if not slug:
            info.append(f"{L}: no booked Short ahead to rehearse")
            continue
        t = wall()
        st, out = _step(f"render {L} {slug}", render_cmd(slug, lang), runner, TIMEOUT_MIN["render"], clock)
        steps.append(st)
        if st["rc"] or not _fresh(video_path(slug, lang, root), t):
            problems.append(f"render failed on the runner: {slug} ({L}, exit {st['rc']}): {_tail(out)}")
            continue
        t = wall()
        st, out = _step(f"QA {L} {slug}", qa_cmd(slug, lang), runner, TIMEOUT_MIN["qa"], clock)
        steps.append(st)
        bl = qa_blockers(slug, lang, out, root, t)
        if st["rc"] or bl is None:
            problems.append(f"QA (studio.vice publish) did not finish on the runner: {slug} ({L}, exit {st['rc']}): "
                            f"{_tail(out)}")
        elif bl:
            problems.append(f"QA of the runner's render of {slug} ({L}) found {len(bl)} blocker(s): "
                            + "; ".join(b[:140] for b in bl[:3]))
        else:
            info.append(f"{L} {slug}: rendered and QA-checked on the runner, no blockers (the channel check's no-keys "
                        "line is expected here)")
    # Dec 23 (review): the outage run's test step (approvals tests) runs with the voice/speech models restored, which
    # un-skips tests that neither CI nor this rehearsal ran before; a failure there would hold the whole outage day
    st, out = _step("tests (python -m studio.approvals tests)", TESTS, runner, TIMEOUT_MIN["tests"], clock)
    steps.append(st)
    if st["rc"]:
        problems.append(f"the test suite failed on the runner with the models present (exit {st['rc']}): the outage "
                        f"run would upload nothing: {_tail(out)}")
    # Dec 23 (review): the dry-run BEFORE the reserve restores, which rewrite reserves.json and would make the dry-run
    # skip (and never re-check) the reserve the outage run places first
    st, out = _step("outage dry-run + machine re-check", DRYRUN, runner, TIMEOUT_MIN["dryrun"], clock)
    steps.append(st)
    if st["rc"]:
        problems.append(f"outage dry-run failed on the runner (exit {st['rc']}): {_tail(out)}")
    else:
        lines, probs = dryrun_summary(out)
        info += lines
        problems += probs
    store = Path(root) / "content" / "learn" / "reserves.json"
    try:
        kept = store.read_bytes()
    except OSError:
        kept = None
    for lang in ("en", "es"):
        L, slug = lang.upper(), reserves.get(lang)
        if not slug:
            info.append(f"{L}: no eligible reserve to re-render")
            if not picks.get(lang):
                problems.append(f"{L}: nothing to render (no booked Short ahead, no eligible reserve): the runner's "
                                "render was not tested for this language")
            continue
        t = wall()
        st, out = _step(f"reserve restore {L} {slug}", restore_cmd(slug, lang), runner, TIMEOUT_MIN["restore"], clock)
        steps.append(st)
        if st["rc"]:
            problems.append(f"reserve re-render failed on the runner: {slug} ({L}, exit {st['rc']}): {_tail(out)}")
            continue
        if "identical artifact" in out:
            info.append(f"{L} reserve {slug}: the runner's re-render is identical to the registered file")
        else:
            info.append(f"{L} reserve {slug}: re-rendered, but the file differs from the registered one (studio.reserve "
                        "place re-evaluates it with the gate; it is not blocked)")
        # Dec 23 (review): the outage run's gate QA runs on this re-render, so the rehearsal QA-checks it too
        st, out = _step(f"QA reserve {L} {slug}", qa_cmd(slug, lang), runner, TIMEOUT_MIN["qa"], clock)
        steps.append(st)
        bl = qa_blockers(slug, lang, out, root, t)
        if st["rc"] or bl is None:
            problems.append(f"QA did not finish on the runner's reserve render: {slug} ({L}, exit {st['rc']}): {_tail(out)}")
        elif bl:
            problems.append(f"QA of the runner's reserve render of {slug} ({L}) found {len(bl)} blocker(s): "
                            + "; ".join(b[:140] for b in bl[:3]))
    if kept is not None:
        try:
            if store.read_bytes() != kept:
                store.write_bytes(kept)  # the rehearsal keeps nothing: the registered records stay as they were
        except OSError:
            pass
    return {"ok": not problems, "problems": problems, "info": info, "steps": steps, "picks": picks,
            "reserves": reserves}


def lines_of(res):
    """The result as plain lines (job output for the report job; RESULT: OK only for a clean run)."""
    out = [f"PROBLEM: {p}" for p in res["problems"]]
    out += [f"step: {s['step']}: {s['min']:g} min (exit {s['rc']})" for s in res["steps"]]
    out += [f"total: {sum(s['min'] for s in res['steps']):.1f} min" if res["steps"] else "total: no step ran"]
    out += list(res["info"])
    out.append("RESULT: OK" if res["ok"] else "RESULT: FAIL")
    return [ln.replace("\n", " ").replace(EOF_MARK, "") for ln in out]


def _summary_md(lines):
    """GitHub's run summary page: the per-step minutes as a table, then the rest."""
    rows = [ln for ln in lines if ln.startswith("step: ")]
    md = ["### Backup publisher rehearsal (no keys, nothing uploaded)", "", "| step | minutes | exit |", "|---|---|---|"]
    for ln in rows:
        m = re.match(r"step: (.*): ([\d.]+) min \(exit (-?\d+)\)$", ln)
        if m:
            md.append(f"| {m.group(1)} | {m.group(2)} | {m.group(3)} |")
    md += [""] + [f"- {ln}" for ln in lines if not ln.startswith("step: ")]
    return "\n".join(md) + "\n"


# ---------------------------------------------------------------- the model cache (voices, speech models, HD pictures)
def _kokoro_files(root=ROOT):
    """studio/make_video.py KOKORO_FILES, read from the source (no import: the check needs only the standard library)."""
    try:
        tree = ast.parse((root / "studio" / "make_video.py").read_text())
    except (OSError, SyntaxError):
        return []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "KOKORO_FILES" for t in node.targets):
            try:
                return [str(x) for x in ast.literal_eval(node.value)]
            except ValueError:
                return []
    return []


def hf_hub(home=None):
    base = os.environ.get("HF_HOME")
    return (Path(base) if base else Path(home or Path.home()) / ".cache" / "huggingface") / "hub"


def _piper_voices(channel):
    return [str(channel.get(k))[len("piper:"):] for k in ("voice", "voice_es") if str(channel.get(k) or "").startswith("piper:")]


def missing(root=ROOT, hub=None):
    """What a render + QA on this machine would still download. [] = complete: only then is the cache saved (a key is
    written once and never overwritten, so an incomplete first save would stay incomplete)."""
    out, voice = [], root / "assets" / "voice"
    kf = _kokoro_files(root)
    if not kf:
        out.append("the Kokoro file list (KOKORO_FILES) was not found in studio/make_video.py")
    out += [f"voice model assets/voice/{f}" for f in kf if not (voice / f).exists()]
    try:
        channel = json.loads((root / "config" / "channel.json").read_text())
    except (OSError, ValueError):
        channel = {}
        out.append("config/channel.json unreadable (which voices?)")
    for name in _piper_voices(channel):
        out += [f"voice model assets/voice/{name}{ext}" for ext in (".onnx", ".onnx.json") if not (voice / f"{name}{ext}").exists()]
    try:
        hd = json.loads((root / "media" / "official-hd.json").read_text())
    except (OSError, ValueError):
        hd = {}
        out.append("media/official-hd.json unreadable (which HD pictures?)")
    lacking = sorted(k for k in hd if not (root / "media" / "official-hd" / k).exists())
    if lacking:
        out.append(f"{len(lacking)} of {len(hd)} official HD pictures in media/official-hd (first: {lacking[0]})")
    hub = hub or hf_hub()
    out += [f"speech model faster-whisper-{m}" for m in WHISPER_MODELS
            if not any((hub / f"models--Systran--faster-whisper-{m}").glob("snapshots/*/model.bin"))]
    return out


def fetch(root=ROOT):
    """Download what missing() lists with the renderer's own code and URLs (what an outage-day run would do)."""
    import tempfile
    gaps = missing(root)
    if not gaps:
        return
    try:
        channel = json.loads((root / "config" / "channel.json").read_text())
    except (OSError, ValueError):
        channel = {}
    lacks = lambda name: any(f"assets/voice/{name}" in g for g in gaps)  # noqa: E731
    with tempfile.TemporaryDirectory() as tmp:
        if any(lacks(f) for f in _kokoro_files(root)):  # one short line through the renderer downloads the model
            v = str(channel.get("voice") or "af_heart")
            v = "af_heart" if v.startswith("piper:") else v
            _try("Kokoro voice", lambda: _make_video().kokoro_tts("Rehearsal.", v, 1.0, Path(tmp) / "en.wav"))
        for n in _piper_voices(channel):
            if lacks(n):
                _try(f"Piper voice {n}", lambda n=n: _make_video().piper_tts("Ensayo.", f"piper:{n}", 1.0, Path(tmp) / "es.wav"))
    if any("HD pictures" in g for g in gaps):
        from . import officialhd
        _try("official HD pictures", officialhd.ensure)
    for m in WHISPER_MODELS:
        if any(f"faster-whisper-{m}" in g for g in gaps):
            _try(f"faster-whisper-{m}", lambda m=m: __import__("faster_whisper").WhisperModel(m, device="cpu", compute_type="int8"))


def _make_video():
    from . import make_video
    return make_video


def _try(what, call):
    t0 = time.monotonic()
    try:
        call()
        print(f"fetched {what} ({(time.monotonic() - t0) / 60:.1f} min)", flush=True)
    except Exception as e:  # noqa: BLE001 - reported by missing() afterwards, never fatal here
        print(f"! {what} could not be downloaded: {type(e).__name__}: {str(e)[:160]}", flush=True)


# ---------------------------------------------------------------- report job (standard library only, no keys)
def summary(result, ok, lines, models=None, missing_line="", run_url="", now=None):
    """The report job's view -> monitor-style result for monitor.sync_issue. Missing data is a problem, never a pass."""
    t = (now or dt.datetime.now(dt.timezone.utc)).isoformat(timespec="seconds")
    ls = [x for x in (lines or "").splitlines() if x.strip()]
    problems = [{"level": "critical", "what": x[len("PROBLEM: "):]} for x in ls if x.startswith("PROBLEM: ")]
    passed = ok == "true" and result == "success" and any(x.startswith("RESULT: OK") for x in ls)
    if not passed and not problems:
        problems.append({"level": "critical", "what": f"the rehearsal did not finish (job result '{result or 'unknown'}'): "
                                                      "see the run log"})
    if models != "yes" and ls:
        problems.append({"level": "critical", "what": "downloads incomplete on the runner, so the model cache the publish "
                                                      f"job restores was not saved: {missing_line or 'see the run log'}"})
    if problems and run_url:
        problems.append({"level": "info", "what": f"run: {run_url}"})
    return {"t": t, "mode": "rehearsal", "problems": problems, "ok": not problems, "lines": ls}


def step_minutes(repo, run_id, token, api=None, job="rehearse"):
    """[(step, minutes, conclusion)] of the rehearse job by GitHub's own clock (setup steps included), or None."""
    if api is None:
        from .monitor import gh as api
    try:
        d = api("GET", f"/repos/{repo}/actions/runs/{run_id}/jobs?per_page=30", token) or {}
    except Exception:  # noqa: BLE001 - timings are a nice-to-have; the result above stands
        return None
    for j in d.get("jobs") or []:
        if j.get("name") != job:
            continue
        out = []
        for s in j.get("steps") or []:
            try:
                a = dt.datetime.fromisoformat(str(s["started_at"]).replace("Z", "+00:00"))
                b = dt.datetime.fromisoformat(str(s["completed_at"]).replace("Z", "+00:00"))
            except (KeyError, TypeError, ValueError):
                continue
            out.append((str(s.get("name")), round((b - a).total_seconds() / 60, 1), s.get("conclusion")))
        return out
    return None


def _write_output(path, items):
    with open(path, "a") as f:
        for k, v in items:
            if isinstance(v, list):
                f.write(f"{k}<<{EOF_MARK}\n" + "\n".join(v) + f"\n{EOF_MARK}\n")
            else:
                f.write(f"{k}={v}\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m studio.rehearsal", description=__doc__.split("\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["run", "models-ready", "issue"])
    ap.add_argument("--github-output", help="run/models-ready: hand the result to the next job (GitHub Actions)")
    ap.add_argument("--fetch", action="store_true", help="models-ready: download what's missing first")
    a = ap.parse_args(argv)
    env = os.environ
    if a.cmd == "run":
        res = run()
        lines = lines_of(res)
        print("\n".join(lines))
        if env.get("GITHUB_STEP_SUMMARY"):
            with open(env["GITHUB_STEP_SUMMARY"], "a") as f:
                f.write(_summary_md(lines))
        if a.github_output:  # the report job decides red/green, so this step stays green and hands over its result
            _write_output(a.github_output, [("ok", "true" if res["ok"] else "false"), ("lines", lines)])
            return 0
        return 0 if res["ok"] else 1
    if a.cmd == "models-ready":
        if a.fetch:
            fetch()
        gaps = missing()
        print("models complete: voices, speech models and HD pictures are all here" if not gaps else
              "models INCOMPLETE (the cache is not saved): " + "; ".join(gaps))
        if a.github_output:
            _write_output(a.github_output, [("complete", "no" if gaps else "yes"),
                                            ("missing", "; ".join(gaps)[:600].replace("\n", " "))])
        return 0
    res = summary(env.get("RESULT"), env.get("OK"), env.get("LINES"), env.get("MODELS"), env.get("MISSING", ""),
                  env.get("RUN_URL", ""))
    print("\n".join(res["lines"]) or "(no lines from the rehearsal)")
    token, repo = env.get("GITHUB_TOKEN") or env.get("GH_TOKEN"), env.get("GITHUB_REPOSITORY")
    mins = step_minutes(repo, env.get("RUN_ID"), token) if token and repo and env.get("RUN_ID") else None
    if mins:
        table = ["| step (GitHub's clock) | minutes | result |", "|---|---|---|"]
        table += [f"| {n} | {m:g} | {c or '?'} |" for n, m, c in mins]
        print("\n".join(table) + f"\ntotal: {sum(m for _, m, _ in mins):.1f} min")
        if env.get("GITHUB_STEP_SUMMARY"):
            with open(env["GITHUB_STEP_SUMMARY"], "a") as f:
                f.write("\n".join(table) + "\n")
    else:
        print("step timings from GitHub: unavailable (the rehearse job's own step lines above still hold its minutes)")
    for p in res["problems"]:
        if p["level"] == "critical":
            print(f"::error::{p['what']}")
    if token and repo:
        from . import monitor
        print("issue:", monitor.sync_issue(res, LABEL, repo, token, prefix="Vice Replay backup publisher rehearsal"))
    else:
        print("no GITHUB_TOKEN/GITHUB_REPOSITORY: issue step skipped")
    print("RESULT:", "OK, the backup chain renders and checks on GitHub's runner" if res["ok"] else "FAIL")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
