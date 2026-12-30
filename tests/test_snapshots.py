"""Dec 7 (lesson L-snapshot-gap): experiment readouts had empty 24 h/72 h cells because view snapshots were written only
when a report ran (about once a day, English only). The wake-up after every slot now snapshots both channels."""
import datetime as dt
import json

from studio import growth, wakeup

UTC = dt.timezone.utc


def _fake(ids):
    rows = {"EN1": ("public", "10"), "EN2": ("private", "0"), "ES1": ("public", "3")}
    return {i: {"status": {"privacyStatus": rows[i][0]}, "statistics": {"viewCount": rows[i][1]}} for i in ids if i in rows}


def test_snapshot_records_public_english_and_spanish_uploads(tmp_path):
    (tmp_path / "uploads.json").write_text(json.dumps({"EN1": {}, "EN2": {}}))
    (tmp_path / "uploads-es.json").write_text(json.dumps({"ES1": {}}))
    n = growth.snapshot(fetch=_fake, learn=tmp_path, now=dt.datetime(2026, 12, 7, 13, 20, tzinfo=UTC))
    assert n == 2
    line = json.loads((tmp_path / "history.jsonl").read_text())
    assert line["views"] == {"EN1": 10, "ES1": 3}  # Spanish included, private left out
    assert line["t"].startswith("2026-12-07T13:20")


def test_likes_of_recent_uploads_are_saved_and_a_hidden_count_is_left_out(tmp_path):
    rows = {"NEW": {"viewCount": "10", "likeCount": "0"}, "HID": {"viewCount": "5"}, "OLD": {"viewCount": "9", "likeCount": "4"}}
    (tmp_path / "uploads.json").write_text(json.dumps({"NEW": {"uploaded": "2026-12-20T01:00"}, "HID": {"uploaded": "2026-12-20"}, "OLD": {"uploaded": "2026-09-01"}}))
    growth.snapshot(fetch=lambda ids: {i: {"status": {"privacyStatus": "public"}, "statistics": rows[i]} for i in ids}, learn=tmp_path,
                    now=dt.datetime(2026, 12, 30, tzinfo=UTC))
    line = json.loads((tmp_path / "history.jsonl").read_text())
    assert line["likes"] == {"NEW": 0} and line["views"] == {"NEW": 10, "HID": 5, "OLD": 9}


def test_slot_wakeups_bracket_every_matched_age():
    pub = dt.datetime(2026, 12, 7, 13, 0, tzinfo=UTC)  # 8:00 AM ET
    wake_et = [8.3, 12.8, 18.3, 19.3]  # wake-ups after the four slots, ET hours
    snaps, v = [], 0
    for day in range(8):
        for h in wake_et:
            t = dt.datetime(2026, 12, 7, 5, 0, tzinfo=UTC) + dt.timedelta(days=day, hours=h)
            if t >= pub:
                v += 10
                snaps.append((t, {"EN1": v}))
    for hours in (24, 72, 168):
        assert growth.views_at(snaps, "EN1", pub, hours) is not None


def test_wakeup_snapshot_step_never_fails_the_run(tmp_path):
    (tmp_path / "publish-verify.jsonl").write_text(json.dumps({"video": "V1", "result": "PUBLIC"}) + "\n")
    (tmp_path / "our-comments.json").write_text(json.dumps({"posted": {"V1": {"text": "x"}}}))

    def boom():
        raise RuntimeError("quota")
    line, failed = wakeup.run("V1", "s", path=tmp_path / "t.json", learn=tmp_path, snapshot=True, do_snapshot=boom)
    assert not failed and "snapshot skipped" in line
    line, failed = wakeup.run("V1", "s", path=tmp_path / "t.json", learn=tmp_path, snapshot=True, do_snapshot=lambda: 5)
    assert "snapshot 5 videos" in line


def test_wakeup_command_takes_the_snapshot(monkeypatch):
    seen = {}
    monkeypatch.setattr(wakeup, "run", lambda *a, **k: (seen.update(k), ("ok", False))[1])
    wakeup.main(["V1", "--slug", "s"])
    assert seen.get("snapshot") is True


def test_a_video_made_public_by_the_fix_counts_as_public(tmp_path):
    """Dec 28 (review of studio.slotcheck): approvals.verify(fix=True) logs 'PUBLIC after fix'; the first comment waited hours."""
    (tmp_path / "publish-verify.jsonl").write_text('{"video": "V1", "result": "PUBLIC after fix"}\n{"video": "V2", "result": "NOT PUBLIC"}\n')
    assert wakeup.verified_public("V1", tmp_path) and not wakeup.verified_public("V2", tmp_path)
