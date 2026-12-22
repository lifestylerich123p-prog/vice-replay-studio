"""studio/everygen_claim.py: two chats can never both hold (and spend on) the same Everygen job.

Runs against a local bare repo standing in for GitHub, so nothing touches the real remote."""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

MOD = Path(__file__).resolve().parent.parent / "studio" / "everygen_claim.py"
MAIN, SPANISH = "cse_01CJRsWP9GjYTirqgQXefGyG", "cse_01CJRsWQE1kt7hsB4ZMNfXcZ"


def sh(*args, cwd=None):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True)


@pytest.fixture
def chats(tmp_path):
    """A bare 'GitHub' with a main branch and two clones: the main chat and the Spanish chat."""
    origin = tmp_path / "origin.git"
    sh("git", "init", "-q", "--bare", "-b", "main", str(origin))
    seed = tmp_path / "seed"
    sh("git", "clone", "-q", str(origin), str(seed))
    for k, v in (("user.name", "t"), ("user.email", "t@t")):
        sh("git", "config", k, v, cwd=seed)
    (seed / "README").write_text("x")
    sh("git", "add", "README", cwd=seed)
    sh("git", "commit", "-qm", "seed", cwd=seed)
    sh("git", "push", "-q", "origin", "main", cwd=seed)
    out = {}
    for name in ("main", "es"):
        c = tmp_path / name
        sh("git", "clone", "-q", str(origin), str(c))
        for k, v in (("user.name", name), ("user.email", f"{name}@t")):
            sh("git", "config", k, v, cwd=c)
        out[name] = c
    out["seed"] = seed
    return out


def run(clone, session, *args, stdin=None):
    if args and args[0] == "claim" and "--balance-now" not in args and "--no-balance" not in args:
        args = (*args, "--balance-now", "500")  # Phase 4: paid claims carry a fresh provider reading
    args = tuple(x for x in args if x != "--no-balance")
    if args and args[0] == "claim" and "--purpose" not in args and "--bare" not in args:
        args = (*args, "--episode", "test-ep", "--asset", "test-asset", "--purpose", "production",
                "--justify", "test", "--authorization", "test fixture")  # Nov 30: paid claims carry attribution
    args = tuple(x for x in args if x != "--bare")
    env = {**os.environ, "EVERYGEN_CLAIM_REPO": str(clone), "CLAUDE_CODE_REMOTE_SESSION_ID": session}
    r = subprocess.run([sys.executable, str(MOD), *args], env=env, capture_output=True, text=True, input=stdin)
    return r.returncode, r.stdout + r.stderr


def hook(clone, session, tool="mcp__Everygen__generate_voiceover_batch"):
    return run(clone, session, "hook", stdin=json.dumps({"tool_name": tool, "tool_input": {}}))[0]


def test_second_chat_is_refused(chats):
    code, out = run(chats["main"], MAIN, "claim", "voice:gta6-x:es", "--credits", "5", "--what", "5 lines")
    assert code == 0, out
    code, out = run(chats["es"], SPANISH, "claim", "voice:gta6-x:es", "--credits", "5", "--what", "5 lines")
    assert code == 1 and "CLAIMED by main chat" in out


def test_race_exactly_one_wins(chats):
    for i in range(4):
        job = f"voice:race-{i}:es"
        with ThreadPoolExecutor(2) as ex:
            a = ex.submit(run, chats["main"], MAIN, "claim", job, "--credits", "5", "--what", "race")
            b = ex.submit(run, chats["es"], SPANISH, "claim", job, "--credits", "5", "--what", "race")
            codes = sorted([a.result()[0], b.result()[0]])
        assert codes == [0, 1], (a.result(), b.result())


