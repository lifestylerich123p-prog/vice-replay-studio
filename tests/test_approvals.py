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
    monkeypatch.setattr(ap, "QUEUE", tmp_path / "content" / "learn" / "approved_queue.json")
    (tmp_path / "content" / "learn").mkdir(parents=True)
    # Dec 23 (upgrade scan round 2 GH-1): the Short holds its slot (the evaluate command only writes at a booked slot)
    ap.QUEUE.write_text(json.dumps({"items": [{"slug": "gta6-x", "item": "short", "en": list(SLOT)}]}))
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


# ---------- Dec 22 audit fixes (publish chain) ----------

def test_pc2_interrupted_upload_is_reconciled_after_the_lease(world):
    """Audit PC-2: a run killed mid-upload left UPLOADING forever (only found_id or FAILED were handled)."""
    evaluate(world)
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING", "upload started")
    soon = dt.datetime.now(ET) + dt.timedelta(minutes=5)
    assert ap.reconcile("gta6-x", "short", "youtube-en", now=soon)["state"] == "UPLOADING"   # may still be uploading
    later = dt.datetime.now(ET) + ap.UPLOAD_LEASE + dt.timedelta(minutes=2)
    r = ap.reconcile("gta6-x", "short", "youtube-en", now=later)                            # nothing on YouTube
    assert r["state"] == "AUTO_APPROVED" and [h[2] for h in r["history"][-2:]] == ["FAILED", "AUTO_APPROVED"]
    assert ap.auto_cfg()["failures"] == 1                                                    # counts toward the pause


def test_pc2_interrupted_upload_found_on_youtube_gets_its_real_id(world):
    evaluate(world)
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING", "upload started")
    r = ap.reconcile("gta6-x", "short", "youtube-en", found_id="Zz0_testid1")
    assert r["state"] == "SCHEDULED" and r["video_id"] == "Zz0_testid1"


def test_pc3_reconcile_never_stores_a_description_as_the_video_id(world):
    """Audit PC-3: 'on the channel (same title)' was stored as video_id and crashed verify for both channels."""
    evaluate(world)
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING")
    ap.set_state("gta6-x", "short", "youtube-en", "FAILED", "timeout")
    r = ap.reconcile("gta6-x", "short", "youtube-en", found_id="on the channel (same title)")
    assert r["state"] == "FAILED" and "video_id" not in r                                   # held, never a fake id


def _verify_world(world, monkeypatch, records, answer):
    """Records already SCHEDULED in the store; `answer(url)` is what YouTube returns. Returns the calls made."""
    from studio import youtube_upload
    import http.client
    ap.STORE.write_text(json.dumps(records))
    monkeypatch.setattr(ap, "VERIFY_LOG", world["out"] / "verify.jsonl")
    calls = []

    def req(method, url, tok, body=None, **k):
        if any(c.isspace() for c in url):   # what http.client does with a space in the URL (before any connection)
            raise http.client.InvalidURL(f"URL can't contain control characters. {url!r}")
        calls.append((method, url, body))
        return answer(method, url), {}
    monkeypatch.setattr(youtube_upload, "req", req)
    monkeypatch.setattr(youtube_upload, "token", lambda *a: "tok")
    return calls


def _sched(vid, day="2026-11-28", t="8:00 AM", **kw):
    return {"slug": "gta6-x", "item": "short", "platform": "youtube-en", "state": "SCHEDULED", "video_id": vid,
            "publish": [day, t], "title": "GTA 6 x", **kw}


def test_pc3_verify_skips_a_bad_video_id_and_still_checks_the_others(world, monkeypatch):
    good = "Zz0_testid1"
    calls = _verify_world(world, monkeypatch, {"a:short:youtube-en": _sched(good),
                                                "b:short:youtube-en": _sched("on the channel (same title)")},
                          lambda m, u: {"items": [{"id": good, "status": {"privacyStatus": "public"}}]})
    lines = ap.verify(now=dt.datetime(2026, 11, 28, 9, 0, tzinfo=ET))
    assert any(line.startswith("PUBLISHED") and good in line for line in lines), lines
    assert any("BAD VIDEO ID" in line for line in lines), lines
    assert len(calls) == 1 and calls[0][1].endswith(f"id={good}")
    store = json.loads(ap.STORE.read_text())
    assert store["a:short:youtube-en"]["state"] == "PUBLISHED" and store["b:short:youtube-en"]["state"] == "SCHEDULED"


