"""Spanish channel uploader: never posts to the English channel, only approved Shorts with Spanish titles."""
import pytest

from studio import youtube_es

EP = {"slug": "gta6-x", "short": [{"text": "a"}], "short_es": {"title": "GTA 6 en español #Shorts"},
      "shorts": [{"id": "news", "segments": [], "es": {"title": "Noticia GTA 6"}, "pinned_comment_es": "¿Sí o no?"},
                 {"id": "tips", "segments": []}]}


def test_jobs_only_approved_with_spanish_title(capsys):
    got = youtube_es.jobs(EP, {"all"})
    assert [(k, n) for k, n, _, _ in got] == [("short", "gta6-x-short-es"), ("news", "gta6-x-short-news-es")]
    assert got[1][3] == "¿Sí o no?"
    assert "skip tips" in capsys.readouterr().out
    assert [k for k, *_ in youtube_es.jobs(EP, {"news"})] == ["news"]


def cfg(es_id):
    return {"vice-replay": {"channel_id": "UC_EN"}, "vice-replay-es": {"channel_id": es_id}}


def test_refuses_english_token_and_unregistered_channel(monkeypatch):
    monkeypatch.setattr(youtube_es, "whoami", lambda tok: ("UC_EN", "Vice Replay"))
    monkeypatch.setattr(youtube_es, "config", lambda: cfg("UC_ES"))
    with pytest.raises(SystemExit, match="ENGLISH"):
        youtube_es.check_channel("t")
    monkeypatch.setattr(youtube_es, "whoami", lambda tok: ("UC_ES", "Vice Replay en Español"))
    monkeypatch.setattr(youtube_es, "config", lambda: cfg(""))
    with pytest.raises(SystemExit, match="put UC_ES"):
        youtube_es.check_channel("t")
    monkeypatch.setattr(youtube_es, "config", lambda: cfg("UC_ES"))
    assert youtube_es.check_channel("t") == "UC_ES"


def test_recent_uploads_lists_newest_with_ids(monkeypatch):
    """Nov 24: the 3:25 AM run uses this to spot a Short the owner posted by hand (any title)."""
    calls = []

    def fake_req(method, url, tok, *a, **k):
        calls.append(url)
        if "channels?" in url:
            return {"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU_ES"}}}]}, 200
        return {"items": [{"snippet": {"resourceId": {"videoId": "abc123"}, "publishedAt": "2026-11-25T00:10:00Z",
                                       "title": "En el MIAMI de GTA 6 el DJ es Bad Bunny 🐰"}}]}, 200

    monkeypatch.setattr(youtube_es, "req", fake_req)
    got = youtube_es.recent_uploads("tok", 5)
    assert got == [("abc123", "2026-11-25T00:10", "En el MIAMI de GTA 6 el DJ es Bad Bunny 🐰")]
    assert "maxResults=5" in calls[1] and "playlistId=UU_ES" in calls[1]


# --- Dec 22 audit fixes (publish chain) ---
import datetime as dt
import json
import sys

from studio import approvals, postguard

REAL = "Zz0_testid1"


def _es_world(tmp_path, monkeypatch, at, live=None):
    out = tmp_path / "output" / "gta6-x"
    out.mkdir(parents=True)
    (out / "gta6-x-short-es.mp4").write_bytes(b"v")
    epf = tmp_path / "gta6-x.json"
    epf.write_text(json.dumps({"slug": "gta6-x", "short": [{"text": "a", "text_es": "b"}],
                               "short_es": {"title": "GTA 6: dónde está X #Shorts", "description": "Dónde."}}))
    monkeypatch.setattr(youtube_es, "ROOT", tmp_path)
    monkeypatch.setattr(youtube_es, "REGISTRY", tmp_path / "uploads-es.json")
    monkeypatch.setattr(approvals, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(youtube_es, "config", lambda: cfg("UC_ES"))
    monkeypatch.setattr(youtube_es, "token_for", lambda *a: "tok")
    monkeypatch.setattr(youtube_es, "check_channel", lambda tok: "UC_ES")
    monkeypatch.setattr(youtube_es, "spanish_waits", lambda ep: False)
    monkeypatch.setattr(youtube_es, "add_to_playlist", lambda *a: None)
    monkeypatch.setattr(postguard, "channel_titles", lambda tok, req: live or {})
    states, uploads, found = [], [], []
    monkeypatch.setattr(approvals, "reconcile", lambda *a, **k: found.append(k.get("found_id")))
    monkeypatch.setattr(approvals, "require", lambda *a, **k: {})
    monkeypatch.setattr(approvals, "set_state", lambda slug, key, plat, new, *a, **k: states.append(new))
    monkeypatch.setattr(approvals, "upload_result", lambda *a, **k: None)

    def upload(tok, path, title, desc, tags, publish_at=None, **k):
        uploads.append(publish_at)
        return {"id": REAL}
    monkeypatch.setattr(youtube_es, "upload", upload)
    monkeypatch.setattr(sys, "argv", ["youtube_es", str(epf), "--approve", "short", "--date", at.date().isoformat(),
                                      "--at", at.strftime("%I:%M %p").lstrip("0")])
    return states, uploads, found


def test_a_spanish_slot_too_close_to_schedule_is_held_never_published_early(tmp_path, monkeypatch, capsys):
    """Reviewer note (Dec 22 audit): slot() returned None 0-20 min before the slot and the Short went public at once."""
    states, uploads, _ = _es_world(tmp_path, monkeypatch, dt.datetime.now(youtube_es.ET) + dt.timedelta(minutes=10))
    youtube_es.main()
    assert uploads == [] and "UPLOADING" not in states and "HOLD short (es)" in capsys.readouterr().out


def test_a_spanish_slot_far_enough_ahead_is_scheduled(tmp_path, monkeypatch):
    states, uploads, _ = _es_world(tmp_path, monkeypatch, dt.datetime.now(youtube_es.ET) + dt.timedelta(hours=3))
    youtube_es.main()
    assert len(uploads) == 1 and uploads[0] is not None and states == ["UPLOADING", "SCHEDULED"]


def test_pc2_spanish_duplicate_skip_records_the_real_id(tmp_path, monkeypatch):
    """Audit PC-2: a timed-out Spanish upload found on the channel stayed FAILED (the skip never reconciled it)."""
    title = "GTA 6: dónde está X #Shorts"
    states, uploads, found = _es_world(tmp_path, monkeypatch, dt.datetime.now(youtube_es.ET) + dt.timedelta(hours=3),
                                       live={postguard.norm(title): REAL})
    youtube_es.main()
    assert uploads == [] and found == [REAL]


def test_pc2_spanish_reconcile_item(tmp_path, monkeypatch):
    monkeypatch.setattr(approvals, "STORE", tmp_path / "approvals.json")
    monkeypatch.setattr(youtube_es, "REGISTRY", tmp_path / "uploads-es.json")
    rec = {"slug": "gta6-x", "item": "short", "platform": "youtube-es", "state": "FAILED", "title": "GTA 6: X #Shorts",
           "history": [["2026-11-01 03:46 ET", "UPLOADING", "FAILED", "timeout"]]}
    approvals.STORE.write_text(json.dumps({"gta6-x:short:youtube-es": rec}))
    line = youtube_es.reconcile_item({"slug": "gta6-x"}, "short", tok="t", live={postguard.norm(rec["title"]): REAL})
    got = approvals._load()["gta6-x:short:youtube-es"]
    assert got["state"] == "SCHEDULED" and got["video_id"] == REAL and REAL in line
    assert json.loads((tmp_path / "uploads-es.json").read_text())[REAL]["slug"] == "gta6-x"
