"""Dec 22 audit fixes in the English uploader (studio/youtube_upload.py): real ids when reconciling (PC-3), a
FAILED/UPLOADING record asks YouTube (PC-2), and a slot that is too close is held, never published early."""
import datetime as dt
import json
import sys

import pytest

from studio import approvals, postguard
from studio import youtube_upload as yu

ET = yu.ET
REAL = "Zz0_testid1"


def test_live_id_is_the_real_id_or_none():
    titles = ["GTA 6 giant crab location 🦀 #Shorts", None]
    assert yu.live_id("gta6-x", "short", titles, ({}, {postguard.norm(titles[0]): REAL})) == REAL
    assert yu.live_id("gta6-x", "short", titles, ({"Zz9Zz9Zz9Zz": {"slug": "gta6-x", "item": "short"}}, {})) == \
        "Zz9Zz9Zz9Zz"
    assert yu.live_id("gta6-x", "short", titles, ({}, {"something else": REAL})) is None  # same story only: unknown


@pytest.fixture
def gate(tmp_path, monkeypatch):
    monkeypatch.setattr(approvals, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(approvals, "CONFIG", tmp_path / "channel.json")
    approvals.CONFIG.write_text(json.dumps({"auto_publish": {"on": True}}))
    monkeypatch.setattr(yu, "ROOT", tmp_path)
    (tmp_path / "content" / "learn").mkdir(parents=True)
    return tmp_path


def _failed(state="FAILED", title="GTA 6 giant crab location 🦀 #Shorts"):
    rec = {"slug": "gta6-x", "item": "short", "platform": "youtube-en", "state": state, "title": title,
           "publish": ["2026-12-23", "8:00 AM"], "history": [["2026-11-01 03:46 ET", "UPLOADING", state, "timeout"]]}
    approvals.STORE.write_text(json.dumps({"gta6-x:short:youtube-en": rec}))


def test_pc2_reconcile_item_records_the_video_youtube_has(gate):
    _failed()
    ep = {"slug": "gta6-x", "short_title": "GTA 6 giant crab location 🦀 #Shorts"}
    line = yu.reconcile_item(ep, "short", tok="t", guard=({}, {postguard.norm(ep["short_title"]): REAL}))
    rec = approvals._load()["gta6-x:short:youtube-en"]
    assert rec["state"] == "SCHEDULED" and rec["video_id"] == REAL and REAL in line
    reg = json.loads((gate / "content" / "learn" / "uploads.json").read_text())
    assert reg[REAL]["slug"] == "gta6-x" and reg[REAL]["item"] == "short"     # the queue and verify see it now


def test_pc2_reconcile_item_not_on_youtube_goes_back_to_the_gate(gate):
    _failed()
    line = yu.reconcile_item({"slug": "gta6-x"}, "short", tok="t", guard=({}, {}))
    assert approvals._load()["gta6-x:short:youtube-en"]["state"] == "AUTO_APPROVED" and "not on YouTube" in line
    assert not (gate / "content" / "learn" / "uploads.json").exists()


def test_pc2_reconcile_item_leaves_other_states_alone(gate):
    _failed(state="SCHEDULED")
    assert "nothing to reconcile" in yu.reconcile_item({"slug": "gta6-x"}, "short", tok="t", guard=({}, {}))


def test_slot_is_none_when_too_close_or_passed():
    now = dt.datetime(2026, 12, 23, 7, 50, tzinfo=ET)
    assert yu.slot(dt.date(2026, 12, 23), "8:00 AM", now=now) is None                   # 10 min away
    assert yu.slot(dt.date(2026, 12, 23), "7:00 AM", now=now) is None                   # passed
    assert yu.slot(dt.date(2026, 12, 23), "6:00 PM", now=now) == "2026-12-23T23:00:00Z"


def _main_world(tmp_path, monkeypatch, at):
    """yu.main() with every outward call stubbed; returns the list of upload calls and gate state changes."""
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "channel.json").write_text(json.dumps({"channels": {"vice-replay": {"channel_id": "UC_EN"},
                                                                               "vice-replay-es": {"channel_id": ""}}}))
    (tmp_path / "content" / "learn").mkdir(parents=True)
    out = tmp_path / "output" / "gta6-x"
    out.mkdir(parents=True)
    (out / "gta6-x-short.mp4").write_bytes(b"v")
    (out / "gta6-x-short.txt").write_text("TITLE\nGTA 6 x location #Shorts\n\nDESCRIPTION\nWhere x is.\n")
    epf = tmp_path / "gta6-x.json"
    epf.write_text(json.dumps({"slug": "gta6-x", "title": "x", "short_title": "GTA 6 x location #Shorts",
                               "short": [{"text": "a"}]}))
    monkeypatch.setattr(yu, "ROOT", tmp_path)
    monkeypatch.setattr(approvals, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(yu, "token", lambda *a: "tok")
    monkeypatch.setattr(yu, "req", lambda m, url, *a, **k: ({"items": [{"id": "UC_EN"}]}, {}))
    monkeypatch.setattr(yu, "add_to_playlist", lambda *a: None)
    monkeypatch.setattr(postguard, "registry_entries", lambda: {})
    monkeypatch.setattr(postguard, "channel_titles", lambda tok, req: {})
    monkeypatch.setattr(postguard, "channel_recent", lambda tok, req: [])
    from studio import longform
    monkeypatch.setattr(longform, "final_description", lambda ep, desc, **k: desc)
    states, uploads = [], []
    monkeypatch.setattr(approvals, "reconcile", lambda *a, **k: None)
    monkeypatch.setattr(approvals, "require", lambda *a, **k: {})
    monkeypatch.setattr(approvals, "set_state", lambda slug, key, plat, new, *a, **k: states.append(new))
    monkeypatch.setattr(approvals, "upload_result", lambda *a, **k: None)

    def upload(tok, path, title, desc, tags, publish_at=None, **k):
        uploads.append(publish_at)
        return {"id": REAL, "status": {"privacyStatus": "private"}}
    monkeypatch.setattr(yu, "upload", upload)
    monkeypatch.setattr(sys, "argv", ["youtube_upload", str(epf), "--approve", "short", "--date",
                                      at.date().isoformat(), "--at", at.strftime("%I:%M %p").lstrip("0")])
    return states, uploads


def test_a_slot_too_close_to_schedule_is_held_never_published_early(tmp_path, monkeypatch, capsys):
    """Reviewer note (Dec 22 audit): slot() returned None 0-20 min before the slot and the Short went public at once."""
    states, uploads = _main_world(tmp_path, monkeypatch, dt.datetime.now(ET) + dt.timedelta(minutes=10))
    yu.main()
    assert uploads == [] and "UPLOADING" not in states
    assert "HOLD short" in capsys.readouterr().out


def test_a_slot_far_enough_ahead_is_scheduled(tmp_path, monkeypatch):
    states, uploads = _main_world(tmp_path, monkeypatch, dt.datetime.now(ET) + dt.timedelta(hours=3))
    yu.main()
    assert len(uploads) == 1 and uploads[0] is not None and states == ["UPLOADING", "SCHEDULED"]


def test_pc3_duplicate_skip_reconciles_with_the_real_id(tmp_path, monkeypatch):
    """Audit PC-3: the duplicate skip stored 'on the channel (same title)' as the video id."""
    states, uploads = _main_world(tmp_path, monkeypatch, dt.datetime.now(ET) + dt.timedelta(hours=3))
    seen = []
    monkeypatch.setattr(approvals, "reconcile", lambda *a, **k: seen.append(k.get("found_id")))
    monkeypatch.setattr(postguard, "channel_titles", lambda tok, req: {postguard.norm("GTA 6 x location #Shorts"): REAL})
    yu.main()
    assert uploads == [] and seen == [REAL]
    seen.clear()                                    # same story under another title: no id known, nothing recorded
    monkeypatch.setattr(postguard, "channel_titles", lambda tok, req: {})
    monkeypatch.setattr(postguard, "same_story", lambda titles, recent: "the channel posted the same story")
    yu.main()
    assert uploads == [] and seen == []