def test_pc6_emergency_stop_blocks_the_missed_schedule_fix(world, monkeypatch, tmp_path):
    """Audit PC-6: `approvals verify --fix` made a video public with the emergency stop on."""
    from studio import safety
    stop = tmp_path / "emergency-stop.json"
    stop.write_text(json.dumps({"stopped": True, "why": "owner check", "at": "2026-11-28T13:00:00Z"}))
    monkeypatch.setattr(safety, "STOP", stop)
    vid = "Zz0_testid1"
    late = {"id": vid, "status": {"privacyStatus": "private", "uploadStatus": "processed",
                                  "publishAt": "2026-11-28T13:00:00Z"}}
    calls = _verify_world(world, monkeypatch, {"a:short:youtube-en": _sched(vid)}, lambda m, u: {"items": [late]})
    lines = ap.verify(now=dt.datetime(2026, 11, 28, 8, 40, tzinfo=ET), fix=True)
    assert not [c for c in calls if c[0] == "PUT"], calls                                 # nothing made public
    assert any("NOT PUBLIC (missed-schedule)" in line for line in lines), lines
    log = [json.loads(x) for x in (world["out"] / "verify.jsonl").read_text().splitlines()]
    assert "EMERGENCY STOP" in log[-1]["fix_refused"]
    stop.write_text(json.dumps({"stopped": False}))                                        # stop off: the safe fix runs
    calls.clear()
    ap.verify(now=dt.datetime(2026, 11, 28, 8, 40, tzinfo=ET), fix=True)
    assert [c for c in calls if c[0] == "PUT"]


def test_pc7_an_approval_to_post_now_expires(world):
    """Audit PC-7: a "--at now" approval never expired, so it could be used days later with stale facts."""
    assert evaluate(world, publish="now")["state"] == "AUTO_APPROVED"
    ap.require("gta6-x", "short", "youtube-en", publish="now", now=NOW + dt.timedelta(minutes=10))
    with pytest.raises(ap.Blocked, match="older than 30 min"):
        ap.require("gta6-x", "short", "youtube-en", publish="now", now=NOW + dt.timedelta(days=2))


