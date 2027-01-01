"""Jan 1, 2027 outside viewers: a Short that stops on "because"/"porque" looks broken (blocked); weak openers and
"comment yes" closers are advice only."""
import unittest

from studio import preflight as P


def ep(last, last_es="", first="kinetic"):
    return {"short": [{"text": "The crab is here.", "text_es": "El cangrejo está aquí.", "chart": {"type": first}},
                      {"text": last, "text_es": last_es, "chart": {"type": "kinetic"}}]}


class Endings(unittest.TestCase):
    def test_cut_off_endings_are_found_in_both_languages(self):
        for t, es in (("Found it? Comment yes, because", ""), ("Found it?", "Comenta que sí, porque"), ("And that's why, so…", ""),
                      ("Ok.", "Dímelo abajo, porque...")):
            self.assertTrue(P.cut_off(ep(t, es)), (t, es))

    def test_whole_sentences_pass(self):
        for t, es in (("How much was your fee?", "¿Qué carro te salió a ti?"), ("Would you do that?", "¿Y tú qué?"),
                      ("You won't believe why.", "Nadie sabe por qué."), ("", "")):
            self.assertEqual(P.cut_off(ep(t, es)), [], (t, es))

    def test_check_blocks_the_cut(self):
        self.assertTrue([b for b in P.check(ep("Tell me, because"))[0] if b.startswith("ending:")])

    def test_openers_and_begging_are_advice(self):
        self.assertEqual(P.opening_advice(ep("How many tries?")), [])
        self.assertEqual(len(P.opening_advice(ep("Found it? Comment yes.", first="list"))), 2)


if __name__ == "__main__":
    unittest.main()
