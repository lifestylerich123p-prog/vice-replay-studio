"""Nov 30 3:45 AM: `from . import quota` inside spend.upload() made `quota` local to the whole function, so its first
line crashed with UnboundLocalError and the publishing run uploaded nothing. No test ran upload(). This test reads every
studio module and fails when a function uses a name before a local import/assignment of that same name binds it."""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def problems(src, path):
    out = []
    tree = ast.parse(src)
    for fn in ast.walk(tree):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        first_import = {}
        for node in ast.walk(fn):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                for a in node.names:
                    name = (a.asname or a.name).split(".")[0]
                    first_import[name] = min(first_import.get(name, 10 ** 9), node.lineno)
        a = fn.args
        params = {x.arg for x in a.posonlyargs + a.args + a.kwonlyargs} | {x.arg for x in (a.vararg, a.kwarg) if x}
        first_import = {k: v for k, v in first_import.items() if k not in params}   # a parameter is local already
        if not first_import:
            continue
        nested = {id(n) for sub in ast.walk(fn) if sub is not fn and isinstance(sub, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
                  for n in ast.walk(sub)}
        for node in ast.walk(fn):
            if (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in first_import
                    and node.lineno < first_import[node.id] and id(node) not in nested):
                out.append(f"{path}:{node.lineno} {fn.name}() uses {node.id!r} before its local import on line {first_import[node.id]}")
    return out


class ShadowedImports(unittest.TestCase):
    def test_no_name_used_before_its_local_import(self):
        bad = []
        for p in sorted((ROOT / "studio").rglob("*.py")):
            bad += problems(p.read_text(), p.relative_to(ROOT))
        self.assertEqual(bad, [])

    def test_the_check_catches_the_nov30_bug(self):
        src = "from . import quota\ndef upload():\n    x = quota.ET\n    from . import quota\n    return x\n"
        self.assertEqual(len(problems(src, "x.py")), 1)


if __name__ == "__main__":
    unittest.main()
