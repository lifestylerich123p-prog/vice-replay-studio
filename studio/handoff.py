"""Operator handoff: leases, checkpoints and routing across AI and deterministic operators.

Owner Dec 13, 'Adaptive AI orchestration & cloud continuity' (decision ai-orchestration-dec13): when one operator runs
out of usage, loses its container or is unavailable, another authorized operator continues the same assignment from
its checkpoint, with no repeated step, no duplicate side effect and no paid fallback.

Shared state is one append-only JSONL file on the git branch claude/handoff-ledger. A row is a commit built on the
ledger head and pushed WITHOUT force (the one-winner pattern of studio/everygen_claim.py), so when two operators write
at once the remote accepts one and the other re-reads and re-checks. Every append is checked against the fresh ledger:
- one live lease per task; each claim gets a fencing number = previous + 1; a lease is live while its last row is
  younger than lease_min (config/operators.json)
- only the CURRENT lease may write a step or finish: an operator that was taken over is fenced out
- a step must be exactly last step + 1 (no repeat, no skip); a step's side-effect key may be recorded once, ever
- routing (python -m studio.handoff route) skips operators that are not active, cost money (zero-spend rule), lack a
  capability or permission, are marked exhausted/unreachable until a later time, need a balance that is missing or
  older than its TTL, or already failed this step on a permission error (no automatic retry by the same operator)

    python -m studio.handoff open-pilot [--commit SHA] [--task ID]   # non-production pilot task (SHA-256 manifest)
    python -m studio.handoff route <task>          # who may take the next step, and why the others may not
    python -m studio.handoff run <task> --as OP [--fault exhaust:N|crash:N|deny:N] [--max-steps N]
    python -m studio.handoff resume <task>         # best eligible operator in THIS environment continues
    python -m studio.handoff claim <task> --as OP  # lease only (manual operators, then checkpoint by hand)
    python -m studio.handoff mark <op> --state exhausted|unreachable|available [--until ISO] --source "..."
    python -m studio.handoff status [<task>]
    python -m studio.handoff verify <task> [--out FILE]   # invariants + independent recomputation = evidence
    python -m studio.handoff heartbeat [--issue] [--dispatch]  # GitHub Actions: missed AI jobs + stalled tasks;
                                                   # --issue syncs ONE 'ops-heartbeat' issue, --dispatch starts the
                                                   # handoff-resume workflow for stalled auto_resume tasks

Environments: HANDOFF_ENV, else github-actions when GITHUB_ACTIONS=true, claude-cloud inside a Claude Code cloud
session, else local. An operator runs only in its own environment. Paid operators are never routed.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

CODE_ROOT = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("HANDOFF_REPO") or CODE_ROOT)
BRANCH = os.environ.get("HANDOFF_BRANCH", "claude/handoff-ledger")
REMOTE_REF = f"refs/remotes/origin/{BRANCH}"
LEDGER = "handoff.jsonl"
CONFIG = Path(os.environ.get("HANDOFF_CONFIG") or CODE_ROOT / "config" / "operators.json")
FREE_COSTS = {"deterministic-free": 0, "included-subscription": 1, "free-tier": 2}  # anything else is never routed
MAX_FAILS = 3
GIT_ENV = {"GIT_AUTHOR_NAME": "vice-replay-handoff", "GIT_AUTHOR_EMAIL": "noreply@anthropic.com",
           "GIT_COMMITTER_NAME": "vice-replay-handoff", "GIT_COMMITTER_EMAIL": "noreply@anthropic.com"}
NET_ERR = re.compile(r"could not resolve|unable to access|connection|timed out|rpc failed|early eof|proxy|"
                     r"remote end hung up|temporarily unavailable|returned error: 5\d\d", re.I)
RACE = re.compile(r"rejected|non-fast-forward|fetch first|stale info|already exists|cannot lock ref|"
                  r"failed to update ref|incorrect old value", re.I)


class Refused(Exception):
    pass


class UsageLimit(Exception):
    """The operator's provider says its allowance is used up (429 / usage_limit_reached)."""
    def __init__(self, msg, until=None):
        super().__init__(msg)
        self.until = until


class NoPermission(Exception):
    pass


# ---------------------------------------------------------------- basics
def now():
    fake = os.environ.get("HANDOFF_NOW")
    return parse(fake) if fake else dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def iso(t):
    return t.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z") if t else None


