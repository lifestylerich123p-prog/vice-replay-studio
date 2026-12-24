"""studio.watchreadout (Dec 24; docs/EXPERIMENT-BACKLOG.md B3 music on/off, B4 how-to structure): published Shorts by
sound plan / look / How-To length at matched ages, offline.

Every input is synthetic (registries, episodes, gate records, retention files, snapshots, the git history reader);
nothing here reads or writes the live content/learn files, calls the network or runs a subprocess (one test makes its
own throwaway git repo to check the history reader)."""
import builtins
import datetime as dt
import json
import pathlib
import shutil
import socket
import subprocess
import urllib.request

import pytest

from studio import watchreadout as wr

ET = wr.ET
UTC = dt.timezone.utc
NOW = dt.datetime(2026, 12, 31, 12, 0, tzinfo=ET)
CFG = {"howto": {"on": True, "category": "how-to", "categories": ["how-to", "tutorial"]}}


def _pub(day, hour=13):
    return dt.datetime(2026, 12, day, hour, 0, tzinfo=UTC)


# vid: (slug, published, views at 24 h / 72 h / 7 d or None for "no snapshot")
SHORTS_EN = {
    "S1": ("silent-howto", _pub(10), (100, 200, 300)),
    "S2": ("bed-howto", _pub(12), (300, 400, 600)),
    "S3": ("bed-map", _pub(14), (500, 700, 900)),
    "S4": ("mixed-lang", _pub(20), (50, 80, 120)),       # published silent; the file now has a bed + sound 2
    "S5": ("new-sound", _pub(26), (40, 90, None)),       # sound 2, 5 days old at NOW: no 7 d yet
}


def _snaps(shorts):
    out = {}
    for vid, (_, pub, views) in shorts.items():
        for i, h in enumerate((24, 72, 168)):
            if views[i] is None:
                continue
            for dh in (-1, 1):
                out.setdefault(pub + dt.timedelta(hours=h + dh), {})[vid] = views[i]
    return sorted(out.items())


EPISODES = {
    "silent-howto": {"category": "how-to", "music": "none", "sfx": False},
    "bed-howto": {"category": "how-to"},
    "bed-map": {"category": "location"},
    "mixed-lang": {"category": "how-to", "sound": 2, "look": 2, "mood": "bright"},   # keys added for the ES re-render
    "new-sound": {"category": "how-to", "sound": 2, "look": 2, "mood": "bright"},
    "es-silent": {"category": "how-to", "music": "none", "es_only": True},
    "es-bed": {"category": "how-to", "es_only": True},
}


