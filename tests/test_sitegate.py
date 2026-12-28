"""One website check command (Dec 28): a check that crashed, timed out, checked nothing or gave no answer is never a pass."""
import json
import urllib.request

import pytest

from studio import sitegate as g


@pytest.mark.parametrize("kind, text, code, state", [
    ("names", 'log\n{"a": true, "b": true}', 0, "PASS"),
    ("names", '{"a": true, "b": "too wide"}', 1, "FAIL"),
    ("names", '{"a": true}', 3, "DID NOT RUN"),      # crashed after a good line
    ("names", "{}", 0, "DID NOT RUN"),
    ("names", "", 0, "DID NOT RUN"),
    ("names", "Error: no browser", 1, "DID NOT RUN"),
    ("lines", '{"name": "a", "ok": true}\n{"name": "b", "ok": false, "error": "x"}', 1, "FAIL"),
    ("lines", "nothing", 0, "DID NOT RUN")])
def test_answers(tmp_path, kind, text, code, state):
    assert g.read_answer(kind, text, code, tmp_path)[0] == state


@pytest.mark.parametrize("kind, result, code, state", [
    ("a11y", {"ran": True, "failing": [], "problems": [], "count": 32}, 0, "PASS"),
    ("a11y", {"ran": True, "failing": ["x"], "problems": [], "count": 32}, 1, "FAIL"),
    ("a11y", {"ran": False, "reason": "axe-core not installed"}, 2, "DID NOT RUN"),
    ("functional", {"ok": True, "problems": [], "checks": [{"name": "map"}]}, 0, "PASS"),
    ("functional", {"ok": False, "problems": [], "checks": [{"name": "map"}]}, 1, "FAIL"),
    ("functional", None, 0, "DID NOT RUN")])
def test_result_files(tmp_path, kind, result, code, state):
    if result:
        (tmp_path / "result.json").write_text(json.dumps(result))
    assert g.read_answer(kind, "", code, tmp_path)[0] == state


def test_an_old_answer_and_a_slow_check_are_not_a_pass(tmp_path, monkeypatch):
    (tmp_path / "a11y").mkdir()
    (tmp_path / "a11y" / "result.json").write_text('{"ran": true, "failing": [], "problems": [], "count": 9}')
    monkeypatch.setattr(g.subprocess, "run", lambda *a, **k: type("P", (), {"stdout": "", "stderr": "", "returncode": 0})())
    assert g.run_one("a11y", g.CHECKS["a11y"], "s", "u", tmp_path, {})["state"] == "DID NOT RUN"

    def slow(*a, **k):
        raise g.subprocess.TimeoutExpired("node", 1)
    monkeypatch.setattr(g.subprocess, "run", slow)
    assert g.run_one("look", g.CHECKS["look"], "s", "u", tmp_path, {})["state"] == "DID NOT RUN"


def test_exit_codes_and_missing_site(tmp_path, capsys):
    r = lambda *s: [{"state": x} for x in s]
    assert [g.code_of(r("PASS")), g.code_of(r("PASS", "FAIL", "DID NOT RUN")), g.code_of(r("PASS", "DID NOT RUN")), g.code_of([])] == [0, 1, 2, 2]
    assert g.main([str(tmp_path)]) == 2 and "no built site" in capsys.readouterr().out


def test_every_check_exists_and_the_site_is_served_only_here(tmp_path):
    for args, _ in {**g.CHECKS, **g.MORE}.values():
        assert (g.ROOT / args[0]).is_file()
    assert g.BASELINE.is_file()
    (tmp_path / "index.html").write_text("hello")
    with g.served(tmp_path) as url:
        assert url.startswith("http://127.0.0.1:") and urllib.request.urlopen(url + "/index.html").read() == b"hello"
