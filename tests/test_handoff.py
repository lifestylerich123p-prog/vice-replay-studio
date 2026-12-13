"""studio/handoff.py: an exhausted, crashed or refused operator hands its exact checkpoint to another operator, with no
repeated step, no duplicate side effect, no paid fallback and exactly one lease holder.

Runs against a local bare repo standing in for GitHub, so nothing touches the real remote or the real ledger."""
import datetime as dt
import json
import os
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

MOD = Path(__file__).resolve().parent.parent / "studio" / "handoff.py"
sys.path.insert(0, str(MOD.parent.parent))
from studio import handoff  # noqa: E402

T0 = dt.datetime(2026, 12, 13, 12, 0, tzinfo=dt.timezone.utc)
OPS = {
    "claude-main": {"kind": "ai", "pool": "claude-plan", "env": "claude-cloud", "cost": "included-subscription",
                    "state": "active", "caps": ["git", "python", "llm"], "perms": ["ledger"]},
    "claude-ops-worker": {"kind": "ai", "pool": "claude-plan", "env": "claude-cloud", "cost": "included-subscription",
                          "state": "active", "caps": ["git", "python", "llm"], "perms": ["ledger"]},
    "github-actions": {"kind": "deterministic", "env": "github-actions", "cost": "deterministic-free",
                       "state": "active", "caps": ["git", "python"], "perms": ["ledger"]},
    "github-models": {"kind": "ai", "env": "github-actions", "cost": "free-tier", "state": "active",
                      "caps": ["llm-api"], "perms": ["ledger"]},
    "metered": {"kind": "ai", "env": "elsewhere", "cost": "free-tier", "state": "active", "caps": ["llm-api"],
                "perms": ["ledger"], "needs_balance": True, "balance_ttl_h": 24},
    "paid-tool": {"kind": "ai", "env": "github-actions", "cost": "paid-credits", "state": "active",
                  "caps": ["llm-api", "git", "python"], "perms": ["ledger"]},
    "no-ledger": {"kind": "deterministic", "env": "github-actions", "cost": "deterministic-free", "state": "active",
                  "caps": ["git", "python"], "perms": []},
}


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout


@pytest.fixture
def world(tmp_path):
    origin = tmp_path / "origin.git"
    sh("git", "init", "-q", "--bare", "-b", "main", str(origin))
    seed = tmp_path / "seed"
    sh("git", "clone", "-q", str(origin), str(seed))
    for k, v in (("user.name", "t"), ("user.email", "t@t")):
        sh("git", "config", k, v, cwd=seed)
    (seed / "episodes").mkdir()
    for n in "abcde":
        (seed / "episodes" / f"{n}.json").write_text(json.dumps({"slug": n}))
    sh("git", "add", "-A", cwd=seed)
    sh("git", "commit", "-qm", "seed", cwd=seed)
    sh("git", "push", "-q", "origin", "main", cwd=seed)
    cfg = tmp_path / "operators.json"
    cfg.write_text(json.dumps({"lease_min": 20, "status_ttl_h": 12, "operators": OPS}))
    clones = {}
    for name in ("claude", "actions", "other"):
        c = tmp_path / name
        sh("git", "clone", "-q", str(origin), str(c))
        clones[name] = c
    return {"clones": clones, "cfg": cfg, "commit": sh("git", "rev-parse", "HEAD", cwd=seed).strip()}