@pytest.fixture
def world(tmp_path):
    learn, eps = tmp_path / "learn", tmp_path / "episodes"
    learn.mkdir()
    eps.mkdir()
    for slug, ep in EPISODES.items():
        (eps / f"{slug}.json").write_text(json.dumps(dict(ep, slug=slug)))
    reg_en = {vid: {"slug": s, "item": "short", "title": s} for vid, (s, _, _) in SHORTS_EN.items()}
    reg_en["S6"] = {"slug": "bed-map", "item": "main"}                                   # long video: not a Short
    reg_en["S7"] = {"slug": "bed-howto", "item": "short", "retired": "never public"}
    reg_en["S8"] = {"slug": "new-sound", "item": "short"}                               # scheduled (gate slot later)
    reg_es = {"E1": {"slug": "es-silent", "item": "short"}, "E2": {"slug": "es-bed", "item": "short"}}
    (learn / "uploads.json").write_text(json.dumps(reg_en))
    (learn / "uploads-es.json").write_text(json.dumps(reg_es))
    audit = {"en": {"shorts": [{"id": v, "published": p.isoformat(), "visibility": "public"}
                               for v, (_, p, _) in SHORTS_EN.items()]},
             "es": {"shorts": [{"id": "E1", "published": _pub(15).isoformat(), "visibility": "public"},
                               {"id": "E2", "published": _pub(16).isoformat(), "visibility": "public"}]}}
    (learn / "growth-audit.json").write_text(json.dumps(audit))
    (learn / "approvals.json").write_text(json.dumps({
        "new-sound:short:youtube-en": {"state": "SCHEDULED", "publish": ["2027-01-05", "8:00 AM"], "duration": 18.0},
        "es-silent:short:youtube-es": {"state": "PUBLISHED", "duration": 24.0},
        "es-bed:short:youtube-es": {"state": "PUBLISHED", "duration": 25.0}}))
    (learn / "approved_queue.json").write_text(json.dumps({"items": []}))
    per = list(range(100, 60, -2))  # per-second curve: 100 at 0 s, 92 at 4 s, 86 at 7 s
    retention = [
        {"id": "S1", "views": 900, "avg_pct": 60.0, "length_sec": 24, "per_second": per, "end_kept_pct": 30},
        {"id": "S2", "views": 900, "avg_pct": 70.0, "length_sec": 25, "per_second": per, "end_kept_pct": 40},
        {"id": "S3", "views": 9, "avg_pct": 0, "length_sec": 18, "per_second": None, "end_kept_pct": None},  # < 10 views
        {"id": "S4", "views": 300, "avg_pct": 80.0, "length_sec": 22, "per_second": per[:6], "end_kept_pct": 50},
        {"id": "S5", "views": 120, "avg_pct": 90.0, "length_sec": 17, "per_second": per, "end_kept_pct": 60},  # < 7 d
    ]
    rf = learn / "retention.json"
    rf.write_text(json.dumps(retention))
    stamp = dt.datetime(2026, 12, 30, 12, 0, tzinfo=UTC).timestamp()
    import os
    os.utime(rf, (stamp, stamp))
    (learn / "analytics-es.json").write_text(json.dumps({"from": "2026-11-24", "to": "2026-12-29", "videos": [
        {"video": "E1", "views": 50, "averageViewDuration": 12, "averageViewPercentage": 50.0},
        {"video": "E2", "views": 5, "averageViewDuration": 20, "averageViewPercentage": 80.0}]}))
    # what each episode looked like when committed before its Short went out
    committed = {"mixed-lang": {"category": "how-to", "music": "none", "sfx": False},
                 "new-sound": dict(EPISODES["new-sound"])}

    def history(slug, before):
        ep = committed.get(slug)
        return (dict(ep, slug=slug), "git copy (test)") if ep else (None, "no git copy before publishing")

    snaps = _snaps(SHORTS_EN) + [(_pub(15) + dt.timedelta(hours=h), {"E1": v}) for h, v in ((23, 10), (25, 12))]
    return {"learn": learn, "episodes": eps, "history": history, "snaps": sorted(snaps), "tmp": tmp_path}


def _run(world, **kw):
    args = dict(now=NOW, snaps=world["snaps"], learn=world["learn"], episodes=world["episodes"], config=CFG,
                history=world["history"], output=world["tmp"] / "output")
    args.update(kw)
    return wr.readout(**args)


@pytest.fixture
def offline(monkeypatch):
    def blocked(*a, **k):
        raise AssertionError("the readout touched the network or ran a subprocess")
    for target, name in ((urllib.request, "urlopen"), (socket.socket, "connect"), (subprocess, "run"),
                         (subprocess, "Popen")):
        monkeypatch.setattr(target, name, blocked)


def test_groups_by_the_sound_plan_of_the_published_render(world, offline):
    en = _run(world)["langs"]["en"]
    rows = {r["video"]: r for r in en["rows"]}
    assert set(rows) == {"S1", "S2", "S3", "S4", "S5"}                    # main, retired and scheduled left out
    assert {s["video"] for s in en["skipped"]} == {"S7", "S8"}
    assert [rows[v]["sound"] for v in ("S1", "S2", "S3", "S4", "S5")] == ["silent", "bed-on", "bed-on", "silent", "sound-2"]
    # S4: the episode file now says sound 2 + a bed (the Spanish re-render), but its pre-publish copy was silent and it
    # went out by Dec 23: an old-engine silent render, on the "before" side
    assert rows["S4"]["keys"] == {"music": "none", "sfx": False, "sound": None, "look": None}
    assert rows["S4"]["side"] == "before" and "old engine" in rows["S4"]["keys_from"]
    assert rows["S5"]["side"] == "after" and rows["S5"]["look"] == "look-2"
    assert en["sound"]["silent"]["n"] == 2 and en["sound"]["bed-on"]["n"] == 2 and en["sound"]["sound-2"]["n"] == 1


