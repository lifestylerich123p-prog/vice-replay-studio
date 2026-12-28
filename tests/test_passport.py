"""Leonida Passport (studio/passport.py, docs/PASSPORT-DESIGN.md): counts from data, reachable stamps, no spoilers,
bilingual parity, CSP-safe markup, read-only use of other tools' saved keys, off switch."""
import ast
import html
import json
import math
import re
from pathlib import Path

from studio import guidenext, passport

ROOT = Path(__file__).resolve().parent.parent
JS = (ROOT / "site" / "assets" / "vr-passport.js").read_text(encoding="utf-8")


def _pins():
    return json.loads((ROOT / "site" / "map-pins.json").read_text(encoding="utf-8"))["pins"]


def test_counts_come_from_the_tracked_list():
    d = passport.data("en")
    tracked = [p for p in _pins() if p["cat"] != "places"]      # the progress page's own "x / N"
    assert len(d["spots"]) == len(tracked) == len(guidenext.spots("en"))
    by = {s["id"]: s for s in d["stamps"]}
    assert by["map-all"]["need"] == len(tracked) and by["map-half"]["need"] == math.ceil(len(tracked) / 2)
    vehicles = json.loads((ROOT / "site" / "vehicles.json").read_text())["vehicles"]
    assert by["veh-all"]["need"] == len(vehicles)
    night = json.loads((ROOT / "site" / "night.json").read_text())
    assert by["night-secret-all"]["need"] == len(night["secrets"])
    assert by["cheat-groups"]["need"] == len({c["group"] for c in json.loads((ROOT / "site" / "cheats.json").read_text())["cheats"]})


def test_every_stamp_is_reachable():
    d = passport.data("en")
    size = {"spots": lambda c: sum(1 for s in d["spots"] if not c or s[1] == c), "veh": lambda c: len(d["vehicles"]),
            "cheat": lambda c: len(d["cheats"]), "cheatgroups": lambda c: len(d["groups"]), "practice": lambda c: 1,
            "clock": lambda c: 1, "secrets": lambda c: len(d["secrets"]), "steps": lambda c: len(d["steps"])}
    for s in d["stamps"]:
        assert 1 <= s["need"] <= size[s["set"]](s["cat"]), s
    assert len({s["id"] for s in d["stamps"]}) == len(d["stamps"])


def test_small_categories_get_one_stamp():
    d = passport.data("en")
    for cat in {s[1] for s in d["spots"]}:
        n = sum(1 for s in d["spots"] if s[1] == cat)
        mine = [s["id"] for s in d["stamps"] if s["cat"] == cat]
        assert mine == ([f"cat-{cat}-1", f"cat-{cat}-half", f"cat-{cat}-all"] if n >= 3 else [f"cat-{cat}-all"])


def test_old_pin_ids_travel_with_the_spots():
    d = passport.data("en")
    olds = {o for s in _pins() for o in s.get("old_ids", [])}
    assert olds <= {o for s in d["spots"] for o in s[3]}


def test_no_spoilers_and_both_languages():
    en, es = passport.data("en"), passport.data("es")
    assert [s["id"] for s in en["stamps"]] == [s["id"] for s in es["stamps"]]
    names = " ".join(s["name"] for lang in (en, es) for s in lang["stamps"]).lower()
    for p in _pins():
        for lang in ("en", "es"):
            assert p[lang]["t"].lower() not in names, p[lang]["t"]   # a stamp never names a spot
    assert [n for _, n in es["levels"]] == ["Turista", "De aquí", "Explorador", "Experto", "Leyenda de Leonida"]
    assert "streak" not in json.dumps(en).lower() and "racha" not in json.dumps(es).lower()
    assert "Coche" not in json.dumps(es, ensure_ascii=False)


def test_markup_is_csp_safe_and_hidden_without_js():
    for lang in ("en", "es"):
        b = passport.block(lang)
        assert 'id="passport"' in b and " hidden>" in b
        for attrs, _ in re.findall(r"<script\b([^>]*)>(.*?)</script>", b, re.S):
            assert "src=" in attrs or 'type="application/json"' in attrs, attrs
        assert not re.search(r"\son[a-z]+=", b)


