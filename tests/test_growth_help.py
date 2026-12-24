"""Dec 23 (lesson L-topicscan-help-scans, repeat #2): `python -m studio.growth --help` ignored --help, ran the full
audit (about 18 YouTube Data API units) and rewrote content/learn/growth-audit.*. The same scan found more command-line
tools whose main() would call the network or write files on `--help`; each now prints its usage and changes nothing.

Every case runs with the network, subprocesses and file writes sealed: if a guard ever goes missing, the test fails on
the first call instead of spending quota or rewriting a file."""
import builtins
import io
import pathlib
import runpy
import socket
import subprocess
import sys
import urllib.request

import pytest

# main(argv) functions: each gets ["--help"] (exit 0) and an unknown option (exit 2)
MAINS = ["growth", "backlog", "campaign_sources", "channel_layout", "dashboard", "ig_stats", "knowledge", "patchwatch",
         "publock", "quota", "radar", "related", "retention", "sitecheck", "status", "voice_eval", "oppscore",
         "topicscan"]
# the guard sits in the module's `if __name__ == "__main__":` block
SCRIPTS = ["channel_en", "scorecard", "xplat"]


def _blocked(*a, **k):
    raise AssertionError("a --help run touched the network, a subprocess or a file")


@pytest.fixture
def sealed(monkeypatch):
    real_open = builtins.open

    def guarded_open(file, mode="r", *a, **k):
        if any(c in str(mode) for c in "wax+"):
            _blocked()
        return real_open(file, mode, *a, **k)

    for target, name in ((urllib.request, "urlopen"), (subprocess, "run"), (subprocess, "Popen"),
                         (pathlib.Path, "write_text"), (pathlib.Path, "write_bytes"), (pathlib.Path, "mkdir"),
                         (socket.socket, "connect")):
        monkeypatch.setattr(target, name, _blocked)
    monkeypatch.setattr(builtins, "open", guarded_open)


def _code(fn):
    """Exit code of a main() that either returns it or raises SystemExit (argparse)."""
    try:
        rc = fn()
    except SystemExit as e:
        rc = e.code
    return 0 if rc is None else rc


def test_growth_help_never_audits(monkeypatch, capsys, sealed):
    from studio import growth

    def audit(*a, **k):
        raise AssertionError("growth audited on --help")
    monkeypatch.setattr(growth, "audit", audit)
    monkeypatch.setattr(growth, "md", audit)
    assert growth.main(["--help"]) == 0
    assert "usage" in capsys.readouterr().out
    for bad in (["--lang"], ["--lang", "fr"], ["--json"], ["--lang", "es", "--save"]):
        assert growth.main(bad) == 2, bad
    assert growth.parse(["--lang", "es"]) == (["es"], None)
    assert growth.parse([]) == (["en", "es"], None)


@pytest.mark.parametrize("name", MAINS)
def test_help_never_runs_a_tool(name, monkeypatch, capsys, sealed):
    import importlib
    import inspect
    mod = importlib.import_module(f"studio.{name}")
    takes_argv = bool(inspect.signature(mod.main).parameters)  # backlog reads sys.argv itself
    for arg, want in (("--help", 0), ("--no-such-option", 2)):
        monkeypatch.setattr(sys, "argv", [f"studio/{name}.py", arg])
        assert _code(lambda: mod.main([arg]) if takes_argv else mod.main()) == want, (name, arg)
        if want == 0:
            assert capsys.readouterr().out.strip(), f"{name}: --help printed nothing"


@pytest.mark.parametrize("name", SCRIPTS)
def test_help_in_main_blocks_never_runs(name, monkeypatch, capsys, sealed):
    import warnings
    monkeypatch.setattr(sys, "argv", [f"studio/{name}.py", "--help"])
    monkeypatch.setattr(sys, "stdin", io.StringIO(""))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)  # runpy: module already imported
        assert _code(lambda: runpy.run_module(f"studio.{name}", run_name="__main__")) == 0, name
    assert capsys.readouterr().out.strip()


def test_programmatic_calls_keep_working_without_argv():
    """Callers that import a module and call main() (tests, studio.learn) pass no argv: no guard, no exit."""
    import inspect
    from studio import ig_stats, quota, status
    for mod in (ig_stats, quota, status):
        assert inspect.signature(mod.main).parameters["argv"].default is None


def test_related_done_accepts_ids_that_start_with_a_dash(monkeypatch, capsys, sealed):
    """Dec 24 review: YouTube IDs can start with '-' (one of ours does), so after `done` every word is an ID; only
    -h/--help print the usage there, and a dash option before `done` is still refused."""
    from studio import related
    seen = []
    monkeypatch.setattr(related, "mark_done", lambda ids: seen.append(list(ids)) or [])
    monkeypatch.setattr(related, "build", lambda: _blocked())
    related.main(["done", "-AbCdEfGhIj", "abcdefghijk=-ZZZZZZZZZZ"])
    assert seen == [["-AbCdEfGhIj", "abcdefghijk=-ZZZZZZZZZZ"]]
    for argv, want in ((["done", "--help"], 0), (["done", "-h"], 0), (["-AbCdEfGhIj"], 2), (["--x", "done"], 2)):
        assert _code(lambda: related.main(argv)) == want, argv
    assert seen == [["-AbCdEfGhIj", "abcdefghijk=-ZZZZZZZZZZ"]]  # none of those recorded anything