def test_matched_age_views_and_missing_is_none_never_zero(world, offline):
    en = _run(world)["langs"]["en"]
    rows = {r["video"]: r for r in en["rows"]}
    assert [rows["S1"]["views"][a]["views"] for a in ("24h", "72h", "7d")] == [100, 200, 300]
    assert rows["S5"]["views"]["7d"] == {"views": None, "status": "not reached"}
    s2 = en["sound"]["sound-2"]
    assert s2["views"]["7d"] == {"median": None, "n": 0} and s2["n_matched"] == 0
    assert en["sound"]["bed-on"]["views"]["72h"] == {"median": 550.0, "n": 2}


def test_sound2_with_nothing_published_reads_no_data_yet(world, offline):
    for slug in ("new-sound",):
        (world["episodes"] / f"{slug}.json").unlink()
    en = _run(world)["langs"]["en"]
    assert en["sound"]["sound-2"] == {"n": 0, "reading": "no data yet"}
    assert en["look"]["look-2"] == {"n": 0, "reading": "no data yet"}
    comp = {(c["a"], c["b"]): c for c in en["comparisons"]}
    assert comp[("sound-2", "bed-on")]["result"].startswith("no data yet")
    assert en["pairs"]["sound-2 vs bed-on"]["summary"] == {"n": 0, "reading": "no data yet"}
    txt = wr.text(_run(world))
    assert "| sound-2 | 0 | - |" in txt and "sound-2 vs bed-on: no data yet" in txt


def test_english_retention_rules(world, offline):
    rows = {r["video"]: r for r in _run(world)["langs"]["en"]["rows"]}
    r1 = rows["S1"]["retention"]
    assert (r1["pct_viewed"], r1["at_7s"], r1["drop_4_7"], r1["end_kept"]) == (60.0, 86, 6, 30)
    assert rows["S3"]["retention"]["pct_viewed"] is None and "under 10 views" in rows["S3"]["retention"]["status"]
    assert rows["S4"]["retention"]["at_7s"] is None and rows["S4"]["retention"]["pct_viewed"] == 80.0  # short curve
    assert rows["S5"]["retention"]["pct_viewed"] is None and "younger than 7 d" in rows["S5"]["retention"]["status"]


def test_length_fit_residual_and_howto_length_bands(world, offline):
    en = _run(world)["langs"]["en"]
    fit = en["retention"]["length_fit"]
    assert fit["n"] == 3                                   # S1, S2, S4 (S3 under 10 views, S5 too young)
    rows = {r["video"]: r for r in en["rows"]}
    assert sum(rows[v]["retention"]["resid"] for v in ("S1", "S2", "S4")) == pytest.approx(0, abs=0.2)
    assert rows["S5"]["band"] == "15-20 s" and rows["S1"]["band"] == "21-29 s"
    assert set(en["howto_length"]) == {"15-20 s", "21-29 s"}
    assert en["howto_length"]["21-29 s"]["n"] == 3 and en["howto_length"]["15-20 s"]["n"] == 1


def test_spanish_has_averages_only_and_says_so(world, offline):
    es = _run(world)["langs"]["es"]
    rows = {r["video"]: r for r in es["rows"]}
    assert rows["E1"]["retention"]["pct_viewed"] == 50.0 and rows["E1"]["retention"]["at_7s"] is None
    assert rows["E2"]["retention"]["pct_viewed"] is None                  # 5 views in the window
    assert rows["E1"]["length"] == 24.0 and rows["E1"]["length_from"] == "gate record duration"
    assert "average % viewed only" in es["spanish_note"] and "analytics-es.json" in es["retention"]["source"]
    assert es["retention"]["length_fit"] is None                         # fewer than 3 Shorts
    assert "| silent | 1 (0) |" in wr.text(_run(world, langs=("es",)))