def parse(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def config():
    c = json.loads(CONFIG.read_text())
    if os.environ.get("HANDOFF_LEASE_MIN"):
        c["lease_min"] = float(os.environ["HANDOFF_LEASE_MIN"])
    return c


def here():
    if os.environ.get("HANDOFF_ENV"):
        return os.environ["HANDOFF_ENV"]
    if os.environ.get("GITHUB_ACTIONS") == "true":
        return "github-actions"
    if os.environ.get("CLAUDE_CODE_SESSION_ID") or os.environ.get("CLAUDE_CODE_REMOTE"):
        return "claude-cloud"
    return "local"


def git(*args, check=True, input=None, binary=False):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=not binary, input=input,
                       env={**GIT_ENV, **os.environ})
    if check and r.returncode:
        err = r.stderr.decode(errors="replace") if binary else r.stderr
        raise RuntimeError(f"git {' '.join(args[:3])}: {err.strip()[:300]}")
    return r


def net(*args):
    """A git network call with the repo's 4 retries + backoff; Refused (fail closed) when GitHub is out."""
    for wait in (0, 2, 4, 8, 16):
        time.sleep(wait)
        r = git(*args, check=False)
        if r.returncode == 0 or not NET_ERR.search(r.stderr):
            return r
    raise Refused(f"can't reach the git remote ({r.stderr.strip()[:160]}): nothing written")


# ---------------------------------------------------------------- ledger
def fetch():
    r = net("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:{REMOTE_REF}")
    if r.returncode and "couldn't find remote ref" not in r.stderr.lower():
        raise Refused(f"ledger fetch failed: {r.stderr.strip()[:200]}")
    if r.returncode:
        git("update-ref", "-d", REMOTE_REF, check=False)
    head = git("rev-parse", "-q", "--verify", REMOTE_REF, check=False).stdout.strip()
    rows = []
    if head:
        for line in git("show", f"{head}:{LEDGER}", check=False).stdout.splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return head, rows


def append(new_rows, check):
    """Append rows atomically; `check(state)` runs on the fresh ledger before every attempt and may raise Refused."""
    for _ in range(12):
        head, rows = fetch()
        check(fold(rows))
        text = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows + new_rows)
        blob = git("hash-object", "-w", "--stdin", input=text).stdout.strip()
        tree = git("mktree", input=f"100644 blob {blob}\t{LEDGER}\n").stdout.strip()
        r0 = new_rows[0]
        msg = f"{r0['act']} {r0.get('task') or ''} by {r0.get('op') or r0.get('by') or '?'}".strip()
        commit = git("commit-tree", tree, *(["-p", head] if head else []), "-m", msg).stdout.strip()
        r = net("push", "--porcelain", "origin", f"{commit}:refs/heads/{BRANCH}")
        if r.returncode == 0:
            git("update-ref", REMOTE_REF, commit, check=False)
            return commit
        if not RACE.search(r.stdout + r.stderr):
            raise Refused(f"push refused ({(r.stderr or r.stdout).strip()[:200]}): nothing written")
        time.sleep(0.3)
    raise Refused("the ledger kept changing under us: nothing written, try again")


def fold(rows):
    """Replay the ledger: {'tasks': {...}, 'ops': {op: last status row}, 'effects': {key: task}, 'rows': rows}."""
    S = {"tasks": {}, "ops": {}, "effects": {}, "rows": rows}
    for r in rows:
        a, k = r.get("act"), r.get("task")
        if a == "status":
            S["ops"][r["op"]] = r
            if r.get("pool"):
                S["ops"]["pool:" + r["pool"]] = r
            continue
        if a == "open":
            S["tasks"][k] = {"spec": r["spec"], "status": "open", "lease": 0, "holder": None, "seen": r["t"],
                             "step": -1, "out": {}, "fails": [], "history": [r]}
            continue
        T = S["tasks"].get(k)
        if T is None:
            continue
        T["history"].append(r)
        T["seen"] = r["t"]
        if a == "claim":
            T.update(lease=r["lease"], holder=r["op"], status="leased")
        elif a in ("step", "skip"):
            T["step"] = r["step"]
            T["out"][str(r["step"])] = r.get("out") if a == "step" else {"skipped": r.get("why")}
            if r.get("effect"):
                S["effects"][r["effect"]] = k
        elif a == "fail":
            T["fails"].append(r)
            T.update(status="held" if len(T["fails"]) >= MAX_FAILS else "open", holder=None)
        elif a == "release":
            T.update(status="open", holder=None)
        elif a == "done":
            T.update(status="done", holder=None, result=r.get("result"))
    return S


