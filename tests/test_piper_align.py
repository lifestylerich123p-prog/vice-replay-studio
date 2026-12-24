"""Dec 23: exact Spanish caption timing from Piper's own phoneme alignments (studio/make_video.py).

Offline and fast: synthesis is mocked (fake alignment files, fake child packages); only the last test touches the real
voice, and only when its model and onnx are already here."""
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import pytest

from studio import make_video as mv
from studio import pronounce

SR = 1000  # fake sample rate: 1 sample = 1 ms, so spans read as milliseconds


def _phonemes(*words, punct_after=None, lead=50, per=100, pause=300, tail=40):
    """A fake Piper sentence: BOS, each word's phonemes (one 'phoneme' per letter, `per` samples each) separated by
    spaces (10 samples), `punct_after` = {word index: ","} adds a punctuation pause, then EOS."""
    al = [["^", lead]]
    for k, w in enumerate(words):
        if k:
            al.append([" ", 10])
        for c in w:
            al.append([c, per])
        if punct_after and k in punct_after:
            al.append([punct_after[k], pause])
    al.append(["$", tail])
    return {"samples": sum(n for _, n in al), "phonemes": al}


def _meta(spoken, sentences, words, source=None, lang="es"):
    return {"sample_rate": SR, "lines": [{"text": spoken, "words": words}], "sentences": sentences,
            "v": 1, "spoken": spoken, "source": spoken if source is None else source, "lang": lang}


def _write(tmp_path, meta, name="vo_00"):
    wav = tmp_path / f"{name}.wav"
    wav.write_bytes(b"RIFF" + name.encode() * 300)
    meta = dict(meta, wav_sha256=hashlib.sha256(wav.read_bytes()).hexdigest())
    mv.alignment_path(wav).write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    return wav


@pytest.fixture
def terms(monkeypatch):
    table = {}
    monkeypatch.setattr(pronounce, "terms", lambda lang: table)
    return table


# ---- phonemes -> spoken words ------------------------------------------------------------------------------------

def test_phoneme_words_split_on_spaces_and_drop_punctuation():
    assert mv._phoneme_words("dˈos mˈil βeintjˈuno,") == ["dˈos", "mˈil", "βeintjˈuno"]
    assert mv._phoneme_words(", .") == []


def test_spoken_word_spans_leave_out_start_silence_and_punctuation_pauses():
    # "hola, mundo": BOS 50 | h o l a (400) | "," pause 300 | " " 10 | m u n d o (500) | EOS
    s = _phonemes("hola", "mundo", punct_after={0: ","})
    t = mv._piper_spoken_times(_meta("hola, mundo", [s], ["ola,", "mundo"]))
    assert t == [(0.05, 0.45), (0.76, 1.26)]


def test_one_spoken_word_can_make_several_phoneme_words():
    # "en 2021" -> espeak reads the number as three words; it was also phonemized alone ("dos mil beintiuno")
    s = _phonemes("en", "dos", "mil", "beintiuno")
    t = mv._piper_spoken_times(_meta("en 2021", [s], ["en", "dˈos mˈil βeintjˈuno"]))
    assert len(t) == 2
    assert t[1][0] == pytest.approx(t[0][1] + 0.01)  # starts right after "en" + the space
    assert t[1][1] == pytest.approx((s["samples"] - 40) / SR)  # ends at the last phoneme (EOS left out)


def test_spans_continue_across_sentences():
    a, b = _phonemes("uno"), _phonemes("dos")
    t = mv._piper_spoken_times(_meta("Uno. Dos.", [a, b], ["uno.", "dos."]))
    assert t[1][0] == pytest.approx((a["samples"] + 50) / SR)


def test_counts_that_do_not_add_up_give_none():
    s = _phonemes("dos", "mil")  # in context: 2 phoneme words
    assert mv._piper_spoken_times(_meta("2000", [s], ["dˈos mˈil βeinte"])) is None  # alone: 3
    assert mv._piper_spoken_times(_meta("dos mil", [s], ["dos"])) is None  # 1 word recorded for 2 spoken


