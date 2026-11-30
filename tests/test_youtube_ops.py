"""Owner Nov 30: thumbnail operations (official thumbnails.set only), channel capability registry, owner-action queue."""
import json
import struct
import zlib
from pathlib import Path

import pytest

from studio import owner_actions, thumbnail_ops as T, ytcaps


def png(path, w=1280, h=720):
    raw = b"".join(b"\x00" + b"\x00" * w * 3 for _ in range(2))
    chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)  # noqa: E731
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                           + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    return path


def test_validation(tmp_path):
    assert T.validate(png(tmp_path / "ok.png")) == []
    assert any("16:9" in p for p in T.validate(png(tmp_path / "sq.png", 1000, 1000)))
    assert any("640" in p for p in T.validate(png(tmp_path / "small.png", 320, 180)))
    (tmp_path / "x.gif").write_bytes(b"GIF89a....")
    assert T.validate(tmp_path / "x.gif") == ["not a JPEG or PNG"]
    assert T.image_info(Path("output/gta6-progress-tutorial/thumb-en.jpg"))[1:] == (1280, 720) \
        if Path("output/gta6-progress-tutorial/thumb-en.jpg").exists() else True


def fake_http(responses):
    calls = []

    def http(method, url, tok, data=None, ctype=None):
        calls.append((method, url))
        key = "upload" if "thumbnails/set" in url else ("me" if "mine=true" in url else "video")
        r = responses[key]
        return r.pop(0) if isinstance(r, list) else r
    return http, calls


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(T, "expected_channel", lambda lang: "UCme")
    monkeypatch.setattr(owner_actions, "STORE", tmp_path / "actions.json")
    return tmp_path


def setup(env, upload):
    http, calls = fake_http({"me": (200, {"items": [{"id": "UCme"}]}),
                             "video": (200, {"items": [{"snippet": {"channelId": "UCme"}}]}), "upload": upload})
    return http, calls, png(env / "t.png"), env / "log.jsonl"


def test_success_then_duplicate_skipped(env):
    http, calls, img, log = setup(env, (200, {"items": [{"default": {"url": "u"}}]}))
    assert T.set_thumbnail("v1", img, "en", tok="x", http=http, log_path=log)["result"] == "SUCCESS"
    r = T.set_thumbnail("v1", img, "en", tok="x", http=http, log_path=log)
    assert r["result"] == "SKIPPED_DUPLICATE"
    assert sum(1 for m, u in calls if "thumbnails/set" in u) == 1


def test_403_is_blocked_no_retry_and_one_owner_action(env):
    http, calls, img, log = setup(env, (403, {"error": "forbidden"}))
    r = T.set_thumbnail("v2", img, "es", tok="x", http=http, sleep=lambda s: None, log_path=log)
    assert r["result"] == "BLOCKED" and r["retry_automatically"] is False and r["attempts"] == 1
    assert [k for k, _ in owner_actions.pending()] == ["verify:es"]
    T.set_thumbnail("v3", img, "es", tok="x", http=http, sleep=lambda s: None, log_path=log)
    assert len(owner_actions.pending()) == 1          # never asked twice


def test_transient_retries_are_bounded(env):
    http, calls, img, log = setup(env, [(503, {}), (503, {}), (503, {})])
    r = T.set_thumbnail("v4", img, "en", tok="x", http=http, sleep=lambda s: None, log_path=log)
    assert r["result"] == "TRANSIENT_FAILED" and r["attempts"] == T.RETRIES + 1


def test_wrong_channel_refused(env, monkeypatch):
    http, calls = fake_http({"me": (200, {"items": [{"id": "UCother"}]}),
                             "video": (200, {"items": [{"snippet": {"channelId": "UCme"}}]}), "upload": (200, {})})
    r = T.set_thumbnail("v5", png(env / "t.png"), "en", tok="x", http=http, log_path=env / "log.jsonl")
    assert r["result"] == "WRONG_CHANNEL" and not any("thumbnails/set" in u for _, u in calls)


def test_capabilities_from_api_status():
    en = ytcaps.from_status({"longUploadsStatus": "allowed"})
    es = ytcaps.from_status({"longUploadsStatus": "eligible"})
    assert en["verified"]["value"] is True and es["verified"]["value"] is False
    assert es["custom_thumbnails"]["value"] is False
    assert en["related_video_on_shorts"]["source"].startswith("manual")


def test_owner_actions_dedupe_and_done(tmp_path):
    p = tmp_path / "a.json"
    assert owner_actions.add("pin:x", "en", "Pin", "https://studio.youtube.com/video/x/comments", "steps", 2, path=p)
    assert not owner_actions.add("pin:x", "en", "Pin", "link", "steps", 2, path=p)
    owner_actions.done("pin:x", path=p)
    assert owner_actions.pending(path=p) == []
    assert not owner_actions.add("pin:x", "en", "Pin", "link", "steps", 2, path=p)   # done = never asked again
    assert json.loads(p.read_text())["actions"]["pin:x"]["status"] == "done"

def test_owner_actions_pending_items_are_reported_once_then_only_counted(tmp_path):
    if True:
        from studio import owner_actions as oa
        if True:
            f = tmp_path / "oa.json"
            oa.add("verify:es", "es", "Verify", "https://www.youtube.com/verify", "phone", 1, path=f)
            first = oa.report_new(f, today="2026-11-30")
            assert len(first) == 1
            assert "[verify:es]" in first[0]
            again = oa.report_new(f, today="2026-12-01")
            assert again == ["1 earlier owner action(s) still pending, unchanged (not repeated; full list: python -m studio.owner_actions)"]
            oa.add("pin:x", "en", "Pin", "https://studio.youtube.com", "pin it", 2, path=f)
            third = oa.report_new(f, today="2026-12-01")
            assert len(third) == 2
            assert "[pin:x]" in third[0]
