"""Dec 28: two sessions writing the same state file no longer stop a rebase, and a real clash still does."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from studio import release

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import json_merge as jm  # noqa: E402


def test_usage_of_both_sessions_is_added():
    b = {"d": {"used": 100, "calls": {"a": 5}}}
    o = {"d": {"used": 130, "calls": {"a": 6, "b": 1}}}
    t = {"d": {"used": 110, "calls": {"a": 7}}, "e": {"used": 3}}
    assert jm.merge("quota.json", b, o, t) == {"d": {"used": 140, "calls": {"a": 8, "b": 1}}, "e": {"used": 3}}


def rec(state, **k):
    return {"state": state, "video_id": "V", "video_sha256": "s", "publish": ["d", "t"], "history": [state], **k}


def test_only_a_confirmed_publication_may_win_an_approval_clash():
    b, pub = {"k": rec("SCHEDULED")}, {"k": rec("PUBLISHED")}
    touched = {"k": rec("SCHEDULED", note="x")}
    assert jm.merge("approvals.json", b, touched, pub) == pub
    with pytest.raises(jm.Conflict):
        jm.merge("approvals.json", b, touched, {"k": rec("BLOCKED")})
    with pytest.raises(jm.Conflict):  # another file or slot is never "the same video"
        jm.merge("approvals.json", b, touched, {"k": {**rec("PUBLISHED"), "video_sha256": "other"}})


def test_tasks_and_deletions():
    b = {"tasks": {"t": {"status": "running"}, "gone": {"status": "done"}}}
    o = {"tasks": {"t": {"status": "failed"}, "gone": {"status": "done"}}}
    t = {"tasks": {"t": {"status": "done"}}}
    assert jm.merge("task-ledger.json", b, o, t) == {"tasks": {"t": {"status": "done"}}}


def git(cwd, *a):
    return subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True)


def two_sides(tmp_path, mine, theirs):
    up, a, b = tmp_path / "up", tmp_path / "a", tmp_path / "b"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(up))
    f = "content/learn/quota.json"
    for r in (a, b):
        git(tmp_path, "clone", "-q", str(up), str(r))
        for k, v in (("user.name", "t"), ("user.email", "t@example.com"), ("core.hooksPath", "/dev/null")):
            git(r, "config", k, v)
        if r is a:
            git(a, "checkout", "-q", "-b", "main")
            (a / "tools").mkdir()
            shutil.copy(ROOT / "tools" / "json_merge.py", a / "tools")
            shutil.copy(ROOT / ".gitattributes", a)
            (a / "content/learn").mkdir(parents=True)
            (a / f).write_text(json.dumps({"d": {"used": 10, "x": "k"}}, indent=1))
            git(a, "add", "-A"), git(a, "commit", "-qm", "base"), git(a, "push", "-q", "origin", "main")
    for r, new in ((a, theirs), (b, mine)):
        (r / f).write_text(json.dumps(new, indent=1))
        git(r, "commit", "-qam", "change")
    git(a, "push", "-q", "origin", "main")
    return b, f


def test_release_sync_joins_the_counter_in_a_real_rebase(tmp_path):
    repo, f = two_sides(tmp_path, {"d": {"used": 14, "x": "k"}}, {"d": {"used": 13, "x": "k"}})
    ok, msg = release.sync(repo)
    assert ok, msg
    assert json.loads((repo / f).read_text())["d"]["used"] == 17


def test_a_real_clash_stops_and_leaves_no_half_rebase(tmp_path):
    repo, f = two_sides(tmp_path, {"d": {"used": 10, "x": "mine"}}, {"d": {"used": 10, "x": "theirs"}})
    ok, msg = release.sync(repo)
    assert not ok and "quota.json" in msg
    assert git(repo, "status", "--porcelain").stdout == ""
    assert json.loads((repo / f).read_text())["d"]["x"] == "mine"
