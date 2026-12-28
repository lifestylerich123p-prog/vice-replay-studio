"""Saved agent runs (.claude/workflows): small agent types only, refused bad input, and an agent that never answered is
never counted as a pass. The scripts run here for real, with a pretend agent()."""
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FLOWS = sorted((ROOT / ".claude" / "workflows").glob("*.js"))
SMALL = {"claude-code-toolkit:reviewer", "claude-code-toolkit:planner"}  # stand-ins with a short tool list
node = pytest.mark.skipif(not shutil.which("node"), reason="node not installed")

HARNESS = """
const fs = require('fs'); const [, , file, input] = process.argv; const { args, replies } = JSON.parse(input);
const calls = [], said = [], src = fs.readFileSync(file, 'utf8').replace('export const meta', 'const meta');
const agent = async (prompt, o) => { calls.push({ type: o.agentType, effort: o.effort, label: o.label, prompt });
  const r = replies[o.agentType] !== undefined ? replies[o.agentType] : replies[o.label];
  if (r && r.error) throw Error(r.error); return r === undefined ? null : r; };
const parallel = ts => Promise.all(ts.map(t => t().catch(() => null)));
const F = Object.getPrototypeOf(async () => {}).constructor;
new F('args', 'agent', 'parallel', 'phase', 'log', src)(args, agent, parallel, () => {}, m => said.push(m))
  .then(out => console.log(JSON.stringify({ out, calls, said })), e => console.log(JSON.stringify({ refused: e.message, calls })));
"""


def play(name, args, replies=None):
    p = subprocess.run(["node", "-e", HARNESS.replace("process.argv", "['', '', ...process.argv.slice(1)]"),
                        str(ROOT / ".claude" / "workflows" / f"{name}.js"), json.dumps({"args": args, "replies": replies or {}})],
                       capture_output=True, text=True, timeout=60)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)


def test_only_small_agent_types_are_started():
    assert FLOWS
    for f in FLOWS:
        s = f.read_text()
        assert len(re.findall(r"\bagent\(", s)) == 1 and "agentType: t" in s, f.name
        types = set(re.findall(r"run\('([^']+)'", s))
        assert types, f.name
        for t in types:
            head = (ROOT / ".claude" / "agents" / f"{t}.md").read_text().split("---")[1]
            assert "tools:" in head and "maxTurns:" in head
        assert set(re.findall(r"'(claude-code-toolkit:[a-z]+)'", s)) <= SMALL
        assert f"name: '{f.stem}'" in s


def test_the_two_small_agents_skip_the_long_rule_file_and_know_where_it_is():
    for f in (ROOT / ".claude" / "agents").glob("*.md"):
        s = f.read_text()
        small = f.stem in ("vr-checker", "vr-researcher")
        assert ("omitClaudeMd: true" in s) == small, f.name  # directors must keep the channel rules
        assert not small or ("CLAUDE.md is not loaded for you" in s and "Read only" in s)


ITEM = [{"name": "one", "what": "studio/x.py"}]
OK = {"checks": [{"n": 1, "result": "PASS", "evidence": "x.py:1"}], "findings": [], "not_checked": []}
BAD = {"where": "x.py:2", "problem": "p", "evidence": "e", "severity": "blocker", "fix": "f"}


@node
@pytest.mark.parametrize("name, args", [
    ("vr-review", None), ("vr-review", {"items": [], "checks": ["c"]}), ("vr-review", {"items": ITEM}),
    ("vr-review", {"items": ITEM * 7, "checks": ["c"]}), ("vr-review", {"items": ITEM * 2, "checks": ["c"]}),
    ("vr-facts", {}), ("vr-facts", {"claims": [{"id": "a"}]}),
    ("vr-facts", {"claims": [{"id": str(i), "claim": "c"} for i in range(25)]})])
def test_bad_input_is_refused_before_any_agent_starts(name, args):
    r = play(name, args)
    assert r.get("refused", "").startswith(name) and r["calls"] == []