def test_missing_or_broken_alignments_give_none():
    s = _phonemes("hola")
    assert mv._piper_spoken_times(_meta("hola", [dict(s, phonemes=None)], ["ola"])) is None
    assert mv._piper_spoken_times(_meta("hola", [dict(s, samples=s["samples"] + 1)], ["ola"])) is None


# ---- respelling groups -------------------------------------------------------------------------------------------

def test_respelled_word_maps_to_its_whole_spoken_group(terms):
    terms.update({"PS5": "pe ese cinco", "Vice City": "Váis Síti", "Grassrivers": "Grass Ríver"})
    text = "Juega en PS5, Vice City y Grassrivers."
    assert pronounce.apply(text, "es") == "Juega en pe ese cinco, Váis Síti y Grass Ríver."
    assert mv._respell_groups(text, "es") == [([0], [0]), ([1], [1]), ([2], [2, 3, 4]), ([3, 4], [5, 6]),
                                              ([5], [7]), ([6], [8, 9])]


def test_respelling_groups_need_the_line_that_was_spoken(terms):
    terms.update({"PS5": "pe ese cinco"})
    assert mv._respell_groups("en PS5", "es", spoken="en pe ese cinco")
    assert mv._respell_groups("en PS5", "es", spoken="en PS5") is None  # the dictionary changed since the voice


def test_several_words_into_another_count_is_ambiguous(terms):
    terms.update({"Pay 'n' Spray": "Peiansprei"})  # 3 displayed words -> 1 spoken: which word starts when?
    assert mv._respell_groups("al Pay 'n' Spray", "es") is None


def test_no_respellings_is_one_to_one(terms):
    assert mv._respell_groups("Toma un bote.", "es") == [([0], [0]), ([1], [1]), ([2], [2])]


# ---- piper_word_times / word_times -----------------------------------------------------------------------------

def test_piper_word_times_give_the_displayed_word_its_spoken_span(tmp_path, terms):
    terms.update({"PS5": "pe ese cinco"})
    spoken = "en pe ese cinco, hoy"
    s = _phonemes("en", "pe", "ese", "sinko", "oi", punct_after={3: ","})
    wav = _write(tmp_path, _meta(spoken, [s], ["en", "pˈe", "ˈese", "sˈinko,", "ˈoi"], source="en PS5, hoy"))
    t = mv.piper_word_times("en PS5, hoy", wav)
    sp = mv._piper_spoken_times(json.loads(mv.alignment_path(wav).read_text()))
    assert t == [sp[0], (sp[1][0], sp[3][1]), sp[4]]


def test_word_times_prefers_piper_and_skips_whisper(tmp_path, terms, monkeypatch):
    called = []
    monkeypatch.setattr(mv, "align_words", lambda *a: called.append(a) or [(9, 9)])
    wav = _write(tmp_path, _meta("toma un bote", [_phonemes("toma", "un", "bote")], ["toma", "un", "bote"]))
    assert len(mv.word_times("toma un bote", wav, "es")) == 3
    assert called == []


@pytest.mark.parametrize("break_it", ["no file", "other wav", "say line", "count mismatch", "no alignments",
                                      "bad json", "old format"])
def test_anything_off_falls_back_to_whisper(tmp_path, terms, monkeypatch, break_it):
    called = []
    monkeypatch.setattr(mv, "align_words", lambda *a: called.append(a) or ["whisper"])
    meta = _meta("toma un bote", [_phonemes("toma", "un", "bote")], ["toma", "un", "bote"])
    if break_it == "say line":  # the voice read a "say_es" line, the caption shows text_es
        meta["source"] = "toma una lancha"
    if break_it == "count mismatch":
        meta["lines"][0]["words"] = ["toma", "un", "bo te"]
    if break_it == "no alignments":
        meta["sentences"][0]["phonemes"] = None
    if break_it == "old format":
        meta["v"] = 0
    wav = _write(tmp_path, meta)
    if break_it == "no file":
        mv.alignment_path(wav).unlink()
    if break_it == "other wav":  # e.g. Kokoro wrote the same file name after Piper failed
        wav.write_bytes(b"RIFF" + b"kokoro" * 300)
    if break_it == "bad json":
        mv.alignment_path(wav).write_text("{", encoding="utf-8")
    assert mv.piper_word_times("toma un bote", wav) is None
    assert mv.word_times("toma un bote", wav, "es") == ["whisper"]
    assert called == [("toma un bote", wav, "es")]


