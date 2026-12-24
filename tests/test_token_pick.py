"""Keys are picked by the channel they belong to, so swapped setting names can't post as the wrong channel."""
import pytest

from studio import youtube_upload as yu


def setup(monkeypatch, env):
    for k in list(__import__("os").environ):
        if k.startswith("YT_") and k.endswith("REFRESH_TOKEN"):
            monkeypatch.delenv(k, raising=False)
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(yu, "_BY_CHANNEL", {})
    monkeypatch.setattr(yu, "_GOT_AT", {})
    real_token = yu.token
    monkeypatch.setattr(yu, "token", lambda refresh_env=None: real_token(refresh_env) if refresh_env is None
                        else "acc-" + __import__("os").environ[refresh_env])
    monkeypatch.setattr(yu, "_owner_of", lambda acc: {"acc-EN": "UC_EN", "acc-ES": "UC_ES"}[acc])
    monkeypatch.setattr(yu, "channel_ids", lambda: {"en": "UC_EN", "es": "UC_ES"})


def test_swapped_names_still_pick_the_right_channel(monkeypatch):
    setup(monkeypatch, {"YT_REFRESH_TOKEN": "ES", "YT_ES_REFRESH_TOKEN": "EN"})
    assert yu.token_for("UC_EN") == "acc-EN"
    assert yu.token_for("UC_ES", "YT_ES_REFRESH_TOKEN") == "acc-ES"


def test_missing_channel_key_stops(monkeypatch):
    setup(monkeypatch, {"YT_REFRESH_TOKEN": "ES"})
    with pytest.raises(SystemExit, match="No saved YouTube key"):
        yu.token_for("UC_EN")


def test_signed_in_data_api_calls_avoid_the_api_key_host():
    # Dec 20: a PUT to www.googleapis.com/youtube/v3 got the proxy's API key and YouTube answered 401.
    assert yu.oauth_url("https://www.googleapis.com/youtube/v3/videos?part=snippet") == \
        "https://youtube.googleapis.com/youtube/v3/videos?part=snippet"
    up = "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet"
    assert yu.oauth_url(up) == up


def test_a_waiting_job_gets_a_new_token_before_the_old_one_expires(monkeypatch):
    # Dec 24: the Instagram drain waits an hour between posts; its YouTube token had expired by the second one (401)
    setup(monkeypatch, {"YT_REFRESH_TOKEN": "EN"})
    import time
    now, asked, pick = [1000.0], [], yu.token
    monkeypatch.setattr(time, "time", lambda: now[0])
    monkeypatch.setattr(yu, "token", lambda refresh_env=None: asked.append(refresh_env) or pick(refresh_env))
    yu.token_for("UC_EN"), yu.token_for("UC_EN")
    assert len(asked) == 1  # still fresh: kept
    now[0] += yu.TOKEN_KEEP_S + 1
    assert yu.token_for("UC_EN") == "acc-EN" and len(asked) == 2