def test_straddle_flags_comparisons_and_pairs_across_the_change(world, offline):
    en = _run(world)["langs"]["en"]
    comp = {(c["a"], c["b"]): c for c in en["comparisons"]}
    assert comp[("sound-2", "bed-on")]["straddle"].startswith("STRADDLE")
    assert comp[("silent", "bed-on")]["straddle"] is None               # both old-engine renders
    assert comp[("silent", "bed-on")]["views_ratio_72h"] == round(140 / 550, 2)
    silent_bed = en["pairs"]["silent vs bed-on"]["pairs"]
    assert [(p["a"], p["b"]) for p in silent_bed] == [("silent-howto", "bed-howto")]   # same category + band, 2 days
    assert silent_bed[0]["straddle"] is None and silent_bed[0]["pct_viewed_diff"] == -10.0


def test_pairs_need_same_category_band_and_14_days():
    def row(slug, day, cat="how-to", length=24.0, keys=None, engine=None):
        at = _pub(day)
        return {"slug": slug, "_at": at, "category": cat, "band": wr.band(length), "keys": keys or {}, "engine": engine,
                "views": {lab: {"views": None} for lab in ("24h", "72h", "7d")},
                "retention": {k: None for k in wr.RETENTION_KEYS}}
    a = [row("a1", 1), row("a2", 1, cat="location"), row("a3", 1, length=12)]
    b = [row("b-far", 20), row("b1", 3), row("b2", 4)]
    ps = wr.pairs(a, b)
    assert [(p["a"], p["b"]) for p in ps] == [("a1", "b1")]               # nearest, once; others unmatched
    assert wr.pairs([row("a", 1)], [row("b", 16)]) == []                 # 15 days apart
    # Dec 23 straddle rule: renders that differ in sound/look keys, or in two known renderer code hashes
    new = wr.pairs([row("n", 26, keys={"sound": 2, "look": 2})], [row("o", 20)])
    assert new[0]["straddle"] == "STRADDLE: renders differ in sound/look keys (Dec 23 renderer change)"
    code = wr.pairs([row("n", 26, engine="aaa")], [row("o", 25, engine="bbb")])
    assert "renderer code hash" in code[0]["straddle"]
    assert wr.pairs([row("n", 26, engine="aaa")], [row("o", 25)])[0]["straddle"] is None  # unknown engine: keys rule
    assert wr.pair_summary(new)["straddles"] == 1


def test_unknown_render_keys_are_listed_not_grouped(world, offline):
    en = _run(world, history=lambda slug, before: (None, "no git copy before publishing"))["langs"]["en"]
    skipped = {s["video"]: s["why"] for s in en["skipped"]}
    assert skipped["S4"].startswith("unknown: the episode got sound/look keys after this Short was published")
    assert "S5" not in skipped                                           # published after the change: file now
    # keys in the file now but not in the pre-publish commit of a post-change Short: unknown
    en = _run(world, history=lambda slug, before: ({"category": "how-to"}, "git copy (test)"))["langs"]["en"]
    assert {s["video"] for s in en["skipped"]} >= {"S5"}


def test_pre_change_render_never_counts_as_new_engine(world, offline):
    en = _run(world, history=lambda slug, before: ({"sound": 2, "look": 2}, "git copy (test)"))["langs"]["en"]
    rows = {r["video"]: r for r in en["rows"]}
    assert rows["S1"]["sound"] == "bed-on" and rows["S1"]["look"] == "look-1" and rows["S1"]["side"] == "before"