def test_existing_voice_on_another_branch_blocks(chats):
    seed = chats["seed"]
    sh("git", "checkout", "-qb", "claude/spanish-launch", cwd=seed)
    d = seed / "media/voice/gta6-bb/es"
    d.mkdir(parents=True)
    (d / "seg1.wav").write_bytes(b"RIFF")
    sh("git", "add", "-A", cwd=seed)
    sh("git", "commit", "-qm", "voice", cwd=seed)
    sh("git", "push", "-q", "origin", "claude/spanish-launch", cwd=seed)
    code, out = run(chats["main"], MAIN, "claim", "voice:gta6-bb:es", "--credits", "5", "--what", "x")
    assert code == 1 and "already exists" in out
    code, out = run(chats["main"], MAIN, "claim", "voice:gta6-bb:es", "--credits", "1", "--what", "x",
                    "--again", "seg3 glitched")
    assert code == 0, out


def test_done_blocks_repeat_and_release_frees(chats):
    assert run(chats["es"], SPANISH, "claim", "image:thumb-a", "--credits", "2", "--what", "thumb")[0] == 0
    assert run(chats["es"], SPANISH, "done", "image:thumb-a", "--credits", "2", "--balance", "82")[0] == 0
    code, out = run(chats["main"], MAIN, "claim", "image:thumb-a", "--credits", "2", "--what", "thumb")
    assert code == 1 and "already DONE by Spanish chat" in out
    assert run(chats["main"], MAIN, "claim", "image:thumb-b", "--credits", "2", "--what", "b")[0] == 0
    code, out = run(chats["es"], SPANISH, "release", "image:thumb-b", "--reason", "not mine")
    assert code == 1 and "claimed by main chat" in out
    assert run(chats["main"], MAIN, "release", "image:thumb-b", "--reason", "script changed")[0] == 0
    assert run(chats["es"], SPANISH, "claim", "image:thumb-b", "--credits", "2", "--what", "b")[0] == 0


def test_hook_needs_a_fresh_claim_from_this_chat(chats):
    assert hook(chats["main"], MAIN) == 2                      # no claim: blocked
    assert hook(chats["main"], MAIN, "mcp__Everygen__download_video") == 0  # free tool: not gated
    assert run(chats["main"], MAIN, "claim", "voice:hk:es", "--credits", "5", "--what", "x")[0] == 0
    assert hook(chats["main"], MAIN) == 0                      # claimed: allowed
    assert hook(chats["main"], SPANISH) == 2                   # another chat's claim file doesn't count
    local = chats["main"] / ".claude" / "everygen-claim.local.json"
    data = json.loads(local.read_text())
    data["jobs"] = {k: "2026-01-01T00:00:00Z" for k in data["jobs"]}
    local.write_text(json.dumps(data))
    assert hook(chats["main"], MAIN) == 2                      # stale: blocked
    assert run(chats["main"], MAIN, "claim", "voice:hk:es", "--credits", "5", "--what", "x")[0] == 0  # own re-claim
    assert run(chats["main"], MAIN, "done", "voice:hk:es", "--credits", "5", "--balance", "79")[0] == 0
    assert hook(chats["main"], MAIN) == 2                      # done: the next spend needs a new claim


def test_list_shows_both_chats(chats):
    run(chats["main"], MAIN, "claim", "voice:l1:es", "--credits", "5", "--what", "one")
    run(chats["es"], SPANISH, "claim", "voice:l2:es", "--credits", "4", "--what", "two")
    code, out = run(chats["main"], MAIN, "list")
    assert code == 0 and "voice:l1:es" in out and "voice:l2:es" in out and "Spanish chat" in out