@node
def test_a_review_without_an_answer_is_not_a_pass():
    full = play("vr-review", {"items": ITEM, "checks": ["c"]})
    r = full["out"]
    assert "0 of 1 reviewed" in full["said"][-1] and r["reviewed"] == [] and "NOT REVIEWED" in r["not_checked"][0]
    half = {**OK, "checks": [{"n": 1, "result": "UNKNOWN", "evidence": "-"}]}
    assert "UNKNOWN 1. c" in play("vr-review", {"items": ITEM, "checks": ["c"]}, {"one": half})["out"]["not_checked"][0]


@node
def test_serious_findings_get_one_second_look_and_only_disproved_ones_go():
    say = lambda v: {"one": {**OK, "findings": [BAD]}, "refute": v}
    r = play("vr-review", {"items": ITEM, "checks": ["c"]}, say({"verdicts": [{"id": 0, "verdict": "WRONG", "evidence": "x.py:9"}]}))
    assert r["out"]["stands"] == [] and len(r["out"]["disproved"]) == 1 and len(r["calls"]) == 2
    for v in (None, {"verdicts": []}, {"verdicts": [{"id": 0, "verdict": "UNSURE", "evidence": "?"}]}):
        assert len(play("vr-review", {"items": ITEM, "checks": ["c"]}, say(v))["out"]["stands"]) == 1
    assert len(play("vr-review", {"items": ITEM, "checks": ["c"]}, {"one": OK})["calls"]) == 1  # nothing found = no second agent
    failed = {**OK, "checks": [{"n": 1, "result": "FAIL", "evidence": "e"}]}
    minor = {**failed, "findings": [{**BAD, "severity": "minor"}]}
    for answer in (failed, minor):  # a failed check never hides behind another finding
        assert play("vr-review", {"items": ITEM, "checks": ["c"]}, {"one": answer})["out"]["failed_checks"][0]["what"] == "c"
    lost = play("vr-review", {"items": ITEM, "checks": ["c"]}, say({"error": "usage limit"}))["out"]["stands"]
    assert lost[0]["second_look"] == "NOT RE-CHECKED"  # a finished review survives a failed second look


@node
def test_a_criterion_nobody_answered_is_listed():
    r = play("vr-review", {"items": ITEM, "checks": ["c", "d"]}, {"one": OK})["out"]
    assert r["not_checked"] == ["one: UNKNOWN 2. d"]


@node
def test_a_session_without_our_types_uses_the_small_stand_in_and_nothing_bigger():
    gone = {"error": "agent type 'vr-checker' not found"}
    r = play("vr-review", {"items": ITEM, "checks": ["c"]}, {"vr-checker": gone, "claude-code-toolkit:reviewer": OK})
    assert [c["type"] for c in r["calls"]] == ["vr-checker", "claude-code-toolkit:reviewer"] and r["out"]["reviewed"] == ["one"]
    other = play("vr-review", {"items": ITEM, "checks": ["c"]}, {"vr-checker": {"error": "usage limit"}})
    assert [c["type"] for c in other["calls"]] == ["vr-checker"] and other["out"]["reviewed"] == []


@node
def test_facts_missing_and_one_site_answers_are_marked():
    src = lambda site: {"url": f"https://{site}/a", "site": site, "quote": "exact words here"}
    ans = lambda i, sites: {"id": i, "verdict": "CONFIRMED", "sources": [src(s) for s in sites], "safe_wording": "", "disagreement": ""}
    r = play("vr-facts", {"claims": [{"id": i, "claim": i} for i in "abc"]},
             {"claims 1-3": {"claims": [ans("a", ["x.com", "y.com"]), ans("b", ["x.com", "www.x.com"])]}})
    a, b, c = r["out"]["claims"]
    relabelled = ans("a", ["x.com"])
    relabelled["sources"].append({**src("www.x.com"), "site": "X Magazine"})
    got = play("vr-facts", {"claims": [{"id": i, "claim": i} for i in "ab"]}, {"claims 1-2": {"claims": [relabelled, ans("b", [])]}})
    assert got["out"]["claims"][0]["one_site"] is True and got["out"]["claims"][1]["verdict"] == "NOT_CHECKED"
    assert a["one_site"] is False and b["one_site"] is True and c["verdict"] == "NOT_CHECKED"
    assert len(play("vr-facts", {"claims": [{"id": str(i), "claim": "c"} for i in range(13)]})["calls"]) == 3
