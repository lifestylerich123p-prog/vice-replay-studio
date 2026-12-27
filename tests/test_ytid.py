"""A YouTube id that starts with a dash is an id, not an option (Dec 27: our first comment on -R2NAebuYKw failed in studio.wakeup)."""
import subprocess

import pytest

from studio import comments, wakeup, ytid

DASH = "-e6qWUUSASM"


def test_dash_ids_go_behind_the_separator():
    assert ytid.argv(["post", DASH, "--slug", "x", "--lang", "es"]) == ["post", "--slug", "x", "--lang", "es", "--", DASH]
    assert ytid.argv([DASH, "--slug", "x", "--ig"]) == ["--slug", "x", "--ig", "--", DASH]
    assert ytid.argv(["--slug", "x", "--ig", DASH]) == ["--slug", "x", "--ig", "--", DASH]


def test_other_arguments_stay_as_they_are():
    for a in (["post", "qrNRyig7sZg", "--slug", "x"], ["post", "--text", "-abcdefghij", "qrNRyig7sZg"], ["check", "--", DASH],
              ["post", "--dry-run", "qrNRyig7sZg"]):
        assert ytid.argv(a) == a


@pytest.mark.parametrize("vid", [DASH, "qrNRyig7sZg"])
def test_wakeup_comments_on_any_id(monkeypatch, vid):
    seen = {}

    def fake(cmd, **k):
        seen["argv"] = cmd[3:]
        return subprocess.CompletedProcess(cmd, 0, "COMMENT POSTED x", "")
    monkeypatch.setattr(wakeup.subprocess, "run", fake)
    assert wakeup._comment(vid, "gta6-x", "es")[0]
    got = {}

    def stop(slug, lang):
        got.update(slug=slug, lang=lang)
        raise SystemExit(7)
    monkeypatch.setattr(comments, "episode_text", stop)
    with pytest.raises(SystemExit) as e:                       # 2 would be argparse refusing the id
        comments.main(seen["argv"])
    assert e.value.code == 7 and got == {"slug": "gta6-x", "lang": "es"}


def test_wakeup_command_takes_a_dash_id(monkeypatch):
    seen = {}
    monkeypatch.setattr(wakeup, "run", lambda v, s, lang, ig, snapshot: (seen.update(v=v, s=s, ig=ig) or "ok", False))
    assert not wakeup.main([DASH, "--slug", "gta6-x", "--lang", "es"])
    assert seen == {"v": DASH, "s": "gta6-x", "ig": False}