# ---------------------------------------------------------------- routing
def reliability(S, op):
    ok = sum(1 for r in S["rows"] if r.get("op") == op and r.get("act") in ("step", "done"))
    bad = sum(1 for r in S["rows"] if r.get("op") == op and r.get("act") == "fail")
    return (ok + 1) / (ok + bad + 2)


def next_step(T):
    steps = T["spec"]["steps"]
    i = T["step"] + 1
    return (i, steps[i]) if i < len(steps) else (None, None)


def blockers(name, op, step, T, S, t, cfg):
    """Why operator `name` may NOT take `step` of task T (empty list = eligible)."""
    why = []
    if op.get("state") != "active":
        why.append(f"state {op.get('state')}")
    if op.get("cost") not in FREE_COSTS:
        why.append(f"cost '{op.get('cost')}': never routed (zero additional spending)")
    need = dict(step.get("needs") or {})
    miss = set(need.get("caps", [])) - set(op.get("caps", []))
    if miss:
        why.append("missing capability " + ",".join(sorted(miss)))
    missp = set(T["spec"].get("perms", []) + need.get("perms", [])) - set(op.get("perms", []))
    if missp:
        why.append("missing permission " + ",".join(sorted(missp)))
    if need.get("env") and need["env"] != op.get("env"):
        why.append(f"needs environment {need['env']}")
    s = S["ops"].get(name)
    sp = S["ops"].get("pool:" + op["pool"]) if op.get("pool") else None
    if sp and (not s or parse(sp["t"]) > parse(s["t"])):
        s = sp  # the shared allowance (e.g. one Claude plan for every Claude session) is newer news
    if s and s.get("state") != "available":
        until, seen = parse(s.get("until")), parse(s["t"])
        ttl = dt.timedelta(hours=cfg.get("status_ttl_h", 12))
        if (until and t < until) or (not until and t - seen < ttl):
            why.append(f"{s['state']} ({s.get('source', '')})" + (f" until {s['until']}" if until else "")
                       + (f" [shared allowance {s['pool']}]" if s.get("pool") else ""))
    if op.get("needs_balance"):
        b = (S["ops"].get(name) or {}).get("balance") or {}
        read = parse(b.get("read_at"))
        if not read or t - read > dt.timedelta(hours=op.get("balance_ttl_h", 24)):
            why.append("balance UNVERIFIED (missing or stale): not routed")
        elif b.get("value", 0) < need.get("units", 0):
            why.append(f"balance {b.get('value')} below {need.get('units')}")
    if any(f.get("op") == name and f.get("step") == T["step"] + 1
           and (f.get("class") == "permission" or step.get("optional")) for f in T["fails"]):
        why.append("failed this step earlier (permission, or an optional step): no automatic retry by the same operator")
    return why


def route(task, S, cfg, t=None):
    t = t or now()
    T = S["tasks"][task]
    i, step = next_step(T)
    if step is None:
        return None, [], []
    ok, no = [], []
    for name, op in cfg["operators"].items():
        b = blockers(name, op, step, T, S, t, cfg)
        if b:
            no.append((name, b))
        else:
            fit = 0 if (op.get("kind") == "deterministic") == (step.get("kind") != "llm") else 1
            ok.append((fit, FREE_COSTS[op["cost"]], -reliability(S, name), name))
    return step, [x[-1] for x in sorted(ok)], no


# ---------------------------------------------------------------- checks used inside append()
def lease_live(T, cfg, t):
    return T["status"] == "leased" and t - parse(T["seen"]) < dt.timedelta(minutes=cfg["lease_min"])


def must_hold(S, task, op, lease):
    T = S["tasks"].get(task)
    if not T:
        raise Refused(f"no task {task}")
    if T["status"] != "leased" or T["holder"] != op or T["lease"] != lease:
        raise Refused(f"stale lease: {op} holds lease {lease}, but the task is {T['status']} at lease {T['lease']}"
                      f" ({T['holder'] or 'nobody'}): fenced out, nothing written")
    return T


def claim(task, op_name, cfg, purpose="run"):
    t = now()
    out = {}

    def check(S):
        T = S["tasks"].get(task)
        if not T:
            raise Refused(f"no task {task}")
        if T["status"] in ("done", "held"):
            raise Refused(f"{task} is {T['status']}")
        if lease_live(T, cfg, t) and T["holder"] != op_name:
            raise Refused(f"{task} is leased to {T['holder']} (lease {T['lease']}, last seen {T['seen']})")
        i, step = next_step(T)
        if purpose == "skip" and not (step or {}).get("optional"):
            raise Refused("only an optional step may be skipped")
        b = blockers(op_name, cfg["operators"].get(op_name, {"state": "unknown"}),
                     step if step is not None and purpose == "run" else {"needs": {}}, T, S, t, cfg)
        if b:
            raise Refused(f"{op_name} may not take {('step ' + str(i + 1)) if step else 'the finish'}: {'; '.join(b)}")
        out["lease"] = T["lease"] + 1
        row["lease"] = out["lease"]

    row = {"act": "claim", "task": task, "op": op_name, "env": here(), "t": iso(t), "lease": None}
    append([row], check)
    return out["lease"]


