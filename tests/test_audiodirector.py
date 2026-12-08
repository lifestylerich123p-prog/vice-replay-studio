"""Audio director pilot (owner Dec 7): the cheap numpy detectors, the script alignment, the verdict rules and the
blindness of the reviewer. No torch / Whisper / network here: heavy models run only in the isolated venv."""
import inspect
import unittest

import numpy as np

from studio import audiodirector as ad

SR = ad.SR


def speechlike(seconds, seed=0):
    """Amplitude-modulated noise + tone at a narration-like level, never digital silence."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(seconds * SR)) / SR
    env = 0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3 * t))
    x = 0.12 * env * (np.sin(2 * np.pi * 180 * t) + 0.3 * rng.normal(0, 1, len(t)))
    return x.astype(np.float32)


SEGS = [{"start": 0.2, "end": 4.0, "text": "one two three"}, {"start": 4.4, "end": 9.8, "text": "four five six"}]


class SignalTests(unittest.TestCase):
    def test_clean_signal_has_no_clipping_or_inline_silence(self):
        m = ad.signal_measures(speechlike(10), SEGS)
        self.assertEqual(m["clip_events"], [])
        self.assertFalse([e for e in m["silence_events"] if e["inside_line"]])

    def test_clipping_burst_found_at_its_time(self):
        x = speechlike(10)
        a, b = int(5 * SR), int(6.5 * SR)
        x[a:b] = np.clip(x[a:b] * 8, -1, 1)
        ev = ad.signal_measures(x, SEGS)["clip_events"]
        self.assertTrue(ev)
        self.assertAlmostEqual(ev[0][0], 5.0, delta=0.2)

    def test_dropout_inside_a_line_is_flagged_as_inside(self):
        x = speechlike(10)
        x[int(6 * SR):int(7 * SR)] = 0
        ev = [e for e in ad.signal_measures(x, SEGS)["silence_events"] if e["inside_line"]]
        self.assertTrue(ev)
        self.assertAlmostEqual(ev[0]["start"], 6.0, delta=0.05)

    def test_noise_floor_rises_with_added_noise(self):
        x = speechlike(10)
        x[int(4.0 * SR):int(4.4 * SR)] = 0  # a pause between lines
        clean = ad.signal_measures(x, SEGS)["noise_floor_db"]
        noisy = ad.signal_measures(x + np.random.default_rng(1).normal(0, 10 ** (-32 / 20), len(x)).astype(np.float32),
                                   SEGS)["noise_floor_db"]
        self.assertGreater(noisy, clean)


class AlignTests(unittest.TestCase):
    def hyp(self, words):
        return [{"n": w, "s": i * 0.4, "e": i * 0.4 + 0.3, "p": 0.9} for i, w in enumerate(words)]

    def test_deletion_and_substitution(self):
        ops = ad.align(["the", "garage", "is", "north"], self.hyp(["the", "gagare", "north"]))
        kinds = [o[0] for o in ops]
        self.assertIn("del", kinds)
        self.assertIn("sub", kinds)

    def test_exact_match(self):
        ops = ad.align(["a", "b"], self.hyp(["a", "b"]))
        self.assertEqual([o[0] for o in ops], ["ok", "ok"])


def measures(**over):
    r = {"lang": "en",
         "signal": {"clip_events": [], "silence_events": [], "clicks": [], "noise_floor_db": -80.0,
                    "loudness_profile": [0.0] * 200, "end_db": -70.0, "duration": 20.0},
         "speech": {"deletions": [], "substitutions": [], "tail_missing": 0, "median_offset": 0.0},
         "speaker": {"lines": [{"seg": 0, "start": 0.2, "end": 4, "sim_others": 0.9, "sim_ref": 0.85}]}}
    for k, v in over.items():
        r[k].update(v)
    return r


THR = {"clip_min_s": 0.05, "silence_min_s": 0.25, "pq_min": 7.2, "spikiness_noise_max": 15, "bump_db": 4,
       "bump_min_s": 2, "missing_min_letters": 4, "tail_missing_words": 2, "end_db": -30, "sub_min_letters": 6,
       "sub_max_p": 0.6, "offset_center": 0.0, "offset_tol_s": 0.2, "cut_step_s": 0.2, "clip_long_s": 0.5, "voice_min_line_s": 1.6, "sim_ref_min_es": 0.7, "sim_others_min_es": 0.75, "sim_others_min_en": 0.7, "sim_ref_min_en": 0.6}


class DecideTests(unittest.TestCase):
    def test_clean_passes(self):
        self.assertEqual(ad.decide(measures(), THR)[0], "PASS")

    def test_clipping_fails(self):
        v, f = ad.decide(measures(signal={"clip_events": [[5.0, 6.4]]}), THR)
        self.assertEqual(v, "FAIL")
        self.assertEqual(f[0]["type"], "clipping")

    def test_mispronunciation_alone_holds(self):
        v, f = ad.decide(measures(speech={"substitutions": [{"word": "garage", "heard": "gagare", "t": 3, "e": 3.4,
                                                             "p": 0.4, "name": False}]}), THR)
        self.assertEqual(v, "HOLD")
        self.assertEqual(f[0]["type"], "mispronunciation")

    def test_names_are_not_mispronunciation_findings(self):
        v, _ = ad.decide(measures(speech={"substitutions": [{"word": "leonida", "heard": "leonidas", "t": 3, "e": 3.4,
                                                             "p": 0.4, "name": True}]}), THR)
        self.assertEqual(v, "PASS")

    def test_wrong_voice_fails(self):
        v, f = ad.decide(measures(speaker={"lines": [{"seg": 1, "start": 4.4, "end": 9.8, "sim_others": 0.55,
                                                      "sim_ref": 0.5}]}), THR)
        self.assertEqual(v, "FAIL")
        self.assertEqual(f[0]["type"], "wrong_narrator")

    def test_sync_offset_fails(self):
        self.assertEqual(ad.decide(measures(speech={"median_offset": 0.35}), THR)[0], "FAIL")

    def test_audio_cut_mid_clip_fails_at_the_cut(self):
        # lines 2+ start 0.5 s earlier than their captions: audio was removed inside line 1 (Dec 7 dev pattern)
        sp = {"line_offsets": {"0": -0.2, "1": 0.1, "2": -0.45, "3": -0.44}, "line_starts": {"1": 3.0, "2": 7.6},
              "deletions": [{"word": "garage", "t": 6.1, "seg": 1, "name": False}]}
        verdict, f = ad.decide(measures(speech=sp), THR)
        self.assertEqual(verdict, "FAIL")
        cut = [x for x in f if x["type"] == "abrupt_cut"]
        self.assertTrue(cut and cut[0]["start"] <= 6.1 <= cut[0]["end"])
        self.assertFalse([x for x in f if x["type"] == "sync_offset"])  # the step, not a sync error

    def test_steady_offsets_are_not_a_cut(self):
        sp = {"line_offsets": {"0": -0.2, "1": 0.09, "2": 0.14, "3": -0.06}}
        self.assertEqual(ad.decide(measures(speech=sp), THR)[0], "PASS")

    def test_loop_short_ending_on_a_connector_is_not_truncated(self):
        r = measures(signal={"end_db": -20.0}, speech={"script_ends_open": True})
        self.assertEqual(ad.decide(r, THR)[0], "PASS")
        r = measures(signal={"end_db": -20.0}, speech={"script_ends_open": False})
        self.assertEqual(ad.decide(r, THR)[0], "FAIL")

    def test_loop_short_still_fails_when_its_last_words_are_missing(self):
        r = measures(signal={"end_db": -20.0}, speech={"script_ends_open": True, "tail_missing": 3})
        self.assertEqual(ad.decide(r, THR)[0], "FAIL")

    def test_second_approved_narrator_is_not_compared_with_the_default_voice(self):
        line = {"seg": 0, "start": 0.2, "end": 4, "sim_others": 0.95, "sim_ref": 0.55}
        r = measures(speaker={"lines": [line]})
        r.update(lang="es", expected_voice="recorded:everygen-viral-adam", reference_voice_id="piper:es_MX-claude-high")
        self.assertEqual(ad.decide(r, THR)[0], "PASS")
        r["expected_voice"] = "piper:es_MX-claude-high"
        self.assertEqual(ad.decide(r, THR)[0], "FAIL")

    def test_short_lines_are_not_voice_printed(self):
        line = {"seg": 3, "start": 18.0, "end": 19.3, "sim_others": 0.5, "sim_ref": 0.9}
        self.assertEqual(ad.decide(measures(speaker={"lines": [line]}), THR)[0], "PASS")

    def test_site_address_is_normalised_both_ways(self):
        self.assertEqual(ad._norm("vicereplay punto com", "es"), ad._norm("Vicereplay.com", "es"))
        self.assertEqual(ad._norm("vicereplay dot com", "en"), ad._norm("Vice Replay.com", "en"))

    def test_split_thousands_and_dollars_read_like_the_script(self):
        self.assertEqual(ad._norm("$100", "en"), ["one", "hundred", "dollars"])
        self.assertEqual(ad._norm("5,500", "en"), ad._norm("5500", "en"))

    def test_loud_background_for_two_seconds_fails(self):
        prof = [0.0] * 50 + [5.5] * 30 + [0.0] * 120
        v, f = ad.decide(measures(signal={"loudness_profile": prof}), THR)
        self.assertEqual(v, "FAIL")
        self.assertEqual(f[0]["type"], "music_overpower")


class BlindnessTests(unittest.TestCase):
    def test_reviewer_never_reads_the_answer_key(self):
        for fn in (ad.review, ad.signal_measures, ad.speech_measures, ad.speaker_measures, ad.aesthetics, ad.decide):
            self.assertNotIn("key.json", inspect.getsource(fn))

    def test_inputs_carry_no_answers(self):
        src = inspect.getsource(ad.build)
        line = [ln for ln in src.splitlines() if "inputs.append" in ln][0]
        for word in ("defect", "detail", "critical", "source"):
            self.assertNotIn(f'"{word}"', line)

    def test_sets_share_no_video(self):
        names = list(ad.SETS)
        self.assertIn("holdout2", names)
        slugs = {n: {x[0] for x in ad.SETS[n]["defects"] + ad.SETS[n]["clean"]} for n in names}
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                self.assertFalse(slugs[a] & slugs[b], f"{a} and {b} share a video")

    def test_ai_assessment_is_never_called_a_human_listen(self):
        src = inspect.getsource(ad)
        self.assertIn("not a human listen", src)


if __name__ == "__main__":
    unittest.main()


class DecodeLevelTests(unittest.TestCase):
    """Dec 7 pilot: the downmix changed levels twice (stereo -ac 1 = false clipping, mono -ac 2 = clipping hidden)."""

    def _roundtrip(self, channels):
        import shutil
        import tempfile
        from pathlib import Path
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            self.skipTest("ffmpeg not installed")
        x = np.full(SR // 10, 0.84, np.float32)  # -1.5 dBFS
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.wav"
            data = np.stack([x] * channels, axis=1) if channels > 1 else x
            import soundfile as sf
            sf.write(str(p), data, SR, subtype="FLOAT")
            return ad.decode(p)

    def test_mono_keeps_its_level(self):
        y = self._roundtrip(1)
        self.assertAlmostEqual(float(np.abs(y).max()), 0.84, places=2)

    def test_identical_stereo_channels_keep_their_level(self):
        y = self._roundtrip(2)
        self.assertAlmostEqual(float(np.abs(y).max()), 0.84, places=2)
