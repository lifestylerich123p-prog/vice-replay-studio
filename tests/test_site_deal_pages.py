"""Dec 22 (audit WEB-1): a month after Black Friday, /guides/gta-6-black-friday/ still said what was "on sale this
week", kept an Amazon search link that content/learn/affiliate-link-status.json lists as removed, and had no 'expires',
so the freshness check never looked at it. The page is now a dated record (past tense, no deal links in its text,
'expires' set, archived), removed links are checked across the site data, and sale wording without 'expires' warns."""
import ast
import datetime as dt
import json
import re
from pathlib import Path

from studio.site_stale import freshness

ROOT = Path(__file__).resolve().parent.parent
BF = json.loads((ROOT / "site" / "guides" / "gta-6-black-friday.json").read_text())


def _archive():
    src = (ROOT / "tools" / "site_guides.py").read_text()  # read, never import: importing builds the site
    node = next(n for n in ast.parse(src).body if isinstance(n, ast.Assign)
                and any(getattr(t, "id", None) == "ARCHIVE" for t in n.targets))
    return ast.literal_eval(node.value)


def test_black_friday_page_is_a_dated_record():
    text = json.dumps({k: v for k, v in BF.items() if k != "sources"}, ensure_ascii=False)
    assert BF.get("expires") and BF["expires"] >= BF.get("modified", BF["date"])
    assert "amazon.com" not in text  # the verified gear box below the text carries the only product links
    assert not re.search(r"(?i)\bthis week\b|\bright now\b|\b(?:is|are) (?:now )?on sale\b", text)  # past tense only
    assert "gta-6-black-friday" in _archive()  # not offered as a related card; /guides/gta-6-deals/ is current


def test_no_removed_or_never_link_amazon_link_in_site_data():
    cats = json.loads((ROOT / "content" / "learn" / "affiliate-link-status.json").read_text())["categories"]
    bad = {e["link"].split(" ")[0]: c for c in ("removed", "never_link", "incompatible", "broken")
           for e in cats.get(c, []) if e["link"].startswith("/")}
    files = sorted((ROOT / "site").rglob("*.json")) + [ROOT / "tools" / "site_guides.py"]
    hits = []
    for f in files:
        t = f.read_text(encoding="utf-8")
        for link, cat in bad.items():
            if re.search(r"amazon\.com" + re.escape(link) + r"(?=[?&\"'\\\s<]|$)", t):
                hits.append(f"{f.relative_to(ROOT)}: {link} ({cat})")
    assert not hits, hits


def _guide(tmp_path, **g):
    d = tmp_path / "site" / "guides"
    d.mkdir(parents=True, exist_ok=True)
    (d / "g.json").write_text(json.dumps({"slug": "g", **g}))
    return tmp_path


def test_sale_wording_needs_an_expiry_date(tmp_path):
    today = dt.date(2026, 12, 22)
    for text in ("The DualSense was on sale at Amazon.", "GTA 6 Black Friday deals", "El control está en oferta."):
        warns = freshness(_guide(tmp_path, lede=text), today)
        assert any("talks about sales" in w for w in warns), text
        assert not any("talks about sales" in w for w in freshness(_guide(tmp_path, lede=text, expires="2027-01-05"), today))
    plain = _guide(tmp_path, lede="Where to find the giant crab.", sources=[["Black Friday deals report", "https://x.test/"]])
    assert not any("talks about sales" in w for w in freshness(plain, today))  # a cited article's title doesn't count


def test_every_guide_with_sale_wording_has_an_expiry_date():
    assert not [w for w in freshness(ROOT, dt.date(2026, 12, 22)) if "talks about sales" in w]