def test_english_kokoro_line_keeps_whisper_timing(tmp_path, monkeypatch):
    monkeypatch.setattr(mv, "align_words", lambda *a: ("whisper", a))
    wav = tmp_path / "vo_00.wav"
    wav.write_bytes(b"RIFF" + b"\0" * 2000)
    assert mv.word_times("Find the shoe store", wav) == ("whisper", ("Find the shoe store", wav, "en"))


# ---- piper_tts: one seeded child, alignment file bound to the final wav ------------------------------------------

def _fake_voice(tmp_path, monkeypatch):
    monkeypatch.setattr(mv, "VOICE_DIR", tmp_path)
    monkeypatch.setattr(mv, "peak_limit", lambda wav: None)
    (tmp_path / "es_MX-claude-high.onnx").write_bytes(b"x")


def test_piper_tts_writes_alignments_bound_to_the_wav(tmp_path, monkeypatch):
    _fake_voice(tmp_path, monkeypatch)
    seen = []

    def fake_run(cmd, **kw):
        seen.append(cmd)
        side = cmd[cmd.index("-c") + 3]
        Path(cmd[cmd.index("-f") + 1]).write_bytes(b"RIFF" + b"\1" * 2000)
        Path(side).write_text(json.dumps({"sample_rate": SR, "lines": [], "sentences": []}))
        return type("R", (), {"returncode": 0, "stderr": ""})()
    monkeypatch.setattr(mv.subprocess, "run", fake_run)
    wav = mv.piper_tts("en pe ese cinco", "piper:es_MX-claude-high", 1.08, tmp_path / "vo_00.wav", source="en PS5")
    meta = json.loads(mv.alignment_path(wav).read_text(encoding="utf-8"))
    assert meta["wav_sha256"] == hashlib.sha256(Path(wav).read_bytes()).hexdigest()
    assert (meta["v"], meta["spoken"], meta["source"], meta["lang"]) == (1, "en pe ese cinco", "en PS5", "es")
    assert len(seen) == 1 and not list(tmp_path.glob("*.part"))


def test_piper_tts_reruns_the_plain_cli_when_the_aligned_run_fails(tmp_path, monkeypatch):
    _fake_voice(tmp_path, monkeypatch)
    old = mv.alignment_path(tmp_path / "vo_00.wav")
    old.write_text('{"v": 1}')  # stale file from an earlier render
    seen = []

    def fake_run(cmd, **kw):
        seen.append(cmd)
        if cmd[cmd.index("-c") + 3]:  # aligned run: fails (e.g. onnx can't read the model)
            return type("R", (), {"returncode": 1, "stderr": "boom"})()
        Path(cmd[cmd.index("-f") + 1]).write_bytes(b"RIFF" + b"\2" * 2000)
        return type("R", (), {"returncode": 0, "stderr": ""})()
    monkeypatch.setattr(mv.subprocess, "run", fake_run)
    wav = mv.piper_tts("Hola.", "piper:es_MX-claude-high", 1.08, tmp_path / "vo_00.wav", take=2)
    assert Path(wav).exists() and not old.exists()
    assert [c[c.index("-c") + 2] for c in seen] == ["3", "3"]  # same seed both times: the same reading
    assert seen[1][seen[1].index("-c") + 3] == ""


def test_tts_hands_piper_the_line_before_respellings(tmp_path, monkeypatch, terms):
    terms.update({"PS5": "pe ese cinco"})
    got = {}
    monkeypatch.setattr(mv, "piper_tts", lambda text, voice, speed, wav, take=0, source=None:
                        got.update(text=text, source=source) or wav)
    mv.tts("Juega en PS5.", "piper:es_MX-claude-high", "+8%", tmp_path / "vo_00")
    assert got == {"text": "Juega en pe ese cinco.", "source": "Juega en PS5."}


