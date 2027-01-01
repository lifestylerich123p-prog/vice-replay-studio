"""Owner Nov 30 (universal search): one index per language, built only from existing structured data; an English page
never appears in the Spanish index; every map pin, every indexable guide and every vehicle is findable."""
import html
import json
import os
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = Path(os.environ.get("VICEREPLAY_SITE") or ROOT.parent / "vicereplay-site")


@unittest.skipUnless((SITE / "js/search-en.json").exists(), "built site not present")
class SearchIndex(unittest.TestCase):
    def load(self, lang):
        return json.loads((SITE / f"js/search-{lang}.json").read_text())

    def test_languages_are_separate(self):
        en, es = self.load("en"), self.load("es")
        self.assertTrue(all(not i[3].startswith("/es/") for i in en["items"]))
        self.assertTrue(all(i[3].startswith("/es/") for i in es["items"]))

    def test_every_pin_vehicle_and_sitemap_guide_is_indexed(self):
        pins = json.loads((ROOT / "site/map-pins.json").read_text())["pins"]
        vehicles = json.loads((ROOT / "site/vehicles.json").read_text())["vehicles"]
        for lang, sm, prefix in (("en", "sitemap.xml", "/guides/"), ("es", "sitemap-es.xml", "/es/guias/")):
            idx = self.load(lang)
            urls = {i[3] for i in idx["items"]}
            for p in pins:
                self.assertTrue(any(u.endswith("#" + p["id"]) for u in urls), f"{lang}: pin {p['id']}")
            self.assertEqual(sum(1 for i in idx["items"] if i[0] == "vehicle"), len(vehicles))
            guides = {u for u in re.findall(r"<loc>https://vicereplay\.com(/[^<]+)</loc>", (SITE / sm).read_text())
                      if u.startswith(prefix) and u.count("/") == (3 if lang == "en" else 4)}
            missing = sorted(g for g in guides if g not in urls and "mapa-gta-6" not in g and "map-leonida" not in g)
            self.assertFalse(missing, f"{lang}: guides missing from search: {missing[:5]}")

    def test_small_enough_to_load_on_demand(self):
        """Loaded only when the search box is used. Dec 6: quick answers made the file bigger; the Nov 30 bound still
        holds for everything else, and the whole file must stay small as sent (GitHub Pages sends it gzipped).
        Dec 24: 30 KB -> 40 KB as sent once repeated questions were removed (66 guides now): still less than one guide
        picture, and only fetched when someone uses the search box."""
        import gzip
        for lang in ("en", "es"):
            raw = (SITE / f"js/search-{lang}.json").read_bytes()
            rest = [i for i in json.loads(raw)["items"] if i[0] != "answer"]
            self.assertLess(len(json.dumps(rest, ensure_ascii=False, separators=(",", ":")).encode()), 60 * 1024)
            self.assertLess(len(gzip.compress(raw)), 40 * 1024)

    def test_a_place_does_not_repeat_its_own_words(self):
        """Jan 1: the words a place is found by never repeat its title or each other (they cost 1 KB as sent)."""
        for lang in ("en", "es"):
            for it in self.load(lang)["items"]:
                if it[0] in ("spot", "place"):
                    words = it[4].lower().split()
                    self.assertEqual(len(words), len(set(words)), it[:4])
                    self.assertFalse([w for w in words if w in it[2].lower().split()], it[:4])

    def test_an_answer_without_a_title_finds_it_in_its_guide(self):
        """Dec 30: the title isn't repeated in every answer; the page's own row in the same file has it."""
        for lang in ("en", "es"):
            items = self.load(lang)["items"]
            titles = {i[3]: i[2] for i in items if i[0] == "guide"}
            self.assertEqual([i[3] for i in items if i[0] == "answer" and not (i[1] or titles.get(i[3].split("#")[0]))], [])
        home = (SITE / "index.html").read_text()
        self.assertIn('x[1]||G[x[3].split("#")[0]]', home)

    def test_a_question_is_answered_once_by_the_page_about_it(self):
        for lang in ("en", "es"):
            answers = [i for i in self.load(lang)["items"] if i[0] == "answer"]
            qs = [re.sub(r"\W+", " ", i[2].lower()).strip() for i in answers]
            self.assertEqual(sorted(q for q in set(qs) if qs.count(q) > 1), [], lang)
        where = next(i for i in self.load("en")["items"] if i[0] == "answer" and i[2].lower() == "where is the ghost ship in gta 6?")
        self.assertEqual(where[3], "/guides/gta-6-ghost-ship/#faq")

    def test_answers_are_our_published_quick_answers(self):
        """Dec 6 (owner, companion #6: answers grounded only in verified Vice Replay content): every answer is a
        question + answer already published in that page's FAQ data, links to its Quick answers section, carries the
        page's date, never repeats a claim a fact-check cut, and never comes from a pre-launch page with an update note."""
        cut = [c["phrase"].lower() for c in json.loads((ROOT / "content/learn/cut-claims.json").read_text())["claims"]
               if c.get("phrase")]
        for lang in ("en", "es"):
            answers = [i for i in self.load(lang)["items"] if i[0] == "answer"]
            self.assertGreater(len(answers), 20, lang)
            pages = {}
            for kind, title, q, url, a, upd in answers:
                # Dec 21: or one card of the Ask Vice Replay page (studio/answers.py: public Shorts, confirmed claims)
                ask = url.split("#")[0] in ("/answers/", "/es/respuestas/")
                self.assertTrue(url.endswith("#faq") or ask, url)
                self.assertTrue(upd, url)
                self.assertFalse([c for c in cut if c in (q + " " + a).lower()], url)
                path = url.split("#")[0].strip("/")
                doc = pages.get(path) or pages.setdefault(path, (SITE / path / "index.html").read_text())
                self.assertIn(f'id="{url.split("#")[1]}"' if ask else '<h2 id="faq">', doc, url)
                self.assertNotIn('class="note update"', doc, url)
                faq = {}
                for block in re.findall(r'(?s)<script type="application/ld\+json">(.*?)</script>', doc):
                    for d in json.loads(block) if block.strip().startswith("[") else [json.loads(block)]:
                        if d.get("@type") == "FAQPage":
                            faq.update({e["name"]: e["acceptedAnswer"]["text"] for e in d["mainEntity"]})
                if ask:  # Dec 29: read from the visible card; the structured data only repeats the newest few
                    card = re.search(rf'(?s)<article class="vra" id="{re.escape(url.split("#")[1])}"[^>]*><h3>(.*?)</h3><p>(.*?)</p>', doc)
                    self.assertTrue(card, url)
                    faq = {html.unescape(card.group(1)): html.unescape(card.group(2))}
                full = faq.get(q)
                self.assertTrue(full, f"{url}: {q}")
                self.assertFalse([c for c in cut if c in full.lower()], url)
                # Dec 27: a long answer is indexed as the part the results list shows: the exact start of the published one
                if len(full) > 180:
                    self.assertTrue(a.endswith("…") and len(a) > 100, f"{url}: {q}")
                    self.assertTrue(full.startswith(a[:-1] + " "), f"{url}: {q}")
                else:
                    self.assertEqual(full, a, f"{url}: {q}")


if __name__ == "__main__":
    unittest.main()