def test_settings_hook_gates_the_same_tools():
    """The hook's matcher in .claude/settings.json and the module's matcher must stay identical (Dec 22, audit OPS-2:
    the matcher now sends EVERY Everygen tool to the hook, which allows only the checked-free list)."""
    import re
    root = MOD.parent.parent
    hook_cfg = json.loads((root / ".claude" / "settings.json").read_text())["hooks"]["PreToolUse"]
    matcher = next(h["matcher"] for h in hook_cfg if "everygen_claim" in h["hooks"][0]["command"])
    src = MOD.read_text()
    assert f'HOOK_MATCHER = "{matcher}"' in src
    for tool in [*PAID_TOOLS, "mcp__Everygen__generate_voiceover", "mcp__Everygen__a_tool_added_next_year",
                 "mcp__claude_ai_Everygen__edit_media", "mcp__Everygen__get_credit_balance"]:
        assert re.search(matcher, tool), tool                   # the hook sees every Everygen call
    assert not re.search(matcher, "mcp__Google_Drive__search_files")


# Dec 22 (audit OPS-2): each of these costs credits (per its own tool description) and ran with no claim before.
PAID_TOOLS = ["mcp__Everygen__" + t for t in (
    "edit_media", "design_voice", "restyle_media", "export_edit", "analyze_video", "measure_video", "cut_and_caption",
    "preview_edit", "browse_social", "read_post", "read_new_comments", "ask_video", "generate_voiceover")]


def test_deny_by_default_blocks_every_credit_tool_without_a_claim(chats):
    for tool in PAID_TOOLS + ["mcp__Everygen__brand_new_tool", "mcp__claude_ai_Everygen__export_edit",
                              "mcp__plugin_everygen_everygen__restyle_media"]:
        assert hook(chats["main"], MAIN, tool) == 2, tool
    assert run(chats["main"], MAIN, "claim", "video:ops2:x", "--credits", "2", "--what", "x")[0] == 0
    assert hook(chats["main"], MAIN, "mcp__Everygen__export_edit") == 0   # a fresh claim lets it run


def test_free_list_runs_without_a_claim_and_other_tools_are_untouched(chats):
    sys.path.insert(0, str(MOD.parent.parent))
    from studio import everygen_claim
    for name in sorted(everygen_claim.FREE):
        assert hook(chats["main"], MAIN, "mcp__Everygen__" + name) == 0, name
    assert not (everygen_claim.FREE & {t.rsplit("__", 1)[1] for t in PAID_TOOLS})
    assert hook(chats["main"], MAIN, "mcp__Google_Drive__search_files") == 0   # not Everygen: not this hook's business


def test_hook_fails_closed_on_bad_input(chats):
    code, out = run(chats["main"], MAIN, "hook", stdin='["not", "an", "object"]')
    assert code == 2 and "BLOCKED" in out
    code, out = run(chats["main"], MAIN, "hook", stdin=json.dumps({"tool_name": 7}))
    assert code == 2 and "BLOCKED" in out


def test_account_wide_reservations_and_fresh_balance(chats):
    """Phase 4: one balance for all projects; a claim needs a fresh reading and enough unreserved credits."""
    code, out = run(chats["main"], MAIN, "claim", "voice:p4:es", "--credits", "3", "--what", "x", "--no-balance")
    assert code == 1 and "fresh provider reading" in out
    # What If Arena reserves 60 of a 74 balance...
    assert run(chats["es"], SPANISH, "claim", "video:wia-1:x", "--credits", "60", "--what", "wia",
               "--project", "what-if-arena", "--balance-now", "74")[0] == 0
    # ...so Vice Replay can't also assume 74: 74 - 60 reserved - 5 buffer = 9 < 10
    code, out = run(chats["main"], MAIN, "claim", "voice:p4:es", "--credits", "10", "--what", "x", "--balance-now", "74")
    assert code == 1 and "not enough verified credits" in out
    assert run(chats["main"], MAIN, "claim", "voice:p4:es", "--credits", "9", "--what", "x", "--balance-now", "74")[0] == 0
    # a failed provider call that still charged is recorded as spent
    assert run(chats["es"], SPANISH, "failed", "video:wia-1:x", "--reason", "provider error", "--charged", "4")[0] == 0


# ---- Nov 30 (owner, "Financial efficiency improvements") ----

