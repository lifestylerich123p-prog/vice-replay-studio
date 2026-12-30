"""Dec 29: `python -m studio.spend upload --help` started a real upload run. Asking for help must never do anything."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("words", [["upload", "--help"], ["upload", "-h"], ["regen", "--help"], ["--help"]])
def test_help_only_prints(words):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("YOUTUBE", "IG_", "GH_", "GITHUB"))}
    r = subprocess.run([sys.executable, "-m", "studio.spend", *words], cwd=ROOT, capture_output=True, text=True, timeout=60, env=env)
    assert r.returncode == 0 and "studio.spend upload" in r.stdout and "waits" not in r.stdout
