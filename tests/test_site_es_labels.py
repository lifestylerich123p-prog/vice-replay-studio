"""Dec 1: the PS5 SSD label in tools/site_guides.py STORAGE changed (SN850P -> 990 PRO) without its Spanish pair, so
every Spanish gear box showed the English product name. Every label the gear boxes print must have a Spanish version."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def literals(names):
    """Read list literals from tools/site_guides.py WITHOUT running it (importing it builds the whole site)."""
    tree = ast.parse((ROOT / "tools" / "site_guides.py").read_text())
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], "id", None) in names:
            out[node.targets[0].id] = ast.literal_eval(node.value)
    return out


class SpanishGearLabels(unittest.TestCase):
    def test_every_gearbox_label_has_a_spanish_pair(self):
        lit = literals({"STORAGE", "GAME", "GEAR", "ES_GEAR"})
        self.assertEqual(set(lit), {"STORAGE", "GAME", "GEAR", "ES_GEAR"}, "a label list is no longer a plain literal")
        es = {en for en, _ in lit["ES_GEAR"]}
        labels = [label for k in ("STORAGE", "GAME", "GEAR") for label, _ in lit[k]]
        missing = [label for label in labels if label not in es]
        self.assertEqual(missing, [], f"add these to ES_GEAR in tools/site_guides.py: {missing}")


if __name__ == "__main__":
    unittest.main()