def test_paid_claim_needs_attribution(chats):
    code, out = run(chats["main"], MAIN, "claim", "image:fx:a", "--credits", "2", "--what", "x", "--bare")
    assert code == 1 and "--episode" in out and "--purpose" in out


def test_vice_replay_needs_owner_authorization_other_projects_keep_their_budget(chats):
    base = ("--episode", "e", "--asset", "a", "--purpose", "production", "--justify", "no free tool")
    code, out = run(chats["main"], MAIN, "claim", "image:fx:b", "--credits", "2", "--what", "x", *base)
    assert code == 1 and "no authorized paid budget" in out
    assert run(chats["main"], MAIN, "claim", "image:fx:b", "--credits", "2", "--what", "x", *base,
               "--authorization", "owner: yes, 2 credits for the thumbnail, Dec 1")[0] == 0
    assert run(chats["es"], SPANISH, "claim", "video:wia-fx:c", "--credits", "4", "--what", "x", "--project",
               "what-if-arena", *base)[0] == 0


def test_same_asset_is_refused_across_chats_and_find_sees_it(chats):
    txt = ("--content", "Está en Vice City, cerca de la costa.", "--model", "viral-adam")
    assert run(chats["main"], MAIN, "claim", "voice:fx-a:es", "--credits", "1", "--what", "x", *txt)[0] == 0
    code, out = run(chats["es"], SPANISH, "claim", "voice:fx-b:es", "--credits", "1", "--what", "x",
                    "--content", "  está en VICE CITY,  cerca de la costa. ", "--model", "Viral-Adam")
    assert code == 1 and "already exists or is being made" in out and "voice:fx-a:es" in out
    code, out = run(chats["es"], SPANISH, "find", *txt)
    assert code == 0 and "EXISTS: voice:fx-a:es" in out
    # a different model is a different asset
    assert run(chats["es"], SPANISH, "claim", "voice:fx-c:es", "--credits", "1", "--what", "x",
               "--content", "Está en Vice City, cerca de la costa.", "--model", "other")[0] == 0


def test_redo_limit_per_asset(chats):
    assert run(chats["main"], MAIN, "claim", "voice:fx-r:es", "--credits", "1", "--what", "x")[0] == 0
    assert run(chats["main"], MAIN, "done", "voice:fx-r:es", "--credits", "1", "--balance", "499")[0] == 0
    assert run(chats["main"], MAIN, "claim", "voice:fx-r:es", "--credits", "1", "--what", "x", "--again", "glitch")[0] == 0
    assert run(chats["main"], MAIN, "done", "voice:fx-r:es", "--credits", "1", "--balance", "498")[0] == 0
    code, out = run(chats["main"], MAIN, "claim", "voice:fx-r:es", "--credits", "1", "--what", "x", "--again", "again")
    assert code == 1 and "limit is 1 per asset" in out


def test_done_needs_balance_and_reconciles(chats):
    assert run(chats["main"], MAIN, "claim", "image:fx-z:a", "--credits", "2", "--what", "x")[0] == 0
    code, out = run(chats["main"], MAIN, "done", "image:fx-z:a", "--credits", "2")
    assert code == 1 and "provider balance" in out
    code, out = run(chats["main"], MAIN, "done", "image:fx-z:a", "--credits", "2", "--balance", "495")
    assert code == 0 and "RECONCILE MISMATCH" in out and "unlogged spend of 3" in out  # 500 - 2 = 498 expected


def test_billing_tools_always_blocked(chats):
    assert hook(chats["main"], MAIN, tool="mcp__Everygen__manage_credits") == 2
    assert run(chats["main"], MAIN, "claim", "image:fx-h:a", "--credits", "2", "--what", "x")[0] == 0
    assert hook(chats["main"], MAIN, tool="mcp__Everygen__cancel_subscription") == 2  # even with a fresh claim
    assert hook(chats["main"], MAIN, tool="mcp__Everygen__generate_image") == 0
