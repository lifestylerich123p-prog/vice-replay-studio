"""Security review Dec 27, 2026: the page security policy, what the privacy pages say, and plain pin text."""
import json
import os
import re
import tempfile
import unittest
from pathlib import Path

from studio import csp, sitecheck, sitelinks

ROOT = Path(__file__).resolve().parents[1]
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")
PAGE = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>x</title>'
        '<script type="application/ld+json">{"a":1}</script><script src="/js/a.js"></script></head>'
        '<body><script>var a = "ñ";</script></body></html>')
# every counted event -> the words that tell a visitor about it (EN, ES); a new event without its line fails here
SAID = {"mark": ("a spot marked", "marcar o desmarcar un lugar"), "uncompleted": ("unmarked", "desmarcar"),
        "filter": ("a filter or search", "un filtro o búsqueda"), "reset": ("a progress reset", "reiniciar el progreso"),
        "vehicle": ("a vehicle marked", "marcar un vehículo"), "guide": ("a guide opened from the map", "abrir una guía desde el mapa"),
        "export": ("a backup exported", "exportar"), "import": ("imported", "importar una copia"),
        "route": ("a route shown", "ver una ruta"), "gift": ("the gift finder", "buscador de regalos"),
        "install": ("installed as an app", "instalar el sitio como app"), "standalone": ("home screen", "pantalla de inicio"),
        "answer": ("an answer opened", "abrir una respuesta"), "ask": ("the answers search", "la búsqueda de respuestas"),
        "next": ("the next spot opened from a guide", "abrir el siguiente lugar desde una guía"),
        "cheats": ("the cheat finder used", "el de trucos"),
        "challenges": ("the challenge list used", "usar la lista de desafíos"),
        "aff": ("Amazon or Razer link was clicked", "enlace de Amazon o Razer"),
        "affrz": ("Amazon or Razer link was clicked", "enlace de Amazon o Razer"),
        "clock": ("the night clock started", "iniciar el reloj nocturno")}


class PolicyTest(unittest.TestCase):
    def test_one_policy_before_any_script_and_stable(self):
        doc = csp.add(PAGE, True)
        self.assertEqual(len(csp.TAG.findall(doc)), 1)
        self.assertLess(doc.index("Content-Security-Policy"), doc.index("<script"))
        self.assertEqual(csp.add(doc, True), doc)
        self.assertEqual(csp.add(doc, False), PAGE)
        self.assertEqual(csp.policy(PAGE).count("'sha256-"), 1)   # the JSON-LD block and the file don't need one
        self.assertNotIn("unsafe-inline", csp.policy(PAGE).split("style-src")[0])

    def test_check_reports_missing_stale_and_inline(self):
        good = csp.add(PAGE, True)
        self.assertEqual(csp.problems("/x/", good), [])
        self.assertTrue(csp.problems("/x/", PAGE))
        self.assertTrue(csp.problems("/x/", good.replace("var a", "var b")))
        for bad in ('<form onsubmit="return false">', "<a href='javascript:x()'>y</a>"):
            self.assertTrue(csp.problems("/x/", good.replace("<body>", "<body>" + bad)), bad)

    def test_apply_leaves_git_alone(self):
        with tempfile.TemporaryDirectory() as t:
            for rel in ("index.html", ".git/a.html"):
                (Path(t) / rel).parent.mkdir(exist_ok=True)
                (Path(t) / rel).write_text(PAGE)
            self.assertEqual((csp.apply(t, True), csp.apply(t, True)), (1, 0))
            self.assertEqual((Path(t) / ".git/a.html").read_text(), PAGE)


class PrivacyPagesTest(unittest.TestCase):
    def setUp(self):
        if not (SITE / "privacy/index.html").exists():
            self.skipTest("no site checkout")
        self.src = (ROOT / "tools" / "site_guides.py").read_text()
        self.en = self.src[self.src.index('page("privacy/"'):self.src.index('page("es/privacidad/"')]
        self.es = self.src[self.src.index('page("es/privacidad/"'):self.src.index('page("terms/"')]

    def test_every_counted_event_is_disclosed(self):
        self.assertEqual(set(sitelinks.EVENTS), set(SAID))
        plain = lambda s: re.sub(r"<[^>]+>", "", s)
        for name, (en, es) in SAID.items():
            self.assertIn(en, plain(self.en), name)
            self.assertIn(es, plain(self.es), name)

    def test_every_enabled_merchant_and_network_is_named(self):
        for m in json.loads((ROOT / "site/affiliates.json").read_text())["merchants"].values():
            if m.get("enabled"):
                for page in (self.en, self.es):
                    self.assertIn(m["name"], page)
                    self.assertIn(m["network"].split()[0], page)

    def test_old_wrong_sentences_are_gone(self):
        for s in ("goes straight to the store", "va directo a la tienda", "nothing extra is stored", "no se guarda nada extra"):
            self.assertNotIn(s, self.en + self.es)


class PinTextTest(unittest.TestCase):
    def test_markup_in_a_pin_is_refused(self):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "pins.json"
            pin = {"id": "a", "cat": "eggs", "src": ["A", "B"], "en": {"t": "A & B", "d": "d"}, "es": {"t": "A y B", "d": "d"}}
            f.write_text(json.dumps({"cats": [{"id": "eggs"}], "pins": [pin]}))
            self.assertEqual(sitecheck.check_pins(f), [])
            pin["en"]["d"] = "<img src=x>"
            f.write_text(json.dumps({"cats": [{"id": "eggs"}], "pins": [pin]}))
            self.assertEqual(len(sitecheck.check_pins(f)), 1)

    def test_map_writes_pin_text_escaped(self):
        js = (ROOT / "site/assets/vr-map-v2.js").read_text()
        for raw in ('". " + p.t', '". " + t.p.t', '"<br>" + p.d', '<i>" + p.when', '": " + p.s'):
            self.assertNotIn(raw, js)


if __name__ == "__main__":
    unittest.main()
