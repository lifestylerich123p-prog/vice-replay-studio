"""Owner, Nov 26: autonomous publishing only when every mandatory check passes (studio/approvals.py)."""
import datetime as dt
import json

import pytest

from studio import approvals as ap

ET = ap.ET
NOW = dt.datetime(2026, 11, 27, 2, 0, tzinfo=ET)
SLOT = ("2026-11-28", "8:00 AM")


@pytest.fixture
def world(tmp_path, monkeypatch):
    """A tiny project: one map Short, rendered, sources, fact re-check, tests passed, auto-publishing on."""
    for name in ("STORE", "TESTS", "FACTS", "CONFIG"):
        pass
    monkeypatch.setattr(ap, "ROOT", tmp_path)
    monkeypatch.setattr(ap, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(ap, "TESTS", tmp_path / "tests_status.json")
    monkeypatch.setattr(ap, "FACTS", tmp_path / "factchecks.json")
    monkeypatch.setattr(ap, "CONFIG", tmp_path / "channel.json")
    (tmp_path / "content" / "learn").mkdir(parents=True)
    (tmp_path / "content" / "learn" / "uploads.json").write_text("{}")
    ap.CONFIG.write_text(json.dumps({"auto_publish": {"on": True, "max_per_day": 2},
                                     "auto_publish_es": {"on": True, "max_per_day": 2}}))
    ep = {"slug": "gta6-x", "short_title": "GTA 6 x location 🗺️ #GTA6 #Shorts", "short_description": "Where x is.",
          "sources": ["A - a", "B - b"], "short": [{"text": "X is here.", "chart": {"type": "kinetic"}},
                                                    {"text": "In Key Lento.", "chart": {"type": "map", "at": "Key Lento"}}]}
    (tmp_path / "episodes").mkdir()
    epf = tmp_path / "episodes" / "gta6-x.json"
    epf.write_text(json.dumps(ep))
    out = tmp_path / "output" / "gta6-x"
    out.mkdir(parents=True)
    (out / "gta6-x-short.mp4").write_bytes(b"video")
    (out / "gta6-x-short.txt").write_text(f"TITLE\n{ep['short_title']}\n\nDESCRIPTION\nWhere x is.\n")
    ap.FACTS.write_text(json.dumps({"gta6-x": {"date": "2026-11-26", "note": "ok"}}))
    ap.TESTS.write_text(json.dumps({"passed": True, "code": ap.code_hash(), "at": NOW.isoformat()}))
    monkeypatch.setattr(ap, "_probe", lambda v: {"w": 1080, "h": 1920, "audio": True, "dur": 15.0})
    monkeypatch.setattr(ap, "gate", lambda p, *a: ([], []))
    return {"ep": epf, "out": out}


def evaluate(world, publish=SLOT):
    return ap.evaluate(world["ep"], "short", "youtube-en", publish, now=NOW)


def test_all_checks_pass_then_upload_allowed(world):
    assert evaluate(world)["state"] == "AUTO_APPROVED"
    ap.require("gta6-x", "short", "youtube-en", title="GTA 6 x location 🗺️ #GTA6 #Shorts", publish=SLOT, now=NOW)


def test_case1_never_checked_video_is_blocked(world):
    with pytest.raises(ap.Blocked, match="has not passed the publishing gate"):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)


def test_case2_qa_failure_blocks(world, monkeypatch):
    monkeypatch.setattr(ap, "gate", lambda p, *a: (["QC black frames: 1.2 s"], []))
    r = evaluate(world)
    assert r["state"] == "BLOCKED" and "black frames" in r["blockers"][0]
    with pytest.raises(ap.Blocked):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)


def test_case3_timeout_after_upload_is_reconciled_not_reposted(world):
    evaluate(world)
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING")
    ap.set_state("gta6-x", "short", "youtube-en", "FAILED", "timeout")
    with pytest.raises(ap.Blocked, match="reconcile"):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)
    r = ap.reconcile("gta6-x", "short", "youtube-en", found_id="abc123")  # YouTube says it's already there
    assert r["state"] == "SCHEDULED" and r["video_id"] == "abc123"
    with pytest.raises(ap.Blocked):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)


def test_case4_change_after_approval_needs_new_evaluation(world):
    evaluate(world)
    ep = json.loads(world["ep"].read_text())
    ep["short"][1]["text"] = "In Vice City."
    world["ep"].write_text(json.dumps(ep))
    with pytest.raises(ap.Blocked, match="changed after"):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)
    assert json.loads(ap.STORE.read_text())["gta6-x:short:youtube-en"]["state"] == "NEEDS_REVIEW"