# ---- the child script itself, against fake packages (no model, no onnxruntime) -----------------------------------

FAKE_PIPER = '''
import wave
class SynthesisConfig:
    def __init__(self, length_scale=None):
        self.length_scale = length_scale
class _A:
    def __init__(self, p, n):
        self.phoneme, self.num_samples = p, n
class _Chunk:
    def __init__(self, n):
        self.audio_int16_array = [0] * n
        self.audio_int16_bytes = b"\\0\\0" * n
        self.phoneme_alignments = [_A("^", 2), _A("o", n - 4), _A("$", 2)]
class _Cfg:
    sample_rate = 22050
class PiperVoice:
    config = _Cfg()
    @staticmethod
    def load(model_path, config_path=None, use_cuda=False, espeak_data_dir=None, download_dir=None,
             include_alignments=False):
        assert include_alignments
        return PiperVoice()
    def synthesize(self, text, cfg, include_alignments=False):
        yield _Chunk(int(1000 * cfg.length_scale))
    def phonemize(self, text):
        return [list(text.lower())]
'''
FAKE_CLI = '''
import sys, wave
a = sys.argv
with wave.open(a[a.index("-f") + 1], "wb") as w:
    w.setframerate(22050); w.setsampwidth(2); w.setnchannels(1); w.writeframes(b"\\1\\0" * 777)
'''


@pytest.mark.parametrize("onnx", [True, False])
def test_child_script_uses_the_api_with_onnx_and_the_cli_without(tmp_path, onnx):
    pk = tmp_path / "pk"
    (pk / "piper_tts").mkdir(parents=True)
    (pk / "piper_tts" / "__init__.py").write_text(FAKE_PIPER)
    (pk / "piper_tts" / "__main__.py").write_text(FAKE_CLI)
    (pk / "onnxruntime.py").write_text("seed = None\ndef set_seed(s):\n    global seed; seed = s\n")
    if onnx:
        (pk / "onnx").mkdir()
        (pk / "onnx" / "__init__.py").write_text("")
    else:  # hide any onnx installed here: find_spec("onnx") is None, as in an environment without the extra
        (pk / "sitecustomize.py").write_text("import sys\nsys.modules['onnx'] = None\n")
    side, wav = tmp_path / "vo.align.json.part", tmp_path / "vo.wav"
    env = dict(os.environ, PYTHONPATH=str(pk))
    r = subprocess.run([sys.executable, "-c", mv._PIPER_SEEDED, "1", str(side), "-m", "m.onnx", "-f", str(wav),
                        "--length_scale", "0.926"], input="Hola mundo.", text=True, capture_output=True, env=env,
                       cwd=tmp_path, timeout=60)
    assert r.returncode == 0, r.stderr
    with wave.open(str(wav)) as w:
        frames = w.getnframes()
    if onnx:
        meta = json.loads(side.read_text(encoding="utf-8"))
        assert frames == 926 == meta["sentences"][0]["samples"]
        assert meta["lines"] == [{"text": "Hola mundo.", "words": ["hola", "mundo."]}]
        assert [p for p, _ in meta["sentences"][0]["phonemes"]] == ["^", "o", "$"]
    else:
        assert frames == 777 and not side.exists()


def test_child_script_writes_alignments_when_the_module_is_called_piper(tmp_path):
    # Dec 24: piper-tts 1.8.0 has the same API but its module is `piper` (1.9 renamed it to `piper_tts`). The ops
    # worker's container had 1.8.0: no timing file, two failed tests, and a night's uploads nearly held for it.
    pk = tmp_path / "pk"
    (pk / "piper").mkdir(parents=True)
    (pk / "piper" / "__init__.py").write_text(FAKE_PIPER)
    (pk / "piper" / "__main__.py").write_text(FAKE_CLI)
    (pk / "onnxruntime.py").write_text("def set_seed(s):\n    pass\n")
    (pk / "onnx").mkdir()
    (pk / "onnx" / "__init__.py").write_text("")
    (pk / "sitecustomize.py").write_text("import sys\nsys.modules['piper_tts'] = None\n")  # hide the installed one
    side, wav = tmp_path / "vo.align.json.part", tmp_path / "vo.wav"
    r = subprocess.run([sys.executable, "-c", mv._PIPER_SEEDED, "1", str(side), "-m", "m.onnx", "-f", str(wav),
                        "--length_scale", "0.926"], input="Hola mundo.", text=True, capture_output=True,
                       env=dict(os.environ, PYTHONPATH=str(pk)), cwd=tmp_path, timeout=60)
    assert r.returncode == 0, r.stderr
    meta = json.loads(side.read_text(encoding="utf-8"))
    with wave.open(str(wav)) as w:
        assert w.getnframes() == 926 == meta["sentences"][0]["samples"]