def test_pc7_now_counts_against_the_daily_cap(world):
    day = NOW.date().isoformat()
    other = {"slug": "y", "item": "short", "platform": "youtube-en", "state": "SCHEDULED"}
    ap.STORE.write_text(json.dumps({"y:short:youtube-en": dict(other, publish=[day, "8:00 AM"]),
                                    "z:short:youtube-en": dict(other, slug="z", publish=[day, "6:00 PM"])}))
    r = evaluate(world, publish="now")
    assert r["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in r["reviews"]), r


def test_pc7_a_posted_now_record_counts_on_its_day(world):
    other = {"item": "short", "platform": "youtube-en"}
    ap.STORE.write_text(json.dumps({
        "y:short:youtube-en": dict(other, slug="y", state="PUBLISHED", publish="now",
                                   evaluated_iso="2026-11-28T07:10:00-05:00"),
        "z:short:youtube-en": dict(other, slug="z", state="SCHEDULED", publish=["2026-11-28", "8:00 AM"])}))
    r = evaluate(world, publish=("2026-11-28", "6:00 PM"))
    assert r["state"] == "NEEDS_REVIEW" and any("already 2" in x for x in r["reviews"]), r


def test_rv7_spanish_screen_checks_the_fallback_chart_and_every_label():
    """Audit RV-7: without chart_es the Spanish render shows the English chart; map labels, list items, steps and the
    versus sides are on screen too."""
    assert ap.english_on_spanish([{"headline_es": "CANGREJO GIGANTE",
                                   "chart": {"type": "kinetic", "lines": ["WHERE TO FIND", "THE GIANT CRAB"]}}])
    assert ap.english_on_spanish([{"headline_es": "AQUÍ", "chart_es": {"type": "map", "at": "Key Lento",
                                                                         "label": "Find the crab here"}}])
    assert ap.english_on_spanish([{"headline_es": "GRATIS", "chart_es": {"type": "list",
                                                                           "items": [["Free gear in the shop", "SÍ"]]}}])
    assert ap.english_on_spanish([{"headline_es": "RUTA", "chart_es": {"type": "map", "style": "steps", "steps": [
        {"at": "Key Lento", "label": "Start here"}]}}])
    assert ap.english_on_spanish([{"headline_es": "PRECIO", "chart_es": {"type": "versus", "a": ["EL CARRO", "SÍ"],
                                                                           "b": ["THE BOAT", "NO"]}}])
    # Spanish cards, place names and numbers pass; map pins ("at") aren't printed on screen
    assert ap.english_on_spanish([
        {"headline_es": "AQUÍ", "chart_es": {"type": "map", "at": "Vice City Airport", "label": "Aquí está el cangrejo"}},
        {"headline_es": "GRATIS", "chart_es": {"type": "list", "items": [["Equipo gratis", "SÍ"], ["Little Cuba", "2"]]}},
        {"headline_es": "VICE CITY", "chart": {"type": "map", "at": "Key Lento", "label": "Key Lento"}},
        {"headline_es": "TIERS", "chart_es": {"type": "tier", "rows": [["S", ["GTA V · 97"]], ["A", []]]}}]) == []


def test_rv7_spanish_gate_blocks_the_english_chart_fallback(world):
    ep = _spanish(world)
    ep["short"][0]["chart"] = {"type": "kinetic", "lines": ["WHERE TO FIND", "THE GIANT CRAB"]}
    world["ep"].write_text(json.dumps(ep))
    (world["out"] / "gta6-x-short-es.mp4").write_bytes(b"video-es3")
    r = ap.evaluate(world["ep"], "short", "youtube-es", ("2026-11-28", "12:30 PM"), now=NOW)
    assert r["state"] == "BLOCKED" and any("English words on the Spanish Short" in b for b in r["blockers"]), r


def test_pc2_reconcile_command_asks_the_platform_only_for_failed_records(world, monkeypatch, capsys):
    from studio import youtube_es, youtube_upload
    asked = []
    monkeypatch.setattr(youtube_upload, "reconcile_item", lambda ep, item: asked.append(("en", item)) or "en asked")
    monkeypatch.setattr(youtube_es, "reconcile_item", lambda ep, item: asked.append(("es", item)) or "es asked")
    evaluate(world)
    assert "nothing to reconcile" in ap.reconcile_live(world["ep"], "short", "youtube-en") and asked == []
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING")
    monkeypatch.setattr("sys.argv", ["approvals", "reconcile", str(world["ep"]), "--platform", "youtube-en"])
    ap.main()
    assert asked == [("en", "short")] and "en asked" in capsys.readouterr().out


def test_pc2_not_found_is_trusted_only_after_the_lease(world):
    """Never a blind retry: right after a failure the channel's own lists can lag a fresh upload."""
    evaluate(world)
    ap.set_state("gta6-x", "short", "youtube-en", "UPLOADING")
    ap.set_state("gta6-x", "short", "youtube-en", "FAILED", "timeout")
    assert ap.reconcile("gta6-x", "short", "youtube-en", now=dt.datetime.now(ET))["state"] == "FAILED"
    later = dt.datetime.now(ET) + ap.UPLOAD_LEASE + dt.timedelta(minutes=2)
    assert ap.reconcile("gta6-x", "short", "youtube-en", now=later)["state"] == "AUTO_APPROVED"
    assert ap.auto_cfg()["failures"] == 0       # a FAILED upload was counted when it failed, not again here


def test_f3_from_the_start_date_a_stamp_needs_pages_read_again(world, monkeypatch):
    """Dec 22 (audit F3, staged): from config fact_reread_gate_from, a fresh factcheck stamp alone is not enough when a
    claim's quoted pages weren't read again within 2 days of the slot; before that date nothing changes."""
    from studio import sourcecheck
    cfg = json.loads(ap.CONFIG.read_text())
    cfg["fact_reread_gate_from"] = "2026-11-28"
    ap.CONFIG.write_text(json.dumps(cfg))
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: ["claim 1: 0 of 2 quoted pages read again"])
    r = evaluate(world)
    assert r["state"] == "NEEDS_REVIEW"
    assert any(x.startswith("facts last re-checked 2026-11-26 without reading the pages again") for x in r["reviews"])
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: [])
    assert evaluate(world)["state"] == "AUTO_APPROVED"
    cfg["fact_reread_gate_from"] = "2026-11-29"           # the slot (Nov 28) is before the start date
    ap.CONFIG.write_text(json.dumps(cfg))
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: ["claim 1: stale"])
    assert evaluate(world)["state"] == "AUTO_APPROVED"


def test_f3_reread_reason_is_the_fallback_fact_step():
    """The outage fallback re-checks facts only for reasons it recognises; the new one must be among them."""
    from studio import fallback
    import re
    assert re.match(fallback.FACT_STEP, "facts last re-checked 2026-12-27 without reading the pages again: 1 claim(s)")


def test_youtubes_daily_limit_waits_and_never_pauses_the_channel(monkeypatch):
    """Jan 1, 2027: two refusals at the daily limit would have switched Spanish publishing off."""
    store, counted = {}, []
    monkeypatch.setattr(ap, "_load_store", lambda: store)
    monkeypatch.setattr(ap, "set_state", lambda slug, item, platform, new, note="", **info:
                        store.update({ap.key_of(slug, item, platform): {"state": new, "note": note, **info}}))
    monkeypatch.setattr(ap, "upload_result", lambda ok, note="", platform="youtube-en": counted.append((ok, platform)))
    limit = SystemExit('YouTube error 400 on POST https://x/videos: {"errors": [{"reason": "uploadLimitExceeded"}]}')
    assert ap.upload_failed("a", "short", "youtube-es", limit) and counted == []
    assert ap.hit_daily_limit("a", "short", "youtube-es")
    assert not ap.upload_failed("b", "short", "youtube-es", SystemExit("YouTube error 500")) and counted == [(False, "youtube-es")]
    assert not ap.hit_daily_limit("b", "short", "youtube-es")