def test_case5_missing_sources_or_recheck_hold_the_video(world):
    ep = json.loads(world["ep"].read_text())
    ep["sources"] = ["only one"]
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short.mp4").touch()
    assert evaluate(world)["state"] == "BLOCKED"
    ap.FACTS.write_text("{}")
    ep["sources"] = ["A", "B"]
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short.mp4").touch()
    r = evaluate(world)
    assert r["state"] == "NEEDS_REVIEW" and any("re-checked" in x for x in r["reviews"])


def test_case7_missed_slot_is_never_posted(world):
    evaluate(world)
    later = dt.datetime(2026, 11, 28, 9, 0, tzinfo=ET)
    with pytest.raises(ap.Blocked, match="passed"):
        ap.require("gta6-x", "short", "youtube-en", now=later)
    assert ap.evaluate(world["ep"], "short", "youtube-en", SLOT, now=later)["state"] == "NEEDS_REVIEW"


def test_plan_format_tests_and_limits(world, monkeypatch):
    ep = json.loads(world["ep"].read_text())
    ep["short"][1]["chart"] = {"type": "tier"}
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short.mp4").touch()
    assert any("14-day plan" in x for x in evaluate(world)["reviews"])
    ap.TESTS.write_text(json.dumps({"passed": False}))
    assert any("test suite" in x for x in evaluate(world)["reviews"])
    assert any("YouTube only" in x for x in ap.evaluate(world["ep"], "short", "instagram", SLOT, now=NOW)["reviews"])


def test_two_failures_pause_auto_publishing(world):
    ap.upload_result(False, "500")
    assert ap.auto_cfg()["on"]
    ap.upload_result(False, "500 again")
    assert not ap.auto_cfg()["on"]
    with pytest.raises(ap.Blocked, match="paused"):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)


def test_states_only_move_forward_through_the_gate():
    with pytest.raises(ap.Blocked):
        ap.transition({"state": "RENDERED"}, "UPLOADING")
    with pytest.raises(ap.Blocked):
        ap.transition({"state": "NEEDS_REVIEW"}, "UPLOADING")
    rec = {"state": "AUTO_APPROVED"}
    ap.transition(rec, "UPLOADING")
    ap.transition(rec, "SCHEDULED")
    ap.transition(rec, "PUBLISHED")
    assert rec["state"] == "PUBLISHED"


def test_fact_recheck_does_not_change_the_fingerprint(world):
    ep = json.loads(world["ep"].read_text())
    before = ap.spec_hash(ep, "short")
    ep["facts_checked"] = "2026-11-27"
    assert ap.spec_hash(ep, "short") == before


def test_spanish_channel_needs_a_spanish_render_and_title(world):
    """Owner Nov 26: Vice Replay en Español publishes on its own, never with English text or the English title."""
    ep = json.loads(world["ep"].read_text())
    (world["out"] / "gta6-x-short-es.mp4").write_bytes(b"video-es")
    (world["out"] / "gta6-x-short-es.txt").write_text(f"TITLE\n{ep['short_title']}\n\nDESCRIPTION\nDónde está x.\n")
    r = ap.evaluate(world["ep"], "short", "youtube-es", ("2026-11-28", "12:30 PM"), now=NOW)
    assert r["state"] == "BLOCKED"
    assert any("Spanish line" in x for x in r["blockers"]) and any("Spanish title" in x for x in r["blockers"])
    ep["short_es"] = {"title": "GTA 6: dónde está X 🗺️ #GTA6 #Shorts"}
    for seg in ep["short"]:
        seg["text_es"] = "Está aquí."
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short-es.txt").write_text(f"TITLE\n{ep['short_es']['title']}\n\nDESCRIPTION\nDónde.\n")
    (world["out"] / "gta6-x-short-es.mp4").write_bytes(b"video-es2")
    r = ap.evaluate(world["ep"], "short", "youtube-es", ("2026-11-28", "12:30 PM"), now=NOW)
    assert r["state"] == "AUTO_APPROVED", r
    # each channel has its own approval: the English one is still unchecked
    with pytest.raises(ap.Blocked):
        ap.require("gta6-x", "short", "youtube-en", now=NOW)
    ap.require("gta6-x", "short", "youtube-es", publish=("2026-11-28", "12:30 PM"), now=NOW)