# ---- the real voice (skipped unless its model and onnx are already here) -----------------------------------------

@pytest.mark.skipif(not (mv.VOICE_DIR / "es_MX-claude-high.onnx").exists() or importlib.util.find_spec("onnx") is None,
                    reason="Piper voice model or onnx not installed")
def test_real_piper_line_gets_one_span_per_displayed_word(tmp_path):
    text = "Juega en PS5, Vice City."
    wav = mv.tts(text, "piper:es_MX-claude-high", "+8%", tmp_path / "vo_00")
    t = mv.piper_word_times(text, wav)
    assert t and len(t) == len(text.split())
    assert all(a <= b for a, b in t) and all(x[0] <= y[0] for x, y in zip(t, t[1:]))
    with wave.open(str(wav)) as w:
        assert t[-1][1] <= w.getnframes() / w.getframerate()


def test_child_script_falls_back_to_the_cli_when_piper_is_too_old(tmp_path):
    # review Dec 23: a piper-tts whose PiperVoice.load has no include_alignments parameter must use the CLI, unchanged
    pk = tmp_path / "pk"
    (pk / "piper_tts").mkdir(parents=True)
    old = FAKE_PIPER.replace("download_dir=None,\n             include_alignments=False):\n        assert include_alignments\n",
                             "download_dir=None):\n")
    assert "include_alignments=False):\n        assert" not in old
    (pk / "piper_tts" / "__init__.py").write_text(old)
    (pk / "piper_tts" / "__main__.py").write_text(FAKE_CLI)
    (pk / "onnxruntime.py").write_text("def set_seed(s):\n    pass\n")
    (pk / "onnx").mkdir()
    (pk / "onnx" / "__init__.py").write_text("")
    side, wav = tmp_path / "vo.align.json.part", tmp_path / "vo.wav"
    r = subprocess.run([sys.executable, "-c", mv._PIPER_SEEDED, "1", str(side), "-m", "m.onnx", "-f", str(wav),
                        "--length_scale", "0.926"], input="Hola mundo.", text=True, capture_output=True,
                       env=dict(os.environ, PYTHONPATH=str(pk)), cwd=tmp_path, timeout=60)
    assert r.returncode == 0, r.stderr
    with wave.open(str(wav)) as w:
        assert w.getnframes() == 777
    assert not side.exists()


@pytest.mark.skipif(not (mv.VOICE_DIR / "es_MX-claude-high.onnx").exists() or importlib.util.find_spec("onnx") is None,
                    reason="Piper voice model or onnx not installed")
def test_real_aligned_path_audio_is_byte_identical_to_the_cli(tmp_path):
    # review Dec 23: the API path is now the main one; a piper-tts/onnx bump in the lock must not change the audio
    model = mv.VOICE_DIR / "es_MX-claude-high.onnx"
    text = "Dónde encontrar el Pegassi Toros en GTA 6."
    cli, api = tmp_path / "cli.wav", tmp_path / "api.wav"
    r1 = mv._piper_run(text, 2, "", model, cli, 0.926)
    r2 = mv._piper_run(text, 2, tmp_path / "api.align.json", model, api, 0.926)
    assert r1.returncode == 0 and r2.returncode == 0, (r1.stderr[-400:], r2.stderr[-400:])
    assert (tmp_path / "api.align.json").exists() and not (tmp_path / "cli.align.json").exists()
    assert hashlib.sha256(cli.read_bytes()).hexdigest() == hashlib.sha256(api.read_bytes()).hexdigest()
