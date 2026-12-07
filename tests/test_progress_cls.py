"""Dec 7 growth phase, G1 (docs/proposals/progress-cls-RECEIPT.md): /progress/ and /es/progreso/ must not jump while the
dashboard script draws (lab CLS before: 0.194 EN, 0.178 ES on a desktop screen; after: 0.008).

Fast checks on the source (no site build, and tools/site_guides.py is parsed, never imported). The browser checks
(CLS at 0 / 400 / 1500 ms script delay on desktop + phones, script blocked, JavaScript off, progress preservation
9/9 with the pre-v2 save format) are in the receipt."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools/site_guides.py").read_text()
PROGRESS_JS = (ROOT / "site/assets/vr-progress.js").read_text()


def constant(name):
    for node in ast.parse(SRC).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise AssertionError(f"{name} not found in tools/site_guides.py")


def progress_page_source():
    for node in ast.parse(SRC).body:
        if isinstance(node, ast.FunctionDef) and node.name == "progress_page":
            return ast.get_source_segment(SRC, node)
    raise AssertionError("progress_page not found")


HOLD = constant("PROGRESS_HOLD")
PAGE = progress_page_source()


class ProgressLayoutShift(unittest.TestCase):
    def test_hold_runs_first_inside_the_dashboard_section(self):
        # inline, before the dashboard markup, so the space exists before the first paint
        self.assertIn("f'<section id=\"vr-me\">{PROGRESS_HOLD}<div class=\"vrme-js\">'", PAGE)
        self.assertTrue(HOLD.startswith("<script>") and HOLD.endswith("</script>"))
        self.assertIn('document.getElementById("vr-me")', HOLD)
        self.assertIn('r.classList.add("vrme-pre")', HOLD)

    def test_space_is_reserved_only_until_the_dashboard_is_drawn(self):
        self.assertIn('#vr-me.vrme-pre:not(.vrme-on)::before{content:"";display:block;height:100vh}', PAGE)
        # vr-progress.js marks the dashboard as drawn with vrme-on; that releases the reserved space
        self.assertIn('root.classList.add("vrme-on")', PROGRESS_JS)

    def test_space_is_given_back_if_the_script_never_runs(self):
        self.assertIn('addEventListener("load"', HOLD)
        self.assertIn('if(!r.classList.contains("vrme-on"))r.classList.remove("vrme-pre")', HOLD)

    def test_no_storage_no_network_in_the_hold(self):
        for word in ("localStorage", "sessionStorage", "fetch", "XMLHttpRequest", "sendBeacon", "cookie", "src="):
            self.assertNotIn(word, HOLD)
        self.assertLess(len(HOLD), 260)
        self.assertIsNone(re.search(r"<script[^>]+src", HOLD))


if __name__ == "__main__":
    unittest.main()
