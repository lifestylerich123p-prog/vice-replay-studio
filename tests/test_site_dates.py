"""Dec 22 (audit WEB-2): pages whose words changed kept their old "Updated" date, JSON-LD dateModified and sitemap
lastmod (the Game Awards pages said November 23 above the Dec 10 results; the live hub said Dec 7 while carrying Dec 11
and Dec 20 news; the map pages' pin text changed Dec 20 and Dec 22). The builder now fingerprints what each guide says
and moves all three dates when the words change but the date doesn't; the hubs take their newest item's date.
The builder is read as text and its helpers run on their own: importing tools/site_guides.py builds the whole site."""
import ast
import datetime as dt
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools" / "site_guides.py").read_text()
TREE = ast.parse(SRC)


def _helpers():
    want_fn = {"nice_date", "content_sig", "carry_guide_date", "live_iso"}
    want_var = {"ES_MONTHS", "_SIG_SKIP"}
    ns = {"_re": re, "html": html, "_dt": dt}
    for n in TREE.body:
        if isinstance(n, ast.FunctionDef) and n.name in want_fn or isinstance(n, ast.Assign) and any(
                getattr(t, "id", None) in want_var for t in n.targets):
            exec(compile(ast.Module([n], []), "site_guides.py", "exec"), ns)
    missing = (want_fn | want_var) - set(ns)
    assert not missing, missing
    return ns


H = _helpers()


def _doc(sig, mod, lang="en", meta=None):
    meta = meta or ("Updated November 23, 2026" if lang == "en" else "Actualizado el 23 de noviembre de 2026")
    return (f'<html lang="{lang}"><head><script type="application/ld+json">{{"dateModified": "{mod}"}}</script></head>'
            f'<body><p class="meta">{meta} · By the Vice Replay team</p><p>text</p><!--vr-sig {sig}--></body></html>')


def test_fingerprint_follows_the_words_not_the_date_line_or_shared_boxes():
    sig = H["content_sig"]
    a = sig("T", "D", '<p class="meta">Updated November 23, 2026</p><p>GTA 6 won Game of the Year.</p>')
    assert a == sig("T", "D", '<p class="meta">Updated December 11, 2026</p><p>GTA 6 won  Game of the <b>Year</b>.</p>')
    assert a == sig("T", "D", '<p class="meta">x</p><p>GTA 6 won Game of the Year.</p><div class="video">'
                              '<iframe src="https://www.youtube.com/embed/abc"></iframe></div>')
    assert a != sig("T", "D", '<p class="meta">x</p><p>GTA 6 won 7 of its 8 nominations.</p>')
    assert a != sig("T", "D", '<p>GTA 6 won Game of the Year.</p>', faq=[("Did it win?", "Yes.")])


def test_changed_words_move_the_visible_date_and_date_modified_together():
    doc, new = H["carry_guide_date"](_doc("b" * 16, "2026-11-23"), _doc("a" * 16, "2026-11-23"), "2026-12-22")
    assert new == "2026-12-22"
    assert '"dateModified": "2026-12-22"' in doc and "Updated December 22, 2026 ·" in doc
    doc, new = H["carry_guide_date"](_doc("b" * 16, "2026-11-30", "es"), _doc("a" * 16, "2026-11-30", "es"), "2026-12-22")
    assert new == "2026-12-22" and "Actualizado el 22 de diciembre de 2026 ·" in doc


def test_explicit_date_wins_and_an_earlier_move_is_kept():
    carry = H["carry_guide_date"]
    assert carry(_doc("b" * 16, "2026-12-11"), _doc("a" * 16, "2026-11-23"), "2026-12-22")[1] is None  # 'modified' set
    doc, new = carry(_doc("a" * 16, "2026-11-23"), _doc("a" * 16, "2026-12-15"), "2026-12-22")  # moved by a build
    assert new == "2026-12-15" and '"dateModified": "2026-12-15"' in doc and "Updated December 15, 2026" in doc
    assert carry(_doc("a" * 16, "2026-11-23"), _doc("a" * 16, "2026-11-23"), "2026-12-22")[1] is None  # nothing new
    assert carry(_doc("a" * 16, "2026-11-23"), "<html>published before fingerprints</html>", "2026-12-22")[1] is None
    assert carry(_doc("a" * 16, "2026-11-23"), None, "2026-12-22")[1] is None  # new page


def test_builder_fingerprints_every_guide_and_checks_it_before_the_sitemap():
    guide = next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "guide")
    body = ast.get_source_segment(SRC, guide)
    assert "content_sig(title, desc, body, faq)" in body and '<!--vr-sig {sig}-->' in body
    fix = ast.get_source_segment(SRC, next(n for n in TREE.body if isinstance(n, ast.FunctionDef) and n.name == "fix_lastmod"))
    assert "carry_guide_date(" in fix and "if u in guides" in fix


def test_live_hubs_take_their_newest_item_date():
    today = dt.date.today()
    for t, md in (("Dec 20, 9 AM ET", (12, 20)), ("Nov 23", (11, 23)), ("Dec 8, 3 PM ET", (12, 8))):
        d = dt.date.fromisoformat(H["live_iso"](t))
        assert (d.month, d.day) == md and d <= today + dt.timedelta(days=1) and today - d < dt.timedelta(days=366)
    assert H["live_iso"]("soon") is None
    assert re.search(r'guide\("gta-6-launch-live".*?modified=LIVE_MODIFIED\)', SRC, re.S)
    assert re.search(r'guide\("gta-6-lanzamiento-en-vivo".*?modified=LIVE_MODIFIED_ES\)', SRC, re.S)


def _guide(slug):
    return json.loads((ROOT / "site" / "guides" / f"{slug}.json").read_text())


def test_pages_changed_since_their_date_carry_the_change_date():
    for slug in ("gta-6-game-awards", "gta-6-premios-game-awards"):  # results added Dec 11
        assert _guide(slug).get("modified", "") >= "2026-12-11", slug
    pins = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]
    last_fix = max(c["date"] for p in pins for c in p.get("corrections", []) if c.get("date"))
    for f in sorted((ROOT / "site" / "guides").glob("*.json")):  # guides that embed the map show the pins' text
        g = json.loads(f.read_text())
        if "<!--MAP" in json.dumps(g):
            assert (g.get("modified") or g["date"]) >= last_fix, f.name