def write(rows, task, op, lease, step_index=None, effect=None, finish=False):
    def check(S):
        T = must_hold(S, task, op, lease)
        if step_index is not None and step_index != T["step"] + 1:
            raise Refused(f"step {step_index + 1} out of order: last finished step is {T['step'] + 1}")
        if effect and effect in S["effects"]:
            raise Refused(f"side effect {effect} already recorded by {S['effects'][effect]}: not repeated")
        if finish and T["step"] != len(T["spec"]["steps"]) - 1:
            raise Refused("not every step is finished")
    return append(rows, check)


# ---------------------------------------------------------------- step kinds (the pilot)
def ensure_commit(sha):
    if git("cat-file", "-e", f"{sha}^{{commit}}", check=False).returncode:
        net("fetch", "-q", "--depth", "1", "origin", sha)


def k_hash(params, _outs, _op):
    ensure_commit(params["commit"])
    files = {}
    for p in params["paths"]:
        data = git("cat-file", "blob", f"{params['commit']}:{p}", binary=True).stdout
        files[p] = hashlib.sha256(data).hexdigest()
    return {"files": files}


def k_combine(_params, outs, _op):
    merged = {}
    for v in outs.values():
        merged.update((v or {}).get("files") or {})
    return {"files_total": len(merged), "manifest_sha256": digest(merged)}


class BadReply(RuntimeError):
    """The endpoint answered, but not with a chat-completion JSON (recorded with status and content type)."""


def llm_github_models(prompt, models):
    """Free GitHub Models inference with the job token; tries the listed models in order (catalog ids change)."""
    tok = os.environ.get("GITHUB_TOKEN")
    if not tok:
        raise NoPermission("no GITHUB_TOKEN in this environment")
    errors = []
    for model in models if isinstance(models, list) else [models]:
        for version in GM_VERSIONS:  # the API version moves; one free request per variant, no side effects
            try:
                return model, _gh_models_call(tok, prompt, model, version=version)
            except (NoPermission, UsageLimit):
                raise
            except urllib.error.HTTPError as e:
                errors.append(f"{model}@{version or 'none'}: HTTP {e.code}")
            except BadReply as e:
                errors.append(f"{model}@{version or 'none'}: {e}")
    raise RuntimeError("no listed model answered: " + "; ".join(errors))