def test_fit_is_idempotent_and_the_switch_removes_it():
    page = f'<main><div class="vrme-score"></div>{passport.ANCHOR}Completion</h2></main>'
    once = passport.fit(page, "en", True)
    assert once.count("<!--PASSPORT-->") == 1 and passport.fit(once, "en", True) == once
    assert passport.fit(once, "en", False) == page


def test_install_on_and_off(tmp_path):
    for rel in passport.PAGES.values():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(f"<main>{passport.ANCHOR}x</h2></main>", encoding="utf-8")
    assert passport.install(tmp_path, on=True) == 2
    assert all((tmp_path / "js" / a).exists() for a in passport.ASSETS)
    assert passport.install(tmp_path, on=False) == 0
    assert not any((tmp_path / "js" / a).exists() for a in passport.ASSETS)
    assert "PASSPORT" not in (tmp_path / passport.PAGES["en"]).read_text()


def test_config_switch_exists():
    assert isinstance(passport.enabled(), bool)
    assert passport.enabled(ROOT / "config" / "does-not-exist.json") is False


def test_script_only_writes_its_own_key():
    assert "fetch(" not in JS and "XMLHttpRequest" not in JS and "sendBeacon" not in JS and "iframe" not in JS
    writes = re.findall(r"localStorage\.setItem\(([^,]+),", JS)
    assert writes and all(w.strip() in ("OWN", 'k + "-unreadable"') for w in writes), writes
    assert "removeItem" not in JS


def test_privacy_line_names_the_key_and_leaves_with_the_switch():
    src = (ROOT / "tools" / "site_guides.py").read_text(encoding="utf-8")
    for lang in ("en", "es"):
        assert "<code>vr-passport</code>" in passport.privacy(lang, on=True) and passport.privacy(lang, on=False) == ""
        assert src.count(f"{{_passport.privacy('{lang}')}}") == 1
    assert "vr-passport</code>" not in src                     # no second copy that would stay behind
    keys = set(re.findall(r'"(vr-[a-z-]+)"', JS)) - {"vr-passport", "vr-tracker"}
    assert keys == {"vr-map-found", "vr-map-chapter", "vr-track-vehicles", "vr-cheat-fav", "vr-cheat-best", "vr-night-clock",
                    "vr-night-seen", "vr-night-steps"}         # a new source must be added to the privacy line too


def test_published_block_does_not_move_the_page_date():
    """The sitemap date compares the published page (with the stamps) with the one being built (stamps come later)."""
    src = (ROOT / "tools" / "site_guides.py").read_text(encoding="utf-8")
    ns = {"_re": re, "html": html, "_passport": passport}
    exec(next(ast.get_source_segment(src, n) for n in ast.parse(src).body
              if isinstance(n, ast.FunctionDef) and n.name == "page_words"), ns)
    page = f"<main><p>58 spots</p>{passport.ANCHOR}Completion</h2></main>"
    assert ns["page_words"](passport.fit(page, "en", True)) == ns["page_words"](page) == "58 spots Completion"


def test_tracker_tells_the_passport_about_changes_on_the_same_page():
    tracker = (ROOT / "site" / "assets" / "vr-progress.js").read_text(encoding="utf-8")
    assert 'new CustomEvent("vr-tracker"' in tracker and 'addEventListener("vr-tracker"' in JS   # the browser tells other tabs only


def test_next_steps_lead_to_where_it_can_be_done():
    for lang in ("en", "es"):
        by = {s["id"]: s["link"] for s in passport.data(lang)["stamps"]}
        assert by["veh-first"] == by["veh-all"] == "#vrme-veh"   # vehicles are marked on the progress page itself, not in the guide
        assert by["cat-eggs-1"].endswith("/?layer=eggs")


def test_words_agree_in_spanish_and_styles_use_real_fonts():
    names = [s["name"] for s in passport.data("es")["stamps"]]
    assert not any(n.endswith(": completa") for n in names)      # "Carros, barcos y aviones: completa" doesn't agree
    css = (ROOT / "site" / "assets" / "vr-passport.css").read_text(encoding="utf-8")
    src = (ROOT / "tools" / "site_guides.py").read_text(encoding="utf-8")
    for name in set(re.findall(r"var\((--[a-z0-9-]+)\)", css)):
        assert f"{name}:" in src, name                           # an unknown variable switches the whole font line off
    assert "var(--head)" not in src
