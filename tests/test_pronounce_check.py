"""Spanish pronunciation dictionary + pre-render check (owner Nov 30). Dictionary and respelling map must agree;
'avoid' / 'safe wording' words are blocked in free-voice narration with the approved wording offered; lines voiced
with a paid file are never re-voiced; the Whisper cache key depends on the exact spoken text and voice only."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from studio import pronounce_check as pc


def ep(*lines, audio=None):
    return {"short": [dict({"text_es": t}, **({"audio_es": audio} if audio else {})) for t in lines]}


class Dictionary(unittest.TestCase):
    def test_in_sync_with_the_renderer_map(self):
        self.assertEqual(pc.sync_problems(), [])

    def test_every_avoid_entry_has_evidence_and_a_replacement(self):
        d, _ = pc.load()
        for e in d["entries"]:
            if e["status"] in ("avoid", "safe wording"):
                self.assertTrue(e.get("use_instead"), e["word"])
                self.assertTrue(e.get("tests"), e["word"])

    def test_bounded_rounds(self):
        d, _ = pc.load()
        for e in d["entries"]:
            variants = {t["variant"] for t in e.get("tests", []) if t.get("date") == "2026-11-30"}
            self.assertLessEqual(len(variants), d["rules"]["max_variants_per_round"] + 1, e["word"])  # +1 = the safe wording

    def test_drift_is_reported(self):
        d, terms = pc.load()
        terms = dict(terms, **{"Vice City": "Vais Siti"})
        self.assertTrue(any("Vice City" in p for p in pc.sync_problems(d, terms)))


class Static(unittest.TestCase):
    def test_guias_blocked_with_fuentes_offered(self):
        r = pc.static(ep("Está junto a la casa de Jason, según las guías."))[0]
        self.assertTrue(r["block"])
        self.assertIn("fuentes", r["block"][0])

    def test_guia_singular_and_unaccented(self):
        self.assertTrue(pc.static(ep("La guia dice que sí."))[0]["block"])

    def test_safe_wording_and_homophone(self):
        self.assertIn("autopista Sunbelt", pc.static(ep("Sigue por Sunbelt Highway al norte."))[0]["block"][0])
        self.assertIn("no necesitas cuenta", pc.static(ep("Es gratis y sin cuenta, así que"))[0]["block"][0])

    def test_a_line_never_starts_with_the_games_name(self):
        """Dec 30: "GTA seis tiene..." was heard as "que te hace..." in 19 of 19 checks; later in the line it is fine."""
        for line in ("GTA seis tiene cinco capítulos.", "¡GTA 6 ya salió!"):
            self.assertIn("starts with 'GTA'", pc.static(ep(line))[0]["block"][0])
        for line in ("En GTA 6 hay un tanque gratis.", "Sí, puedes jugar GTA seis sin internet."):
            self.assertEqual(pc.static(ep(line))[0]["block"], [])
        self.assertEqual(pc.static(ep("GTA seis ya salió.", audio="media/voice/x/es/seg1.wav"))[0]["block"], [])

    def test_clean_line_and_respelled_name(self):
        r = pc.static(ep("Vice City es Miami de verdad."))[0]
        self.assertEqual(r["block"], [])
        self.assertIn("Vice City", r["respelled"][0])

    def test_paid_voice_lines_are_not_blocked(self):
        self.assertEqual(pc.static(ep("Según las guías, sí.", audio="media/voice/x/es/seg1.wav"))[0]["block"], [])

    def test_untested_english_name_is_flagged(self):
        self.assertIn("Howe Dairy", pc.static(ep("Cerca de Howe Dairy, al este."))[0]["untested"])

    def test_a_voice_only_line_is_what_gets_checked(self):
        """Dec 24: the check spoke the caption, so a voice-only fix (say_es) was never tested."""
        e = ep("Tu monitor gamer va lento.")
        self.assertTrue(pc.static(e)[0]["block"])
        e["short"][0]["say_es"] = "Tu monitor guéimer va lento."
        self.assertEqual(pc.static(e)[0]["block"], [])
        self.assertEqual(pc.spoken_lines(e), {"short[0]": "Tu monitor guéimer va lento."})
        said = []
        with mock.patch("studio.make_video.tts", lambda t, *a: said.append(t) or "x.wav"), \
                mock.patch("studio.vice.qc.transcribe", lambda *a, **k: [{"w": w} for w in "Tu monitor gamer va lento.".split()]), \
                tempfile.TemporaryDirectory() as td:
            r = pc.whisper(e, cache_path=Path(td) / "c.json")[0]
        self.assertEqual(said, ["Tu monitor guéimer va lento."])
        self.assertEqual((r["match"], r["text"]), (1.0, "Tu monitor gamer va lento."))

    def test_cache_key(self):
        self.assertEqual(pc._key("piper:es", "hola"), pc._key("piper:es", "hola"))
        self.assertNotEqual(pc._key("piper:es", "hola"), pc._key("piper:es", "hola."))


if __name__ == "__main__":
    unittest.main()