def run(w, who, *args, env="claude-cloud", at=T0, extra=None):
    e = {**os.environ, "HANDOFF_REPO": str(w["clones"][who]), "HANDOFF_CONFIG": str(w["cfg"]), "HANDOFF_ENV": env,
         "HANDOFF_NOW": handoff.iso(at), **(extra or {})}
    e.pop("GITHUB_TOKEN", None)
    r = subprocess.run([sys.executable, str(MOD), *args], env=e, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def opened(w, task="pilot:t"):
    code, out = run(w, "claude", "open-pilot", "--commit", w["commit"], "--task", task, "--chunk", "2")
    assert code == 0, out
    return task


def ledger(w, who="other"):
    code, out = run(w, who, "verify", "pilot:t", "--out", str(w["cfg"].parent / "v.json"), env="local")
    return code, json.loads((w["cfg"].parent / "v.json").read_text())


def test_exhausted_claude_hands_exact_checkpoint_to_actions_and_models(world):
    task = opened(world)
    code, out = run(world, "claude", "run", task, "--as", "claude-main", "--fault", "exhaust:3")
    assert code == 0 and "exhausted at step 3" in out, out
    # the shared plan allowance blocks the other Claude session too: no same-pool 'fallback'
    code, out = run(world, "other", "route", task)
    assert "not claude-ops-worker: exhausted" in out and "shared allowance claude-plan" in out, out
    assert "eligible (best first): github-actions" in out, out
    assert "not paid-tool: cost 'paid-credits'" in out
    code, out = run(world, "actions", "resume", task, env="github-actions",
                    extra={"HANDOFF_LLM_STUB": "The manifest covers {n} files."})
    assert code == 0 and "DONE" in out, out
    code, v = ledger(world)
    assert code == 0 and v["invariants_ok"] and v["result_matches"], v
    assert all(v["steps_match_recomputation"].values())
    steps = [(op, s) for act, op, s, _lease, _t in v["operators"] if act == "step"]
    assert steps == [("claude-main", 0), ("claude-main", 1), ("github-actions", 2), ("github-actions", 3),
                     ("github-models", 4)], steps  # every step exactly once, resumed at the exact checkpoint
    assert v["ai_step"]["check"] is True and v["leases"] == 3


def test_crash_keeps_lease_until_expiry_then_takeover_fences_the_old_holder(world, monkeypatch):
    task = opened(world)
    code, out = run(world, "claude", "run", task, "--as", "claude-main", "--fault", "crash:2")
    assert "simulated crash" in out
    code, out = run(world, "actions", "resume", task, env="github-actions", at=T0 + dt.timedelta(minutes=5))
    assert "leased to claude-main" in out, out  # live lease: no simultaneous execution
    code, out = run(world, "actions", "resume", task, env="github-actions", at=T0 + dt.timedelta(minutes=30),
                    extra={"HANDOFF_LLM_STUB": "{n} files"})
    assert code == 0 and "DONE" in out, out
    # the crashed process comes back and tries to write its step with the old lease: fenced out
    monkeypatch.setattr(handoff, "ROOT", world["clones"]["claude"])
    monkeypatch.setattr(handoff, "CONFIG", world["cfg"])
    with pytest.raises(handoff.Refused, match="stale lease"):
        handoff.write([{"act": "step", "task": task, "op": "claude-main", "lease": 1, "step": 1, "out": {},
                        "t": handoff.iso(T0)}], task, "claude-main", 1, step_index=1)
    code, v = ledger(world)
    assert v["invariants_ok"] and v["result_matches"]


def test_concurrent_claims_exactly_one_wins(world):
    for i in range(3):
        task = opened(world, f"pilot:race-{i}")
        with ThreadPoolExecutor(2) as ex:
            a = ex.submit(run, world, "claude", "claim", task, "--as", "claude-main")
            b = ex.submit(run, world, "actions", "claim", task, "--as", "github-actions", env="github-actions")
            codes = sorted([a.result()[0], b.result()[0]])
        assert codes == [0, 1], (a.result(), b.result())


def test_unavailable_until_reset_then_routable_again(world):
    task = opened(world)
    until = handoff.iso(T0 + dt.timedelta(hours=2))
    assert run(world, "other", "mark", "claude-main", "--state", "exhausted", "--until", until,
               "--source", "429 usage_limit_reached")[0] == 0
    code, out = run(world, "claude", "claim", task, "--as", "claude-main")
    assert code == 1 and "exhausted" in out, out
    code, out = run(world, "claude", "claim", task, "--as", "claude-main", at=T0 + dt.timedelta(hours=3))
    assert code == 0, out


def test_marking_available_resets_the_shared_allowance_for_every_member(world):
    task = opened(world)
    assert run(world, "claude", "run", task, "--as", "claude-main", "--fault", "exhaust:1")[0] == 0
    code, out = run(world, "claude", "claim", task, "--as", "claude-ops-worker")
    assert code == 1 and "shared allowance" in out, out  # the pool blocks the other Claude session too
    assert run(world, "other", "mark", "claude-main", "--state", "available", "--source", "weekly reset")[0] == 0
    code, out = run(world, "claude", "claim", task, "--as", "claude-ops-worker")
    assert code == 0, out


def test_stale_balance_and_paid_operators_are_never_routed(world):
    task = opened(world)
    for _ in range(3):  # advance to the optional AI step
        pass
    S = {"tasks": {}, "ops": {}, "effects": {}, "rows": []}
    T = {"spec": {"perms": ["ledger"], "steps": []}, "step": -1, "fails": []}
    step = {"needs": {"caps": ["llm-api"], "units": 5}}
    cfg = {"status_ttl_h": 12}
    stale = {"act": "status", "op": "metered", "state": "available", "t": handoff.iso(T0),
             "balance": {"value": 100, "read_at": handoff.iso(T0 - dt.timedelta(hours=30))}}
    S["ops"]["metered"] = stale
    assert any("UNVERIFIED" in b for b in handoff.blockers("metered", OPS["metered"], step, T, S, T0, cfg))
    S["ops"]["metered"] = {**stale, "balance": {"value": 100, "read_at": handoff.iso(T0)}}
    assert handoff.blockers("metered", OPS["metered"], step, T, S, T0, cfg) == []
    S["ops"]["metered"] = {**stale, "balance": {"value": 2, "read_at": handoff.iso(T0)}}
    assert any("below" in b for b in handoff.blockers("metered", OPS["metered"], step, T, S, T0, cfg))
    assert any("zero additional spending" in b for b in handoff.blockers("paid-tool", OPS["paid-tool"], step, T, S,
                                                                          T0, cfg))
    assert any("missing permission ledger" in b for b in handoff.blockers("no-ledger", OPS["no-ledger"],
                                                                           {"needs": {}}, T, S, T0, cfg))
    assert task


def test_permission_failure_is_not_retried_and_optional_step_is_skipped(world):
    task = opened(world)
    code, out = run(world, "actions", "resume", task, env="github-actions", extra={"HANDOFF_LLM_STUB": "deny"})
    assert code == 0 and "permission failure on optional step 5" in out and "DONE" in out, out
    code, v = ledger(world)
    acts = [(act, op) for act, op, *_ in v["operators"]]
    assert acts.count(("fail", "github-models")) == 1, acts  # one attempt, no automatic retry
    assert ("skip", "github-actions") in acts and v["invariants_ok"] and v["result_matches"]
    code, out = run(world, "actions", "resume", task, env="github-actions")
    assert "done" in out  # a finished task is never run again


def test_side_effect_key_recorded_once(world, monkeypatch):
    monkeypatch.setattr(handoff, "ROOT", world["clones"]["claude"])
    monkeypatch.setattr(handoff, "CONFIG", world["cfg"])
    monkeypatch.setenv("HANDOFF_ENV", "claude-cloud")
    monkeypatch.setenv("HANDOFF_NOW", handoff.iso(T0))
    cfg = handoff.config()
    for task in ("fx:a", "fx:b"):
        spec = {"perms": ["ledger"], "steps": [{"name": "upload", "kind": "combine", "effect": "upload:demo"}]}
        handoff.append([{"act": "open", "task": task, "spec": spec, "t": handoff.iso(T0)}], lambda S: None)
    lease = handoff.claim("fx:a", "claude-main", cfg)
    handoff.write([{"act": "step", "task": "fx:a", "op": "claude-main", "lease": lease, "step": 0, "out": {},
                    "effect": "upload:demo", "t": handoff.iso(T0)}], "fx:a", "claude-main", lease, step_index=0,
                  effect="upload:demo")
    lease_b = handoff.claim("fx:b", "claude-main", cfg)
    with pytest.raises(handoff.Refused, match="already recorded"):
        handoff.write([{"act": "step", "task": "fx:b", "op": "claude-main", "lease": lease_b, "step": 0, "out": {},
                        "effect": "upload:demo", "t": handoff.iso(T0)}], "fx:b", "claude-main", lease_b,
                      step_index=0, effect="upload:demo")
    with pytest.raises(handoff.Refused, match="out of order"):
        handoff.write([{"act": "step", "task": "fx:a", "op": "claude-main", "lease": lease, "step": 0, "out": {},
                        "t": handoff.iso(T0)}], "fx:a", "claude-main", lease, step_index=0)


def test_real_config_never_routes_paid_or_excluded_operators():
    cfg = json.loads((MOD.parent.parent / "config" / "operators.json").read_text())
    for name, op in cfg["operators"].items():
        if op["cost"] not in handoff.FREE_COSTS:
            assert op["state"] != "active", name
        assert not {k for k in op if any(w in k.lower() for w in ("key", "token", "secret", "password"))}, name
    assert cfg["operators"]["claude-main"]["pool"] == cfg["operators"]["claude-ops-worker"]["pool"]


def test_heartbeat_flags_missed_jobs_and_lists_stalled_auto_resume_tasks(world, tmp_path, monkeypatch):
    task = opened(world)
    assert run(world, "claude", "run", task, "--as", "claude-main", "--fault", "exhaust:2")[0] == 0
    monkeypatch.setattr(handoff, "ROOT", world["clones"]["other"])
    alerts = tmp_path / "alerts.jsonl"
    alerts.write_text(json.dumps({"at": "2026-12-13T02:40:00-05:00", "job": "nightly-prep", "by": "worker"}) + "\n"
                      + json.dumps({"at": "2026-12-12T03:50:00-05:00", "job": "publish-run", "by": "worker"}) + "\n")
    cfg = {"lease_min": 20, "status_ttl_h": 12, "operators": OPS,
           "expected_jobs": [{"job": "nightly-prep", "by": "04:30"}, {"job": "publish-run", "by": "05:30"}]}
    res = handoff.heartbeat(cfg, t=T0 + dt.timedelta(minutes=5), alerts=alerts)  # 7:05 AM ET Dec 13
    whats = " | ".join(p["what"] for p in res["problems"])
    assert "publish-run has no log line for 2026-12-13" in whats and "nightly-prep" not in whats, whats
    assert res["resumable"] == [task]  # released by the exhausted operator; github-actions can take it
    early = handoff.heartbeat(cfg, t=dt.datetime(2026, 12, 13, 8, 0, tzinfo=dt.timezone.utc), alerts=alerts)
    assert not any("publish-run" in p["what"] for p in early["problems"])  # 3 AM ET: checks Dec 12, which ran


class _FakeResp:
    def __init__(self, raw, status=200, ctype="text/html"):
        self.raw, self.status, self.headers = raw, status, {"content-type": ctype}

    def read(self):
        return self.raw

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class _FakeOpener:
    def __init__(self, replies):
        self.replies, self.seen = list(replies), []

    def open(self, req, timeout=None):
        self.seen.append((req.get_method(), json.loads(req.data)["model"], req.get_header("X-github-api-version")))
        return self.replies.pop(0)


def test_github_models_non_json_reply_is_diagnosed_and_next_model_tried(monkeypatch):
    ok = json.dumps({"choices": [{"message": {"content": " 184 files "}}]}).encode()
    fake = _FakeOpener([_FakeResp(b"")] * 3 + [_FakeResp(b"<html>login</html>")] * 3
                       + [_FakeResp(ok, ctype="application/json")])
    monkeypatch.setenv("GITHUB_TOKEN", "test-only-not-a-token")
    monkeypatch.setattr(handoff, "_gh_models_call", lambda tok, prompt, model, version=None,
                        _o=handoff._gh_models_call: _o(tok, prompt, model, opener=fake, version=version))
    model, text = handoff.llm_github_models("count", ["m1", "m2", "m3"])
    assert (model, text) == ("m3", "184 files")
    assert [s[:2] for s in fake.seen] == [("POST", "m1")] * 3 + [("POST", "m2")] * 3 + [("POST", "m3")]
    assert [s[2] for s in fake.seen[:3]] == ["2026-03-10", "2022-11-28", None]  # each API version, then none
    fake = _FakeOpener([_FakeResp(b"")] * 6)
    with pytest.raises(RuntimeError) as e:
        handoff.llm_github_models("count", ["m1", "m2"])
    assert "HTTP 200 text/html, 0 bytes" in str(e.value)


def test_redirect_keeps_the_post_body_only_for_models_hosts():
    h = handoff._KeepPost()
    req = urllib.request.Request(handoff.GM_URL, data=b"{}", method="POST")
    again = h.redirect_request(req, None, 302, "Found", {}, "https://models.github.ai/inference/v2")
    assert again.get_method() == "POST" and again.data == b"{}"
    assert h.redirect_request(req, None, 302, "Found", {}, "https://example.com/login") is None
