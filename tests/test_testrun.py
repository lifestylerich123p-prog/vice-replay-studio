"""studio.testrun: the full suite in parallel parts runs every test file exactly once and fails when any part fails."""
import sys
from pathlib import Path

from studio import testrun

ROOT = Path(__file__).resolve().parent.parent


def _suite(tmp_path, **files):
    d = tmp_path / "tests"
    d.mkdir()
    for name, body in files.items():
        (d / f"test_{name}.py").write_text(body)
    return d


def _run(tmp_path, d, **kw):
    return testrun.run(root=tmp_path, tests=d, workers=2, slow=(), **kw)


def test_the_real_suite_is_covered_exactly_once():
    files = testrun.test_files(ROOT / "tests")
    parts = testrun.plan(files)
    flat = [f for p in parts for f in p]
    assert len(flat) == len(set(flat)) and set(flat) == set(files)
    assert Path(__file__).resolve() in files and all(parts)


def test_slow_names_still_exist():
    names = {f.name for f in testrun.test_files(ROOT / "tests")}
    assert [n for n in testrun.SLOW if n not in names] == []


def test_slow_files_run_alone_and_first(tmp_path):
    d = _suite(tmp_path, a="", b="", c="", d="")
    parts = testrun.plan(testrun.test_files(d), slow=("test_c.py", "test_gone.py", "test_a.py"), size=1)
    assert [[f.name for f in p] for p in parts] == [["test_c.py"], ["test_a.py"], ["test_b.py"], ["test_d.py"]]


def test_counts_are_added_up(tmp_path, monkeypatch):
    monkeypatch.setattr(testrun, "PART", 1)
    d = _suite(tmp_path, a="def test_1(): pass\ndef test_2(): pass\n",
               b="import pytest\ndef test_1(): pass\n@pytest.mark.skip\ndef test_2(): pass\n")
    ok, text = _run(tmp_path, d)
    assert ok, text
    assert "3 passed" in text and "1 skipped" in text and "2 files" in text


def test_one_failing_part_fails_the_run_and_is_named(tmp_path):
    d = _suite(tmp_path, a="def test_ok(): pass\n", b="def test_bad(): assert 1 == 2\n")
    ok, text = _run(tmp_path, d)
    assert not ok and "FAIL" in text and "test_bad" in text and "1 failed" in text


def test_a_failing_subtest_is_named_too(tmp_path):
    """Jan 1: a failed subTest prints SUBFAILED, and the summary named only the part's first file."""
    d = _suite(tmp_path, a="def test_ok(): pass\n", b="import unittest\nclass T(unittest.TestCase):\n    def test_pages(self):\n"
               "        with self.subTest('page-x'):\n            self.assertEqual(2, 1)\n")
    ok, text = _run(tmp_path, d)
    assert not ok and "test_pages" in text and "page-x" in text


def test_a_file_that_cannot_be_imported_fails_the_run(tmp_path):
    ok, text = _run(tmp_path, _suite(tmp_path, a="def test_ok(): pass\n", b="import no_such_module_here\n"))
    assert not ok and "FAIL" in text


def test_nothing_to_run_is_a_failure(tmp_path):
    assert _run(tmp_path, _suite(tmp_path))[0] is False
    (tmp_path / "x").mkdir()
    assert _run(tmp_path / "x", _suite(tmp_path / "x", a="X = 1\n"))[0] is False


def test_a_part_that_hangs_is_stopped_and_fails(tmp_path):
    ok, text = _run(tmp_path, _suite(tmp_path, a="import time\ndef test_slow(): time.sleep(60)\n"), timeout=3)
    assert not ok and "stopped after 3 s" in text


def test_every_part_gets_its_own_temp_folder(tmp_path):
    body = "import tempfile\ndef test_t(): open(r'{}', 'w').write(tempfile.gettempdir())\n"
    d = _suite(tmp_path, a=body.format(tmp_path / "a"), b=body.format(tmp_path / "b"))
    ok, text = testrun.run(root=tmp_path, tests=d, workers=2, slow=("test_a.py", "test_b.py"))
    assert ok, text
    assert (tmp_path / "a").read_text() != (tmp_path / "b").read_text()


def test_the_release_uses_the_parallel_run(monkeypatch):
    from studio import approvals
    monkeypatch.setattr(testrun, "run", lambda **kw: (True, "7 passed in 1s"))
    monkeypatch.setattr(approvals, "site_checkout_state", lambda site=None: None)
    monkeypatch.setattr(approvals, "checkout_change", lambda *a: "")
    assert approvals.run_tests(save=False) == (True, "7 passed in 1s")
    monkeypatch.setattr(testrun, "run", lambda **kw: (False, "1 failed"))
    assert approvals.run_tests(save=False)[0] is False
    assert sys.modules["studio.testrun"] is testrun


def test_a_skipped_test_is_named_in_the_summary(tmp_path):
    d = _suite(tmp_path, a="import pytest\ndef test_ok(): pass\ndef test_gone(): pytest.skip('nothing to test on')\n")
    ok, text = _run(tmp_path, d)
    assert ok and "1 skipped" in text and "nothing to test on" in text
