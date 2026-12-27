"""Interactive cheat finder on the cheats guide (EN + ES): data, fallback, no network."""
import ast
import html
import json
import os
import re
from pathlib import Path
from types import SimpleNamespace

SRC = Path(__file__).resolve().parent.parent / "tools" / "site_guides.py"
NEED = {"CHEAT_TOOL_CSS", "CHEAT_TOOL_JS", "CHEAT_TOOL_T", "STUDIO", "_ARROWS", "cheat_list", "cheat_tool", "FAQS"}


def _load():
    """Run only the finder's definitions (importing site_guides builds the whole site)."""
    tree = ast.parse(SRC.read_text())
    keep = [n for n in tree.body
            if (isinstance(n, ast.FunctionDef) and n.name in NEED)
            or (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in NEED for t in n.targets))]
    ns = {"json": json, "os": os, "html": html, "__file__": str(SRC)}
    exec(compile(ast.Module(body=keep, type_ignores=[]), str(SRC), "exec"), ns)
    return SimpleNamespace(**ns)


site_guides = _load()


def _data(html):
    m = re.search(r'<script type="application/json" id="ct-data">(.*?)</script>', html, re.S)
    assert m, "finder data missing"
    return json.loads(m.group(1))


def test_finder_both_languages():
    for lang in ("en", "es"):
        html = site_guides.cheat_tool(lang)
        assert 'id="ct" hidden' in html            # hidden without JS: static list stays
        d = _data(html)
        assert len(d["cheats"]) >= 50
        assert d["tips"], lang
        assert len({c["id"] for c in d["cheats"]}) == len(d["cheats"])
        for c in d["cheats"]:
            assert c["code"] and set(c["code"]) <= set("↑↓←→"), c
        assert "</script" not in json.dumps(d).lower()


def test_finder_has_no_external_requests():
    js = site_guides.CHEAT_TOOL_JS
    assert "fetch(" not in js and "XMLHttpRequest" not in js
    assert "vr-cheat-fav" in js and "vr-cheat-best" in js
