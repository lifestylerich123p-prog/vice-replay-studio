"""Dec 22 (audit WEB-3): the Spanish live hub (/es/guias/gta-6-lanzamiento-en-vivo/) was hand-typed: its header said
"Última noticia: 30 nov" above a Dec 8 item and it never got the Dec 11 Game Awards results or the Dec 20 price check.
Both hubs now read site/live.json (Spanish = "html_es" + "time_es", only for events verified on an English line, or a
Spanish-only line for an event the Spanish hub already carried), the header shows the newest item, and
studio.site_stale warns when the Spanish hub falls behind the English one."""
import datetime as dt
import json
import re
from pathlib import Path

from studio.site_stale import freshness

ROOT = Path(__file__).resolve().parent.parent
LIVE = json.loads((ROOT / "site" / "live.json").read_text())
SRC = (ROOT / "tools" / "site_guides.py").read_text()  # read, never import: importing builds the site


def test_every_spanish_line_is_complete_and_links_spanish_pages():
    for u in LIVE:
        assert u.get("time") and (u.get("html") or u.get("html_es")), u
        if u.get("html_es"):
            assert u.get("time_es"), u["time"]
            assert all(h.startswith("/es/") for h in re.findall(r'href="([^"]+)"', u["html_es"])), u["time"]


def test_spanish_hub_has_the_events_it_was_missing():
    es_times = [u["time"] for u in LIVE if u.get("html") and u.get("html_es")]
    for when in ("Dec 20", "Dec 11", "Dec 8"):
        assert any(t.startswith(when) for t in es_times), when
    # (a newer English line without Spanish is a studio.site_stale warning, not a test failure: it mustn't block releases)


def test_spanish_hub_is_built_from_the_data():
    a = SRC.index('guide("gta-6-lanzamiento-en-vivo"')
    block = SRC[a:SRC.index("lang=\"es\", modified=", a)]
    assert "Última noticia: {UPDATES_ES[0][0]}" in block
    assert "for t, x in UPDATES_ES" in block
    assert '<div class="note"><b>' not in block.replace("f'<div class=\"note\"><b>{t}</b>", "")  # no hand-typed items
    assert re.search(r'UPDATES_ES = \[\(u\["time_es"\], u\["html_es"\]\) for u in _LIVE if u\.get\("html_es"\)\]', SRC)
    assert re.search(r'UPDATES = \[\(u\["time"\], u\["html"\]\) for u in _LIVE if u\.get\("html"\)\]', SRC)


def _live(tmp_path, items):
    (tmp_path / "site").mkdir(exist_ok=True)
    (tmp_path / "site" / "live.json").write_text(json.dumps(items))
    return tmp_path


def test_spanish_hub_behind_the_english_one_is_flagged(tmp_path):
    today = dt.date(2026, 12, 21)
    behind = [{"time": "Dec 20, 9 AM ET", "html": "x"}, {"time": "Dec 8, 3 PM ET", "html": "y", "time_es": "8 dic", "html_es": "y"}]
    assert any("Spanish live hub is behind" in w and "Dec 8" in w for w in freshness(_live(tmp_path, behind), today))
    behind[0].update(time_es="20 dic", html_es="x")
    assert not any("Spanish" in w for w in freshness(_live(tmp_path, behind), today))


def test_spanish_only_line_is_not_english_news(tmp_path):
    items = [{"time": "Dec 19", "time_es": "19 dic", "html_es": "solo en español"},
             {"time": "Dec 10, 1 PM ET", "html": "x", "time_es": "10 dic", "html_es": "x"}]
    warns = freshness(_live(tmp_path, items), dt.date(2026, 12, 20))
    assert any(w.startswith("live updates page: newest line is from Dec 10") for w in warns), warns