class _KeepPost(urllib.request.HTTPRedirectHandler):
    """Follow a redirect WITH the same POST body (urllib would turn a 301/302 POST into an empty GET)."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if code in (301, 302, 303, 307, 308) and urllib.parse.urlparse(newurl).hostname in GM_HOSTS:
            return urllib.request.Request(newurl, data=req.data, headers=dict(req.header_items()), method="POST")
        return None  # anything else surfaces as an HTTPError with its code


GM_URL = "https://models.github.ai/inference/chat/completions"
GM_HOSTS = {"models.github.ai", "models.inference.ai.azure.com"}
GM_VERSIONS = ("2026-03-10", "2022-11-28", None)


def _gh_models_call(tok, prompt, model, opener=None, version="2026-03-10"):
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "max_tokens": 60, "temperature": 0}
    headers = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json", "Accept": "application/json"}
    if version:
        headers["X-GitHub-Api-Version"] = version
    req = urllib.request.Request(GM_URL, data=json.dumps(body).encode(), method="POST", headers=headers)
    opener = opener or urllib.request.build_opener(_KeepPost)
    try:
        with opener.open(req, timeout=60) as r:
            raw, status, ctype = r.read(), r.status, r.headers.get("content-type", "?")
            final = r.geturl() if hasattr(r, "geturl") else GM_URL
    except urllib.error.HTTPError as e:
        detail = e.read()[:200].decode(errors="replace")
        if e.code in (401, 403):
            raise NoPermission(f"HTTP {e.code}: {detail}")
        if e.code == 429:
            ra = e.headers.get("retry-after")
            raise UsageLimit(f"HTTP 429: {detail}", now() + dt.timedelta(seconds=int(ra)) if ra and ra.isdigit() else None)
        raise
    try:
        return json.loads(raw)["choices"][0]["message"]["content"].strip()
    except (ValueError, KeyError, IndexError, TypeError):
        snippet = re.sub(r"\s+", " ", raw[:120].decode(errors="replace"))
        where = "" if final == GM_URL else f" from {urllib.parse.urlparse(final).path}"
        raise BadReply(f"HTTP {status} {ctype}{where}, {len(raw)} bytes, not a chat completion: {snippet!r}")


def k_llm(params, outs, op):
    combine = next((v for v in outs.values() if v and "manifest_sha256" in v), None)
    prompt = (f"Reply with one short sentence that states this exact number of files: {combine['files_total']}. "
              f"Mention the manifest id {combine['manifest_sha256'][:12]}.")
    stub = os.environ.get("HANDOFF_LLM_STUB")  # tests only: 'deny', 'limit' or a reply text
    if stub == "deny":
        raise NoPermission("stub: provider refused")
    if stub == "limit":
        raise UsageLimit("stub: usage limit", now() + dt.timedelta(hours=1))
    model = None
    if stub:
        text = stub.replace("{n}", str(combine["files_total"]))
    elif op == "github-models":
        model, text = llm_github_models(prompt, params.get("models") or ["openai/gpt-4.1-mini"])
    else:
        raise NoPermission(f"{op} has no programmatic model access from this process (subscription is not API credit)")
    return {"text": text[:400], "model": model, "by": op, "check": str(combine["files_total"]) in text}


KINDS = {"hash": k_hash, "combine": k_combine, "llm": k_llm}


# ---------------------------------------------------------------- execution
def execute(task, op, cfg, fault=None, max_steps=None):
    """Claim and run steps until done, a step this operator can't take, a fault, or max_steps. Returns a status."""
    lease = claim(task, op, cfg)
    print(f"{op}: claimed {task} (lease {lease})")
    done_steps = 0
    while True:
        S = fold(fetch()[1])
        T = must_hold(S, task, op, lease)
        i, step = next_step(T)
        if step is None:
            res = T["out"].get(str(len(T["spec"]["steps"]) - 2)) or {}
            write([{"act": "done", "task": task, "op": op, "lease": lease, "t": iso(now()),
                    "result": res}], task, op, lease, finish=True)
            print(f"{op}: DONE {task}")
            return "done"
        b = blockers(op, cfg["operators"][op], step, T, S, now(), cfg)
        if b:
            write([{"act": "release", "task": task, "op": op, "lease": lease, "t": iso(now()),
                    "why": f"step {i + 1} {step['name']}: {'; '.join(b)}"}], task, op, lease)
            print(f"{op}: released at step {i + 1} ({'; '.join(b)})")
            return "handoff"
        kind, n = (fault or "").partition(":")[::2]
        if kind and int(n) == i + 1:
            if kind == "crash":
                print(f"{op}: simulated crash before step {i + 1} (no release written)")
                return "crashed"
            if kind == "exhaust":
                exc = UsageLimit("simulated: usage limit reached", now() + dt.timedelta(hours=6))
            else:
                exc = NoPermission("simulated: permission denied")
        else:
            exc = None
        try:
            if exc:
                raise exc
            out = KINDS[step["kind"]](step.get("params") or {}, T["out"], op)
        except UsageLimit as e:
            write([{"act": "status", "op": op, "pool": cfg["operators"][op].get("pool"), "state": "exhausted",
                    "until": iso(e.until), "source": str(e)[:160], "t": iso(now())},
                   {"act": "release", "task": task, "op": op, "lease": lease, "t": iso(now()),
                    "why": f"usage limit at step {i + 1}; checkpoint = step {i}"}], task, op, lease)
            print(f"{op}: exhausted at step {i + 1}; released with checkpoint at step {i}")
            return "exhausted"
        except NoPermission as e:
            if step.get("optional"):
                write([{"act": "fail", "task": task, "op": op, "lease": lease, "step": i, "class": "permission",
                        "error": str(e)[:200], "t": iso(now())}], task, op, lease)
                print(f"{op}: permission failure on optional step {i + 1}; held for another operator")
                return "permission"
            write([{"act": "fail", "task": task, "op": op, "lease": lease, "step": i, "class": "permission",
                    "error": str(e)[:200], "t": iso(now())}], task, op, lease)
            print(f"{op}: permission failure at step {i + 1}: {e}")
            return "permission"
        except Exception as e:  # noqa: BLE001 - any other step error is recorded, the lease is given back
            write([{"act": "fail", "task": task, "op": op, "lease": lease, "step": i, "class": "error",
                    "error": f"{type(e).__name__}: {e}"[:200], "t": iso(now())}], task, op, lease)
            print(f"{op}: step {i + 1} failed: {type(e).__name__}: {str(e)[:120]}")
            return "error"
        write([{"act": "step", "task": task, "op": op, "lease": lease, "step": i, "name": step["name"],
                "out": out, "out_sha": digest(out), "effect": step.get("effect"), "t": iso(now())}],
              task, op, lease, step_index=i, effect=step.get("effect"))
        print(f"{op}: step {i + 1}/{len(T['spec']['steps'])} {step['name']} checkpointed")
        done_steps += 1
        if max_steps and done_steps >= max_steps:
            write([{"act": "release", "task": task, "op": op, "lease": lease, "t": iso(now()),
                    "why": "max steps for this run"}], task, op, lease)
            return "paused"


