"""Dec 23 upgrade scan, tools/site_guides.py (read, never imported: importing it builds the site).

WEB-404-4: GitHub Pages serves one /404.html for the whole site, so a Spanish visitor on a missing /es/ page or a
not-yet-published /v/<slug>-es/ counted link got an English dead end. The page now carries a Spanish block that a tiny
inline script shows on /es/... and ...-es/ paths (html lang=es). Still the 404 page: no redirect, noindex.

CAL-3: after Jan 3 (the same date as SEASON_NAV) the "Gift Guide 2026" / "Navidad 2026" pages are no longer promoted in
related-guide cards or on the Spanish home's "Lo más buscado"; the pages and /gifts, /regalos, /v/gifts-* stay."""
import ast
import datetime as dt
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools" / "site_guides.py").read_text()


def _load(names, ns):
    body = [n for n in ast.parse(SRC).body
            if (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in names)
            or (isinstance(n, ast.FunctionDef) and n.name in names)]
    assert {getattr(n, "name", None) or n.targets[0].id for n in body} == set(names)
    exec(compile(ast.Module(body=body, type_ignores=[]), "site_guides.py", "exec"), ns)
    return ns


NF = _load({"NOTFOUND_ES", "NOTFOUND_JS", "notfound_body"}, {"html": html})
LATEST = [("gta-6-masks", "GTA 6 Masks & more", "d", "2026-12-20")]


def test_404_body_has_english_default_and_hidden_spanish_block():
    body = NF["notfound_body"](LATEST)
    assert '<div id="nf-en"><h1>This page went <span>off the map</span></h1>' in body
    assert 'href="/guides/gta-6-masks/">GTA 6 Masks &amp; more' in body and 'href="/guides/"' in body
    es = body[body.index('<div id="nf-es" lang="es" hidden>'):]
    for href in ("/es/guias/mapa-gta-6/", "/es/guias/", "/es/progreso/"):
        assert f'href="{href}"' in es
    assert "Esta página se salió" in es and "/guides/" not in es.split("<script>")[0]


def test_404_script_is_inline_and_never_redirects():
    js = NF["NOTFOUND_JS"]
    assert js.startswith("<script>(function(){") and js.endswith("})()</script>") and " src=" not in js
    for bad in ("location.replace", "location.href", "location.assign", "http-equiv", "window.location="):
        assert bad not in js
    assert len(js) < 400   # tiny
    # the builder keeps the single 404 page noindex and without a canonical (unchanged), built from notfound_body
    w = SRC[SRC.index("def write_feeds_404_manifest"):SRC.index("def write_search_index")]
    assert "notfound_body(" in w and "'content=\"noindex\"'" in w and 'rel="canonical"' in w
    assert 'os.path.join(SITE, "404.html")' in w


NODE = shutil.which("node")


@pytest.mark.skipif(not NODE, reason="node not installed")
@pytest.mark.parametrize("path,lang", [
    ("/es/guias/no-existe/", "es"), ("/es", "es"), ("/es/", "es"),
    ("/v/gta6-moses-sultan-free-es/", "es"), ("/v/gta6-comprar-casas-es-es", "es"),
    ("/guides/nope/", "en"), ("/v/gta6-moses-sultan-free/", "en"), ("/espanol/", "en"),
    ("/guides/gta-6-cheat-codes/", "en"), ("/", "en")])
def test_404_script_switches_spanish_paths_only(path, lang):
    js = NF["NOTFOUND_JS"][len("<script>"):-len("</script>")]
    harness = """
const el = id => ({id, hidden: id === "nf-es"}); const E = {"nf-en": el("nf-en"), "nf-es": el("nf-es")};
const brand = {href: "/"}; const document = {documentElement: {lang: "en"}, title: "Page not found · Vice Replay",
  getElementById: id => E[id], querySelector: s => (s === "nav .brand" ? brand : null)};
const location = {pathname: %s};
%s
console.log(JSON.stringify({lang: document.documentElement.lang, en: E["nf-en"].hidden, es: E["nf-es"].hidden,
  title: document.title, brand: brand.href, path: location.pathname}));
""" % (json.dumps(path), js)
    out = json.loads(subprocess.run([NODE, "-e", harness], capture_output=True, text=True, check=True).stdout)
    assert out["path"] == path   # never navigates away
    if lang == "es":
        assert out == {"lang": "es", "en": True, "es": False, "title": "Página no encontrada · Vice Replay",
                       "brand": "/es/", "path": path}
    else:
        assert out["lang"] == "en" and out["en"] is False and out["es"] is True and out["brand"] == "/"


class _Date(dt.date):
    fake = dt.date(2027, 1, 3)

    @classmethod
    def today(cls):
        return cls.fake


class _Now:
    @staticmethod
    def now(tz=None):
        assert tz is not None and str(tz) == "America/New_York"   # the season ends on the ET date, not the UTC one
        return dt.datetime.combine(_Date.fake, dt.time(12, 0))


class _DT:
    date = _Date
    datetime = _Now


def _season(day):
    _Date.fake = day
    from zoneinfo import ZoneInfo
    ns = _load({"SEASON_ON", "SEASON_NAV", "HOLIDAY_SLUGS", "UNPROMOTED"}, {"_dt": _DT, "_ZoneInfo": ZoneInfo})
    return ns["SEASON_NAV"], ns["UNPROMOTED"]


def test_links_page_gift_button_follows_the_season():
    links = SRC[SRC.index("🎁 GTA 6 gift guide<small>") - 200:SRC.index("🎁 GTA 6 gift guide<small>") + 200]
    assert "if SEASON_ON else ''" in links


def test_gift_pages_stop_being_promoted_after_jan_3_same_date_as_the_menu():
    nav, off = _season(dt.date(2027, 1, 3))
    assert nav["en"] and nav["es"] and off == ()
    nav, off = _season(dt.date(2027, 1, 4))
    assert nav == {"en": "", "es": ""} and set(off) == {"gta-6-gift-guide", "regalos-gta-6"}


def test_related_cards_and_spanish_most_searched_skip_unpromoted_pages():
    rel = SRC[SRC.index("def add_related"):SRC.index("def notfound_body") if "def notfound_body" in SRC else None]
    assert re.search(r"pool = \[o for o in info if .*o not in UNPROMOTED\]", rel)
    pop = SRC[SRC.index("_es_pop = "):SRC.index('page("es/", ')]
    assert "s not in UNPROMOTED" in pop
    # the pages themselves, the hubs' full lists and the short links are untouched
    assert '"regalos-gta-6"]' in SRC[SRC.index("ES_POPULAR = "):SRC.index("_es_by = ")]
    hub = SRC[SRC.index('page("es/guias/", '):SRC.index("ES_POPULAR = ")]
    assert "UNPROMOTED" not in hub
