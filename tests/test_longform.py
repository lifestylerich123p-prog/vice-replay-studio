"""Owner Dec 8 (decision longform-autonomy-dec8): a long video publishes automatically only when the long-form release
gate passes: release rules, facts, licensing, render/QA, duplicates, an independent quality check on THIS file, tests."""
import datetime as dt
import json

import pytest

from studio import approvals as ap
from studio import longform as lf

ET = ap.ET
NOW = dt.datetime(2026, 12, 8, 9, 0, tzinfo=ET)
SLOT = ("2026-12-09", "7:00 AM")
DESC = ("Where to buy shoes in GTA 6.\n\nFree interactive map: https://vicereplay.com/v/map-yt-en/\n\n"
        "Vice Replay is a fan channel and is not affiliated with Rockstar Games or Take-Two Interactive.\n")
CLAIM = {"claim": "x", "material": True, "status": "verified"}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(ap, "ROOT", tmp_path)
    monkeypatch.setattr(ap, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(ap, "TESTS", tmp_path / "tests_status.json")
    monkeypatch.setattr(ap, "FACTS", tmp_path / "factchecks.json")
    monkeypatch.setattr(ap, "CONFIG", tmp_path / "channel.json")
    (tmp_path / "content" / "learn").mkdir(parents=True)
    (tmp_path / "content" / "learn" / "uploads.json").write_text("{}")
    ap.CONFIG.write_text(json.dumps({"auto_publish": {"on": True, "max_per_day": 2},
                                     "auto_publish_longform": {"on": True, "slots": ["7:00 AM"], "max_per_week": 2}}))
    ep = {"slug": "gta6-shops", "title": "GTA 6 Shops Guide: Where to Buy Shoes", "format": "guide",
          "title_options": ["GTA 6 Shops Guide: Where to Buy Shoes"], "sources": ["A - a", "B - b"],
          "claims": [CLAIM], "pinned_comment": "Which shop first? (free map: vicereplay.com/map)",
          "segments": [{"text": "Shoes.", "chart": {"type": "map", "at": "Key Lento"}}]}
    (tmp_path / "episodes").mkdir()
    epf = tmp_path / "episodes" / "gta6-shops.json"
    epf.write_text(json.dumps(ep))
    out = tmp_path / "output" / "gta6-shops"
    out.mkdir(parents=True)
    (out / "gta6-shops.mp4").write_bytes(b"long video")
    (out / "description.txt").write_text(DESC)
    from PIL import Image
    Image.new("RGB", (1280, 720)).save(out / "thumbnail-a.jpg")
    ap.FACTS.write_text(json.dumps({"gta6-shops": {"date": "2026-12-08", "note": "ok"}}))
    ap.TESTS.write_text(json.dumps({"passed": True, "code": ap.code_hash(), "at": NOW.isoformat()}))
    monkeypatch.setattr(ap, "_probe", lambda v: {"w": 1920, "h": 1080, "audio": True, "dur": 148.0})
    # Dec 20: counted /v/ links must be on the pushed site (studio.longform.unpublished_links)
    monkeypatch.setenv("VICEREPLAY_SITE", str(_site_repo(tmp_path, ["map-yt-en"])))
    monkeypatch.setattr(ap, "gate", lambda p, *a: ([], []))
    from studio import sources
    monkeypatch.setattr(sources, "evaluate", lambda e: {"claims": [], "blockers": [], "advice": []})
    monkeypatch.setattr(sources, "rendered_claim_problems", lambda e, v: [])
    monkeypatch.setattr(sources, "site_claim_problems", lambda e, langs=("en", "es"), site=None: [])
    lf.record_review(epf, "pass", "fresh-context AI reviewer", now=NOW)
    return {"ep": epf, "out": out, "root": tmp_path}


def evaluate(world, publish=SLOT):
    return ap.evaluate(world["ep"], "main", "youtube-en", publish, now=NOW)


def edit(world, **kw):
    ep = json.loads(world["ep"].read_text())
    ep.update(kw)
    world["ep"].write_text(json.dumps(ep))


def test_all_checks_pass_then_upload_allowed(world):
    r = evaluate(world)
    assert r["state"] == "AUTO_APPROVED", r["blockers"] + r["reviews"]
    ap.require("gta6-shops", "main", "youtube-en", title="GTA 6 Shops Guide: Where to Buy Shoes", publish=SLOT, now=NOW)


def test_counts_of_guides_need_the_right_number_and_a_recorded_search(world):
    """Dec 25 (L-absence-claims repeat 1): "three guides" with two in the ledger blocks; an unsearched count is held."""
    from studio import countcheck
    ev = [{"url": f"https://{h}/x", "type": "guide", "quote": "q"} for h in ("game8.co", "vice.com")]
    claim = {**CLAIM, "keywords": ["shoes"], "evidence": ev}
    seg = lambda t: [{"text": t, "chart": {"type": "map", "at": "Key Lento"}}]  # noqa: E731
    edit(world, claims=[claim], segments=seg("Three guides say shoes are here."))
    assert any("says 3, the ledger shows 2" in b for b in evaluate(world)["blockers"])
    edit(world, segments=seg("Two guides say shoes are here."))
    r = evaluate(world)
    assert not any("count of guides" in b for b in r["blockers"]) and any("nobody recorded searching" in x for x in r["reviews"])
    ep = json.loads(world["ep"].read_text())
    world["ep"].write_text(json.dumps(countcheck.record(ep, "Dec 25: every saved page of both sites")))
    r = evaluate(world)
    assert not any("count" in x for x in r["blockers"] + r["reviews"])


def test_no_independent_review_blocks(world):
    (world["root"] / "content" / "learn" / "longform-reviews.json").write_text("{}")
    r = evaluate(world)
    assert r["state"] == "BLOCKED" and any("independent quality check" in b for b in r["blockers"])


def test_review_of_a_different_render_blocks(world):
    (world["out"] / "gta6-shops.mp4").write_bytes(b"re-rendered after the review")
    r = evaluate(world)
    assert any("different render" in b for b in r["blockers"])


def test_failed_review_blocks(world):
    lf.record_review(world["ep"], "fail", "fresh-context AI reviewer", must_fix=["caption cut off at 1:08"], now=NOW)
    assert any("verdict 'fail'" in b for b in evaluate(world)["blockers"])


def test_reviewer_is_never_called_human(world):
    with pytest.raises(SystemExit):
        lf.record_review(world["ep"], "pass", "human listen", now=NOW)


@pytest.mark.parametrize("text", ["Get it on Amazon: https://amazon.com/dp/X?tag=vr-20", "Sponsored by GameCo",
                                  "Use code VICE for 10% off", "Includes paid promotion"])
def test_licensing_commercial_text_blocks(world, text):
    (world["out"] / "description.txt").write_text(DESC + text)
    assert any("licensing" in b or "Amazon" in b for b in evaluate(world)["blockers"])


def test_missing_not_affiliated_line_blocks(world):
    (world["out"] / "description.txt").write_text("Where to buy shoes in GTA 6.")
    assert any("not affiliated" in b for b in evaluate(world)["blockers"])


def test_monetized_flag_blocks(world):
    edit(world, monetized=True)
    assert any("monetized" in b for b in evaluate(world)["blockers"])


def test_wrong_resolution_and_silent_video_block(world, monkeypatch):
    monkeypatch.setattr(ap, "_probe", lambda v: {"w": 1080, "h": 1920, "audio": False, "dur": 148.0})
    b = evaluate(world)["blockers"]
    assert any("not 1920x1080" in x for x in b) and any("no audio" in x for x in b)


def test_no_ledger_blocks(world):
    edit(world, claims=[])
    assert any("no claim ledger" in b for b in evaluate(world)["blockers"])


def test_stale_factcheck_needs_review(world):
    ap.FACTS.write_text(json.dumps({"gta6-shops": {"date": "2026-12-01", "note": "old"}}))
    r = evaluate(world)
    assert r["state"] == "NEEDS_REVIEW" and any("re-check within 2 days" in x for x in r["reviews"])


def test_shorts_slot_is_not_a_long_form_slot(world):
    r = evaluate(world, ("2026-12-09", "8:00 AM"))
    assert any("not a long-form slot" in x for x in r["reviews"])


def test_compilation_and_non_guide_format_are_held(world):
    edit(world, format="compilation", compilation=True)
    r = evaluate(world)
    assert any("compilation" in b for b in r["blockers"]) and any("guides/tutorials only" in x for x in r["reviews"])


def test_switch_off_holds_and_require_refuses(world):
    r = evaluate(world)
    assert r["state"] == "AUTO_APPROVED"
    cfg = json.loads(ap.CONFIG.read_text())
    cfg["auto_publish_longform"]["on"] = False
    ap.CONFIG.write_text(json.dumps(cfg))
    with pytest.raises(ap.Blocked, match="long-form auto-publishing is off"):
        ap.require("gta6-shops", "main", "youtube-en", publish=SLOT, now=NOW)


def test_weekly_cap(world):
    store = {f"gta6-l{i}:main:youtube-en": {"item": "main", "platform": "youtube-en", "state": "SCHEDULED",
                                             "publish": ["2026-12-10", "7:00 AM"]} for i in range(2)}
    _, review, _ = lf.checks(world["ep"], SLOT, now=NOW, run_gate=False, store=store)
    assert any("max 2" in x for x in review)


def test_long_video_does_not_use_a_shorts_daily_slot(world):
    """A scheduled long video on a day must not count toward the 2 Shorts a day."""
    d = {"gta6-shops:main:youtube-en": {"slug": "gta6-shops", "item": "main", "platform": "youtube-en",
                                        "state": "SCHEDULED", "publish": ["2026-11-28", "7:00 AM"]},
         "gta6-a:short:youtube-en": {"slug": "gta6-a", "item": "short", "platform": "youtube-en",
                                     "state": "SCHEDULED", "publish": ["2026-11-28", "6:00 PM"]}}
    ap._save(d)
    ep = {"slug": "gta6-x", "short_title": "GTA 6 x location", "sources": ["A", "B"],
          "short": [{"text": "X.", "chart": {"type": "map", "at": "Key Lento"}}]}
    f = world["root"] / "episodes" / "gta6-x.json"
    f.write_text(json.dumps(ep))
    _, review, _ = ap.checks(f, "short", "youtube-en", ("2026-11-28", "8:00 AM"), now=NOW.replace(month=11, day=27),
                             run_gate=False)
    assert not any("auto-published Shorts" in x for x in review)


def test_final_description_matches_uploader(world):
    (world["root"] / "site" / "guides").mkdir(parents=True)
    (world["root"] / "site" / "guides" / "gta-6-shopping-guide.json").write_text("{}")
    ep = {"slug": "gta6-shops", "guide": "gta-6-shopping-guide"}
    d = lf.final_description(ep, DESC, root=world["root"])
    assert "Full guide: https://vicereplay.com/guides/gta-6-shopping-guide/" in d and "@vicereplayes" in d


def test_counted_link_is_not_doubled(world):
    """Dec 20: a description that already carries a counted /v/ link gets no second, uncounted guide link."""
    ep = {"slug": "gta6-rare-cars"}
    d = lf.final_description(ep, DESC + "\nGuide: https://vicereplay.com/v/gta6-rare-cars/", root=world["root"])
    assert "More GTA 6 guides" not in d and "Full guide:" not in d and "@vicereplayes" in d
    other = lf.final_description({"slug": "gta6-other"}, DESC, root=world["root"])  # a /v/ link to the map only
    assert "More GTA 6 guides: https://vicereplay.com/guides/" in other


def test_licensing_not_cleared_without_written_answer(world):
    (world["root"] / "rights").mkdir()
    (world["root"] / "rights" / "licensing-requests.json").write_text(json.dumps(
        {"requests": [{"id": "t2", "permission_granted": False, "response": None}]}))
    assert lf.licensing_cleared(world["root"]) is False


def test_uploader_uses_the_gate_description_builder():
    src = (ap.Path(__file__).resolve().parent.parent / "studio" / "youtube_upload.py").read_text()
    assert "longform.final_description(" in src and "longform.licensing_cleared()" in src


def _site_repo(tmp_path, pages):
    """A bare 'origin' + clone with the given /v/ pages pushed to main."""
    import subprocess
    origin, site = tmp_path / "origin.git", tmp_path / "site"
    run = lambda *a, cwd=None: subprocess.run(list(a), cwd=cwd, check=True, capture_output=True)
    run("git", "init", "-q", "--bare", "-b", "main", str(origin))
    run("git", "clone", "-q", str(origin), str(site))
    for p in pages:
        (site / "v" / p).mkdir(parents=True)
        (site / "v" / p / "index.html").write_text("<meta http-equiv=refresh>")
    (site / "README").write_text("x")
    run("git", "add", "-A", cwd=site)
    run("git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", "commit", "-qm", "x", cwd=site)
    run("git", "push", "-q", "origin", "HEAD:main", cwd=site)
    run("git", "fetch", "-q", "origin", cwd=site)
    return site


def test_counted_link_must_be_on_the_published_site(tmp_path):
    """Dec 20 (rare-car guide review 2): a /v/ link built locally but never pushed is a 404 for viewers."""
    site = _site_repo(tmp_path, ["gta6-live"])
    (site / "v" / "gta6-local-only").mkdir(parents=True)
    (site / "v" / "gta6-local-only" / "index.html").write_text("built, not pushed")
    missing, note = lf.unpublished_links("a https://vicereplay.com/v/gta6-live/ b https://vicereplay.com/v/gta6-local-only/",
                                         site=site)
    assert missing == ["/v/gta6-local-only/"] and note is None
    assert lf.unpublished_links("no counted link here", site=site) == ([], None)


def test_counted_link_unverifiable_without_site_checkout(tmp_path):
    missing, note = lf.unpublished_links("https://vicereplay.com/v/gta6-x/", site=tmp_path / "nowhere")
    assert missing == [] and "not verified" in note