def skip_optional(task, op, lease, i, why):
    write([{"act": "skip", "task": task, "op": op, "lease": lease, "step": i, "why": why, "t": iso(now())}],
          task, op, lease, step_index=i)


def resume(task, cfg, fault=None):
    """Continue with the best eligible operator in THIS environment; an optional step nobody here can take is
    skipped with its reason only if no operator anywhere is eligible for it."""
    env = here()
    for _ in range(8):
        S = fold(fetch()[1])
        T = S["tasks"][task]
        if T["status"] in ("done", "held"):
            print(f"{task}: {T['status']}")
            return T["status"]
        step, ok, no = route(task, S, cfg)
        runners = [o for o, op in cfg["operators"].items() if op.get("env") == env
                   and not blockers(o, op, {"needs": {}}, T, S, now(), cfg)]
        if step is None and runners:  # every step is checkpointed; only the finish is left
            r = execute(task, runners[0], cfg)
            if r == "done":
                return r
            continue
        local = [o for o in ok if cfg["operators"][o].get("env") == env]
        if not local:
            if step and step.get("optional") and not ok:
                runner = runners[0] if runners else None
                if runner:
                    lease = claim(task, runner, cfg, purpose="skip")
                    skip_optional(task, runner, lease, T["step"] + 1,
                                  "no eligible operator: " + "; ".join(f"{n}: {b[0]}" for n, b in no)[:300])
                    print(f"{runner}: skipped optional step {step['name']} (no eligible operator)")
                    continue
            print(f"{task}: no eligible operator in {env} for step {step['name'] if step else '-'}; eligible "
                  f"elsewhere: {ok or 'none'}")
            return "waiting"
        r = execute(task, local[0], cfg, fault=fault)
        if r in ("done", "exhausted", "crashed") or (r == "error" and not (step or {}).get("optional")):
            return r
    return "waiting"


# ---------------------------------------------------------------- pilot + evidence
def pilot_spec(commit, chunk=48, models=("openai/gpt-4.1-mini", "openai/gpt-4o-mini", "microsoft/Phi-4-mini-instruct")):
    names = git("ls-tree", "-r", "--name-only", commit, "--", "episodes").stdout.split()
    paths = sorted(p for p in names if p.endswith(".json"))
    steps = [{"name": f"hash-{n + 1}", "kind": "hash", "needs": {"caps": ["git", "python"]},
              "params": {"commit": commit, "paths": paths[j:j + chunk]}}
             for n, j in enumerate(range(0, len(paths), chunk))]
    steps.append({"name": "combine", "kind": "combine", "needs": {"caps": ["python"]}})
    steps.append({"name": "ai-summary", "kind": "llm", "optional": True, "needs": {"caps": ["llm-api"]},
                  "params": {"models": list(models)}})
    return {"purpose": "NON-PRODUCTION pilot: SHA-256 manifest of episodes/*.json at a pinned commit; no upload, "
                       "no publication, no spending", "perms": ["ledger"], "input": digest([commit, paths]),
            "steps": steps, "auto_resume": True}


