"""Dec 23 (lesson L-topicscan-help-scans): `python -m studio.topicscan --help` ran a real scan and rewrote
content/learn/topic-backlog.json because main() ignored its arguments."""
import pytest

from studio import topicscan


def test_help_and_unknown_arguments_never_scan(monkeypatch):
    def scan():
        raise AssertionError("topicscan scanned on --help")
    monkeypatch.setattr(topicscan, "collect", scan)
    for argv in (["--help"], ["--lang", "es"]):
        with pytest.raises(SystemExit):
            topicscan.main(argv)


def test_oppscore_help_never_ranks(monkeypatch, capsys):
    from studio import oppscore

    def ranked(*a, **k):
        raise AssertionError("oppscore ranked on --help")
    monkeypatch.setattr(oppscore, "rank", ranked)
    assert oppscore.main(["--help"]) == 0 and "usage" in capsys.readouterr().out
    assert oppscore.main(["--lang", "es"]) == 2