def test_spanish_pause_is_separate(world):
    ap.upload_result(False, "x", "youtube-es")
    ap.upload_result(False, "y", "youtube-es")
    assert not ap.auto_cfg("youtube-es")["on"] and ap.auto_cfg("youtube-en")["on"]


def test_only_the_plan_slots_auto_publish(world):
    """Nov 26: old Spanish slots (1:30 PM, 9:30 AM) were still in the queue; only the plan's times may post."""
    r = evaluate(world, publish=("2026-11-28", "1:30 PM"))
    assert r["state"] == "NEEDS_REVIEW" and any("not an auto-publishing slot" in x for x in r["reviews"])
    r = ap.evaluate(world["ep"], "short", "youtube-es", ("2026-11-28", "8:00 AM"), now=NOW)
    assert any("not an auto-publishing slot" in x for x in r["reviews"])
    assert ap.auto_cfg("youtube-es")["slots"] == ["12:30 PM", "7:00 PM"]


def _spanish(world):
    ep = json.loads(world["ep"].read_text())
    ep["short_es"] = {"title": "GTA 6: dónde está X 🗺️ #GTA6 #Shorts"}
    for seg in ep["short"]:
        seg["text_es"] = "Está aquí."
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short-es.txt").write_text(f"TITLE\n{ep['short_es']['title']}\n\nDESCRIPTION\nDónde.\n")
    (world["out"] / "gta6-x-short-es.mp4").write_bytes(b"video-es")
    return ep


def test_english_only_edit_keeps_the_spanish_render_and_approval(world, monkeypatch):
    """Phase 3 #10: the Spanish gate no longer waits for English re-renders after an English-only change."""
    from studio import renderdeps
    monkeypatch.setattr(renderdeps, "ROOT", ap.ROOT)
    ep = _spanish(world)
    es_video = world["out"] / "gta6-x-short-es.mp4"
    renderdeps.write(es_video, ep, "short", "es")
    es_slot = ("2026-11-28", "12:30 PM")
    assert ap.evaluate(world["ep"], "short", "youtube-es", es_slot, now=NOW)["state"] == "AUTO_APPROVED"
    ep["short"][0]["text"] = "X is right here."          # English wording only
    ep["short_title"] = "GTA 6 x location: found it 🗺️ #GTA6 #Shorts"
    world["ep"].write_text(json.dumps(ep))
    assert renderdeps.status(es_video, ep, "short", "es", world["ep"]) == "current"
    ap.require("gta6-x", "short", "youtube-es", publish=es_slot, now=NOW)  # still approved
    r = ap.evaluate(world["ep"], "short", "youtube-es", es_slot, now=NOW)
    assert r["state"] == "AUTO_APPROVED", r


def test_shared_change_invalidates_both_languages(world, monkeypatch):
    from studio import renderdeps
    monkeypatch.setattr(renderdeps, "ROOT", ap.ROOT)
    ep = _spanish(world)
    es_video = world["out"] / "gta6-x-short-es.mp4"
    renderdeps.write(es_video, ep, "short", "es")
    before = (ap.spec_hash(ep, "short", "youtube-en"), ap.spec_hash(ep, "short", "youtube-es"))
    ep["short"][1]["chart"] = {"type": "map", "at": "Vice Beach"}   # a shared visual
    assert renderdeps.status(es_video, ep, "short", "es", world["ep"]) == "stale-video"
    after = (ap.spec_hash(ep, "short", "youtube-en"), ap.spec_hash(ep, "short", "youtube-es"))
    assert before[0] != after[0] and before[1] != after[1]
    ep2 = dict(ep, sources=["A", "B", "C"])                         # shared facts
    assert ap.spec_hash(ep2, "short", "youtube-es") != after[1]


def test_spanish_title_change_needs_only_meta_refresh(world, monkeypatch):
    from studio import renderdeps
    monkeypatch.setattr(renderdeps, "ROOT", ap.ROOT)
    ep = _spanish(world)
    es_video = world["out"] / "gta6-x-short-es.mp4"
    renderdeps.write(es_video, ep, "short", "es")
    ep["short_es"]["title"] = "GTA 6: el lugar SECRETO de X 🗺️ #GTA6 #Shorts"
    assert renderdeps.status(es_video, ep, "short", "es") == "stale-package"
    renderdeps.write_package(es_video, ep, "short", "es")
    assert renderdeps.status(es_video, ep, "short", "es") == "current"


