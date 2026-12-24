"""Dec 24 visitor check of vicereplay.com (phone 390 px + desktop), fixed in tools/site_guides.py and the guide files.

1. The pink highlight in a two-line headline covered the bottom of the line above it.
2. The Spanish 404 showed the English menu and footer.
3. Quick answers ended on the Shorts' loop line ("Then run, because").
4. The patch-notes pages still said "today" about December 8.
5. An Amazon offer (trial length, delivery) was typed into the gear boxes although Amazon couldn't be re-read.

site_guides.py is read, never imported: importing it builds the site."""
import ast
import html
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SRC = (ROOT / "tools" / "site_guides.py").read_text()
TREE = ast.parse(SRC)


def load(names, ns):
    body = [n for n in TREE.body
            if (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) in names)
            or (isinstance(n, ast.FunctionDef) and n.name in names)]
    assert {getattr(n, "name", None) or n.targets[0].id for n in body} == set(names)
    exec(compile(ast.Module(body=body, type_ignores=[]), "site_guides.py", "exec"), ns)
    return ns


# --- 1. headline highlight -------------------------------------------------------------------------------------------
BAND = re.compile(r"h1 span\{background:linear-gradient\(var\(--pink\),var\(--pink\)\) 0 ([.\d]+)em/100% ([.\d]+)em no-repeat")
ASCENT, DESCENT, DESCENDER = 1.177, 0.33, 0.13   # Anton, in em (font metrics; the deepest descender is 0.127)


def test_highlight_band_never_reaches_the_line_above():
    bands = BAND.findall(SRC)
    assert len(bands) == 2, "the page CSS and the homepage's vr-cards style both need the band"
    assert len(set(bands)) == 1
    top, height = (float(x) for x in bands[0])
    line = float(re.search(r"\nh1\{[^}]*line-height:([\d.]+)", SRC).group(1))
    above, below = ASCENT - top, top + height - ASCENT        # band edges around the baseline
    assert line - above >= DESCENDER, "the band covers the descenders of the previous line"
    assert below >= DESCENDER, "the band cuts the highlighted text's own descenders"
    assert top + height <= ASCENT + DESCENT                   # stays inside the font box it is painted in
    assert "h1 span{background:var(--pink)" not in SRC


# --- 2. Spanish 404 --------------------------------------------------------------------------------------------------
def test_spanish_404_has_its_own_menu_and_footer():
    ns = load({"NOTFOUND_ES", "NOTFOUND_JS", "notfound_body", "menu_es", "FOOT_ES"},
              {"html": html, "ALT": {}, "SEASON_NAV": {"en": "", "es": ""}, "YT_ES": "https://yt.test/es"})
    body = ns["notfound_body"]([("gta-6-masks", "GTA 6 Masks", "d", "2026-12-20")], ns["menu_es"]("404/"), ns["FOOT_ES"])
    es = body[body.index('<div id="nf-es"'):body.index("<script>")]
    assert 'href="/es/guias/mapa-gta-6/">Mapa</a>' in es and 'href="/es/contacto/">Contacto</a>' in es
    assert not re.search(r'href="/(?:guides|gear|progress|contact|about)/', es)
    # the English pair is hidden only once the script has set lang="es"
    assert "html[lang=es] .wrap>nav .menu,html[lang=es] .wrap>footer{display:none}" in body
    w = SRC[SRC.index("def write_feeds_404_manifest"):SRC.index("def write_search_index")]
    assert 'menu_es("404/"), FOOT_ES)' in w


# --- 3. quick answers ------------------------------------------------------------------------------------------------
WA = load({"_LOOP_END", "_ASK_SKIP", "written_answer"}, {"_re": re})["written_answer"]


@pytest.mark.parametrize("lines,want", [
    (["Go to the marsh.", "The password is CLEAVES. Then run, because"], ["Go to the marsh.", "The password is CLEAVES. Then run."]),
    (["Ve al pantano.", "Y luego corre, porque"], ["Ve al pantano.", "Y luego corre."]),
    (["Está en Vice City.", "Abre de día.", "¿Lo encontraste? Dímelo abajo, porque"], ["Está en Vice City.", "Abre de día."]),
    (["A.", "B.", "The gift guide is on our site, link on our profile."], ["A.", "B."]),
    # a real reason in the middle of a sentence stays
    (["Skip it because the garage is locked.", "Come back later."], ["Skip it because the garage is locked.", "Come back later."]),
    # never below 2 lines
    (["Está en el muelle.", "¿Lo viste? Dímelo abajo, porque"], ["Está en el muelle.", "¿Lo viste? Dímelo abajo."])])
def test_written_answer_drops_the_spoken_loop_ending(lines, want):
    assert WA(lines) == want


def test_real_answers_end_as_sentences():
    from studio import answers
    entries, _ = answers.build()
    if not entries:
        pytest.skip("no public Shorts list in this checkout")
    for e in entries:
        out = WA(e["lines"])
        assert len(out) >= 2, e["slug"]
        assert not re.search(r"\b(?:because|porque)[\s.,]*$", " ".join(out), re.I), (e["lang"], e["slug"], out[-1])
    body = SRC[SRC.index("def answers_pages"):SRC.index("ANSWERS_LASTMOD")]
    assert body.index("written_answer(") < body.index("ASK_ENTRIES = entries")   # page, FAQ data and search index


# --- 4. dated wording ------------------------------------------------------------------------------------------------
def test_patch_notes_pages_date_their_wording():
    for slug, word in (("gta-6-patch-notes", r"\btoday\b"), ("gta-6-notas-del-parche", r"\bhoy\b")):
        text = (ROOT / "site" / "guides" / f"{slug}.json").read_text()
        assert not re.search(word, text, re.I), slug


# --- 5. Amazon Prime label -------------------------------------------------------------------------------------------
def test_no_typed_prime_offer_outside_the_running_experiment():
    lit = {n.targets[0].id: ast.literal_eval(n.value) for n in TREE.body if isinstance(n, ast.Assign)
           and getattr(n.targets[0], "id", None) in ("PRIME_LABEL", "PRIME_LABEL_KEPT", "PRIME_KEPT_ON", "DEALS", "ES_GEAR")}
    offer = re.compile(r"free|gratis|\d+[- ]?d[ayí]|fast|r[aá]pido", re.I)
    assert not offer.search(lit["PRIME_LABEL"])
    assert not [d for d in lit["DEALS"] if "Prime" in d[0] and offer.search(d[0] + d[1])]
    es = dict(lit["ES_GEAR"])
    assert html.escape(lit["PRIME_LABEL"]) in es and lit["PRIME_LABEL_KEPT"] in es   # Spanish pages never show the English one
    exps = json.loads((ROOT / "content" / "learn" / "experiments.json").read_text())
    assert "hardware-bridge-2026-12" in json.dumps(exps)
    assert lit["PRIME_KEPT_ON"] == {"gta-6-ps5-pro-worth-it", "gta-6-storage", "espacio-gta-6"}