def test_engine_code_only_from_a_manifest_written_before_publishing(world):
    out = world["tmp"] / "output" / "new-sound"
    out.mkdir(parents=True)
    man = out / "new-sound-short.inputs.json"
    man.write_text(json.dumps({"engine": {"code": "abcdef1234567890", "sound": 2, "look": 2}}))
    import os
    early = _pub(25).timestamp()
    os.utime(man, (early, early))
    assert wr.engine_code("new-sound", "short", "en", _pub(26), world["tmp"] / "output") == "abcdef123456"
    late = _pub(27).timestamp()
    os.utime(man, (late, late))
    assert wr.engine_code("new-sound", "short", "en", _pub(26), world["tmp"] / "output") is None
    assert wr.engine_code("missing", "short", "es", _pub(26), world["tmp"] / "output") is None


def test_save_writes_both_files_and_keeps_the_other_language(world, offline, tmp_path):
    jf, mf = tmp_path / "wr.json", tmp_path / "wr.md"
    wr.save(_run(world), jf, mf)
    wr.save(_run(world, langs=("es",)), jf, mf)
    data = json.loads(jf.read_text())
    assert list(data["langs"]) == ["en", "es"] and data["langs"]["en"]["published_measured"] == 5
    assert "## English channel" in mf.read_text() and "## Spanish channel" in mf.read_text()
    assert not list(tmp_path.glob("*.tmp"))


@pytest.fixture
def sealed(monkeypatch):
    def blocked(*a, **k):
        raise AssertionError("--help read data, touched the network or wrote a file")
    real_open = builtins.open

    def guarded_open(file, mode="r", *a, **k):
        if any(c in str(mode) for c in "wax+"):
            blocked()
        return real_open(file, mode, *a, **k)
    for target, name in ((urllib.request, "urlopen"), (subprocess, "run"), (subprocess, "Popen"),
                         (pathlib.Path, "write_text"), (pathlib.Path, "write_bytes"), (pathlib.Path, "mkdir"),
                         (socket.socket, "connect"), (wr, "readout"), (wr, "save")):
        monkeypatch.setattr(target, name, blocked)
    monkeypatch.setattr(builtins, "open", guarded_open)


def test_help_and_unknown_options_print_usage_and_change_nothing(sealed, capsys):
    assert wr.main(["--help"]) == 0
    assert "usage: python -m studio.watchreadout" in capsys.readouterr().out
    for bad in (["--lang"], ["--lang", "fr"], ["--offline"], ["--save", "--x"], ["en"], ["--save", "-h"]):
        code = wr.main(bad)
        assert code == (0 if "-h" in bad else 2), bad
    assert wr.parse(["--lang", "es", "--save"]) == ({"langs": ["es"], "save": True, "json": False}, None)
    assert wr.parse([]) == ({"langs": ["en", "es"], "save": False, "json": False}, None)


@pytest.mark.skipif(not shutil.which("git"), reason="git not installed")
def test_git_episode_reads_the_copy_committed_before_publishing(tmp_path):
    repo = tmp_path / "repo"
    (repo / "episodes").mkdir(parents=True)
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@example.invalid", "HOME": str(tmp_path), "PATH": __import__("os").environ["PATH"]}

    def git(*args, when=None):
        e = dict(env, **({"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when} if when else {}))
        subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=e)
    git("init", "-q")
    f = repo / "episodes" / "x.json"
    f.write_text(json.dumps({"slug": "x", "music": "none"}))
    git("add", ".")
    git("commit", "-qm", "silent", when="2026-12-18T12:00:00+00:00")
    f.write_text(json.dumps({"slug": "x", "sound": 2, "look": 2}))
    git("commit", "-qam", "keys", when="2026-12-24T03:00:00+00:00")
    ep, why = wr.git_episode("x", _pub(20), root=repo)
    assert ep == {"slug": "x", "music": "none"} and "git" in why
    ep, _ = wr.git_episode("x", _pub(26), root=repo)
    assert ep.get("sound") == 2
    assert wr.git_episode("x", _pub(1), root=repo)[0] is None           # nothing committed before
    assert wr.git_episode("nope", _pub(26), root=repo)[0] is None