def test_upload_needs_the_exact_file_that_passed_qa(world):
    """Phase 3 #15: SHA-256 of the approved video is checked right before sending."""
    evaluate(world)
    video = world["out"] / "gta6-x-short.mp4"
    ap.require("gta6-x", "short", "youtube-en", video=video, publish=SLOT, now=NOW)
    video.write_bytes(b"a different file")
    with pytest.raises(ap.Blocked, match="SHA-256"):
        ap.require("gta6-x", "short", "youtube-en", video=video, publish=SLOT, now=NOW)


# Impl 002.3 #4 (owner Dec 6): "A corrected script must not authorize an outdated rendered video."
REMOVED = {"claim": "Leonida is GTA 4 + GTA 5 + RDR2 combined", "keywords": ["combined", "GTA 4"]}


def _with_removed_claim(world, monkeypatch):
    from studio import renderdeps
    monkeypatch.setattr(renderdeps, "ROOT", ap.ROOT)
    ep = json.loads(world["ep"].read_text())
    ep["short"][0]["headline"] = "Bigger than GTA 4 and 5 combined"      # the card as it was rendered
    video = world["out"] / "gta6-x-short.mp4"
    renderdeps.write(video, ep, "short", "en")                           # manifest + on-screen snapshot of that render
    ep["short"][0]["headline"] = "Bigger than GTA 5"                      # the script is corrected afterwards
    ep["claims_removed"] = [REMOVED]
    world["ep"].write_text(json.dumps(ep))
    return ep, video


def test_corrected_script_never_approves_the_outdated_render(world, monkeypatch):
    ep, video = _with_removed_claim(world, monkeypatch)
    r = evaluate(world)
    assert r["state"] != "AUTO_APPROVED"
    text = " ".join(r["blockers"])
    assert "what it's made of changed since it was rendered" in text           # fingerprint: inputs differ
    assert "removed claim still in the render" in text and "shown" in text    # and the render itself still says it


def test_render_files_are_checked_even_when_the_fingerprint_matches(world, monkeypatch):
    """A manifest written for the corrected script (e.g. adopted) can't hide narration/captions the video still has."""
    from studio import renderdeps
    ep, video = _with_removed_claim(world, monkeypatch)
    renderdeps.write(video, ep, "short", "en")                           # fingerprint now matches the corrected script
    video.with_suffix(".timings.json").write_text(json.dumps(
        [{"start": 0.2, "end": 3.0, "text": "It's GTA 4 and 5 combined.", "text_es": ""}]))
    r = evaluate(world)
    assert r["state"] != "AUTO_APPROVED"
    assert any("removed claim still in the render (gta6-x-short.timings.json[0].text)" in b for b in r["blockers"])
    video.with_suffix(".timings.json").write_text(json.dumps([{"start": 0.2, "end": 3.0, "text": "Bigger than GTA 5."}]))
    assert evaluate(world)["state"] == "AUTO_APPROVED"


def test_removed_claim_on_the_linked_page_holds_the_video(world, monkeypatch, tmp_path):
    from studio import sitelinks
    site = tmp_path / "site"
    page = site / "guides" / "gta-6-map-size" / "index.html"
    page.parent.mkdir(parents=True)
    monkeypatch.setattr(sitelinks, "SITE", site)
    ep = json.loads(world["ep"].read_text())
    ep.update(site_target="/guides/gta-6-map-size/", claims_removed=[REMOVED])
    world["ep"].write_text(json.dumps(ep))
    page.write_text("<p>Leonida is about as big as <b>GTA 4</b>, GTA 5 and RDR2 combined.</p>")
    r = evaluate(world)
    assert any("still on the linked page /guides/gta-6-map-size/" in b for b in r["blockers"]), r["blockers"]
    page.write_text("<p>Leonida is bigger than GTA 5. GTA 4 is a different game.</p><p>" + "x " * 150 + "combined</p>")
    r = evaluate(world)
    assert not any("linked page" in b for b in r["blockers"]), r["blockers"]


def test_cli_evaluate_without_at_keeps_the_booked_slot(world, monkeypatch):
    """Dec 6: running `approvals evaluate` without --at as a check set the record's publish slot to null."""
    evaluate(world)
    monkeypatch.setattr("sys.argv", ["approvals", "evaluate", str(world["ep"])])
    ap.main()
    assert json.loads(ap.STORE.read_text())["gta6-x:short:youtube-en"]["publish"] == list(SLOT)