def verify(task):
    S = fold(fetch()[1])
    T = S["tasks"][task]
    problems, lease, holder, last = [], 0, None, -1
    for r in T["history"][1:]:
        a = r["act"]
        if a == "claim":
            if r["lease"] != lease + 1:
                problems.append(f"lease jumped {lease} -> {r['lease']}")
            lease, holder = r["lease"], r["op"]
        elif a in ("step", "skip", "fail", "release", "done"):
            if r.get("lease") != lease or r.get("op") != holder:
                problems.append(f"{a} by {r.get('op')} lease {r.get('lease')} while {holder} held {lease}")
            if a in ("step", "skip"):
                if r["step"] != last + 1:
                    problems.append(f"step {r['step'] + 1} after {last + 1}")
                last = r["step"]
            if a in ("release", "fail", "done"):
                holder = None
    steps = T["spec"]["steps"]
    recomputed, outs = {}, {}
    for i, st in enumerate(steps):
        if st["kind"] == "llm":
            continue
        outs[str(i)] = KINDS[st["kind"]](st.get("params") or {}, outs, "verify")
        recomputed[str(i)] = digest(outs[str(i)]) == digest(T["out"].get(str(i)) or {})
    llm = T["out"].get(str(len(steps) - 1)) or {}
    return {"task": task, "status": T["status"], "leases": lease, "invariants_ok": not problems,
            "problems": problems, "steps_match_recomputation": recomputed,
            "result": T.get("result"), "result_matches": T.get("result") == outs.get(str(len(steps) - 2)),
            "ai_step": llm, "operators": [(r["act"], r.get("op"), r.get("step"), r.get("lease"), r["t"])
                                          for r in T["history"] if r["act"] != "open"]}


def heartbeat(cfg, t=None, alerts=None):
    """Deterministic, no AI: (1) each expected scheduled job has a log line in ops-alerts.jsonl for its most recent
    due day (today once its deadline has passed, else yesterday); (2) handoff tasks whose lease expired or that were
    released are reported, and auto_resume tasks an operator in github-actions can take are listed for dispatch."""
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    t = t or now()
    local = t.astimezone(et)
    seen = {}
    path = Path(alerts or ROOT / "content" / "learn" / "ops-alerts.jsonl")
    for line in (path.read_text().splitlines() if path.exists() else []):
        try:
            r = json.loads(line)
            seen.setdefault(r["job"].split()[0], set()).add(dt.datetime.fromisoformat(r["at"]).astimezone(et).date())
        except (ValueError, KeyError, TypeError):
            continue
    problems, resumable = [], []
    for j in cfg.get("expected_jobs", []):
        hh, mm = map(int, j["by"].split(":"))
        due = local.date() if (local.hour, local.minute) >= (hh, mm) else local.date() - dt.timedelta(days=1)
        if due not in seen.get(j["job"], set()):
            problems.append({"level": "critical", "what": f"{j['job']} has no log line for {due} (due by {j['by']} ET; "
                                                          f"the operator may be out of usage or offline)"})
    try:
        S = fold(fetch()[1])
    except Refused as e:
        S = {"tasks": {}}
        problems.append({"level": "warn", "what": f"handoff ledger unreadable: {e}"})
    for k, T in S["tasks"].items():
        if T["status"] in ("done",) or lease_live(T, cfg, t):
            continue
        if T["status"] == "held":
            problems.append({"level": "critical", "what": f"handoff task {k} is HELD after {len(T['fails'])} failures"})
            continue
        step, ok, _no = route(k, S, cfg, t)
        gha = [o for o in ok if cfg["operators"][o].get("env") == "github-actions"]
        if T["spec"].get("auto_resume") and (gha or step is None or step.get("optional")):
            resumable.append(k)
        else:
            problems.append({"level": "critical", "what": f"handoff task {k} stalled before step {T['step'] + 2} "
                                                          f"(eligible now: {', '.join(ok) or 'none'})"})
    return {"t": iso(t), "mode": "heartbeat", "problems": problems, "ok": not problems, "resumable": resumable}


def dispatch(task, repo, token, api=None):
    from studio import monitor
    api = api or monitor.gh
    api("POST", f"/repos/{repo}/actions/workflows/handoff-resume.yml/dispatches", token,
        {"ref": "main", "inputs": {"task": task}})


def status(task=None):
    S = fold(fetch()[1])
    for k, T in S["tasks"].items():
        if task and k != task:
            continue
        print(f"{k}: {T['status']} | lease {T['lease']} {T['holder'] or ''} | step {T['step'] + 1}/"
              f"{len(T['spec']['steps'])} | last {T['seen']}")
    for op, s in S["ops"].items():
        print(f"  operator {op}: {s['state']} until {s.get('until') or '-'} ({s.get('source', '')[:60]})")


def main(argv=None):
    ap = argparse.ArgumentParser(description="operator handoff ledger (leases, checkpoints, routing)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("open-pilot")
    p.add_argument("--commit")
    p.add_argument("--task")
    p.add_argument("--chunk", type=int, default=48)
    p = sub.add_parser("route")
    p.add_argument("task")
    for name in ("run", "resume"):
        p = sub.add_parser(name)
        p.add_argument("task")
        p.add_argument("--fault")
        if name == "run":
            p.add_argument("--as", dest="op", required=True)
            p.add_argument("--max-steps", type=int)
    p = sub.add_parser("claim")  # take the lease only (a manual operator, e.g. Codex, then works and checkpoints)
    p.add_argument("task")
    p.add_argument("--as", dest="op", required=True)
    p = sub.add_parser("mark")
    p.add_argument("op")
    p.add_argument("--state", required=True, choices=["exhausted", "unreachable", "available"])
    p.add_argument("--until")
    p.add_argument("--source", required=True)
    p = sub.add_parser("status")
    p.add_argument("task", nargs="?")
    p = sub.add_parser("heartbeat")
    p.add_argument("--issue", action="store_true")
    p.add_argument("--dispatch", action="store_true")
    p.add_argument("--out")
    p = sub.add_parser("verify")
    p.add_argument("task")
    p.add_argument("--out")
    a = ap.parse_args(argv)
    cfg = config()
    try:
        if a.cmd == "open-pilot":
            commit = git("rev-parse", a.commit or "HEAD").stdout.strip()
            task = a.task or f"pilot:manifest:{commit[:10]}"
            spec = pilot_spec(commit, a.chunk)

            def check(S):
                if task in S["tasks"]:
                    raise Refused(f"{task} already exists")
            append([{"act": "open", "task": task, "by": here(), "spec": spec, "t": iso(now())}], check)
            print(f"opened {task}: {len(spec['steps'])} steps, commit {commit[:10]}")
        elif a.cmd == "route":
            S = fold(fetch()[1])
            step, ok, no = route(a.task, S, cfg)
            print(f"next step: {step['name'] if step else 'none'}")
            print("eligible (best first): " + (", ".join(ok) or "none"))
            for n, b in no:
                print(f"  not {n}: {'; '.join(b)}")
        elif a.cmd == "run":
            op = cfg["operators"].get(a.op)
            if not op:
                raise Refused(f"unknown operator {a.op}")
            if op.get("env") != here():
                raise Refused(f"{a.op} runs in {op.get('env')}, this is {here()}")
            r = execute(a.task, a.op, cfg, fault=a.fault, max_steps=a.max_steps)
            return 0 if r in ("done", "paused", "handoff", "exhausted", "crashed") else 3
        elif a.cmd == "resume":
            r = resume(a.task, cfg, fault=a.fault)
            return 0 if r in ("done", "waiting", "exhausted") else 3
        elif a.cmd == "claim":
            if cfg["operators"].get(a.op, {}).get("env") != here():
                raise Refused(f"{a.op} does not run in {here()}")
            print(f"{a.op}: lease {claim(a.task, a.op, cfg)} on {a.task}")
        elif a.cmd == "mark":
            pool = (cfg["operators"].get(a.op) or {}).get("pool")  # a shared allowance resets for every member
            append([{"act": "status", "op": a.op, "pool": pool, "state": a.state, "until": a.until,
                     "source": a.source[:200], "by": here(), "t": iso(now())}], lambda S: None)
            print(f"{a.op}: {a.state}" + (f" (shared allowance {pool})" if pool else ""))
        elif a.cmd == "status":
            status(a.task)
        elif a.cmd == "heartbeat":
            res = heartbeat(cfg)
            print(("OK" if res["ok"] else "PROBLEMS") + f" ({len(res['problems'])}); resumable: {res['resumable']}")
            for pr in res["problems"]:
                print(f"  [{pr['level']}] {pr['what']}")
            if a.out:
                Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
            token, repo = os.environ.get("GITHUB_TOKEN"), os.environ.get("GITHUB_REPOSITORY")
            if (a.issue or a.dispatch) and not (token and repo):
                print("no GITHUB_TOKEN/GITHUB_REPOSITORY: issue/dispatch skipped")
            elif a.issue or a.dispatch:
                from studio import monitor
                if a.issue:
                    print("issue:", monitor.sync_issue(res, "ops-heartbeat", repo, token))
                for k in (res["resumable"] if a.dispatch else []):
                    dispatch(k, repo, token)
                    print(f"dispatched handoff-resume for {k}")
        elif a.cmd == "verify":
            v = verify(a.task)
            print(json.dumps({k: v[k] for k in ("task", "status", "leases", "invariants_ok", "problems",
                                                "steps_match_recomputation", "result_matches")}, indent=1))
            if a.out:
                Path(a.out).write_text(json.dumps(v, indent=1) + "\n")
            return 0 if v["invariants_ok"] and all(v["steps_match_recomputation"].values()) else 1
    except Refused as e:
        print(f"REFUSED: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
