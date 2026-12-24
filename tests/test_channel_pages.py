"""Dec 23 (owner "APPROVE ANY CHANGE THAT WILL HELP THE CHANNEL", decision approve-helpful-changes-dec23): channel pages
and the one approved retitle (OWNER-TODO #16, #17). No network: every YouTube call is a fake.

- English description: the map's spot count comes from site/map-pins.json like the site build (decision
  counts-from-data); tools/channel_branding.py sends the same text (its old copy said "52 spots" with uncounted links).
- Spanish description: under YouTube's 1,000 characters, the 3 counted /v/ links, the fan-channel line.
- Spanish trailer: only our own public, not-held video (never y5GdfhrwDvM), read back and logged.
- Manual retitle: stops when the live title isn't the expected one; only the title changes; logged."""
import importlib.util
import json
import time
from pathlib import Path

from studio import channel_en, sitelinks, title_swap, youtube_es

ROOT = Path(__file__).resolve().parent.parent


# --- English channel description -------------------------------------------------------------------------------
def test_spot_count_is_every_pin_but_the_place_labels(tmp_path):
    f = tmp_path / "pins.json"
    f.write_text(json.dumps({"pins": [{"cat": "cars"}, {"cat": "eggs"}, {"cat": "places"}, {"cat": "wild"}]}))
    assert channel_en.spot_count(f) == 3


def test_english_description_states_the_current_site_count():
    pins = json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]
    spots = sum(1 for p in pins if p.get("cat") != "places")          # tools/site_guides.py SPOTS_N
    text = channel_en.description()
    assert f"({spots} spots)" in text
    assert "52 spots" not in text or spots == 52
    assert "Not affiliated with Rockstar Games" in text
    for key in ("channel-map", "channel-progress", "channel-cars", "channel-guides"):
        assert f"https://vicereplay.com/v/{key}/" in text


def test_description_keeps_everything_but_the_count():
    assert channel_en.description(52).replace("(52 spots)", "(N)") == channel_en.description(45).replace("(45 spots)", "(N)")


def test_channel_branding_tool_sends_the_same_description():
    spec = importlib.util.spec_from_file_location("channel_branding", ROOT / "tools" / "channel_branding.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.DESCRIPTION == channel_en.description()


def test_branding_log_appends_and_keeps_the_nov29_record(tmp_path):
    log = tmp_path / "channel-branding.json"
    log.write_text(json.dumps({"applied": True, "trailer": "nbxIU7S67c4", "previous": {}}))
    channel_en.log_branding("es", "trailer", "old1", "new1", "test", path=log)
    channel_en.log_branding("en", "description", "a", "b", "test 2", path=log)
    d = json.loads(log.read_text())
    assert d["trailer"] == "nbxIU7S67c4" and d["applied"] is True
    assert [(h["lang"], h["field"], h["before"], h["after"]) for h in d["history"]] == [
        ("es", "trailer", "old1", "new1"), ("en", "description", "a", "b")]


# --- Spanish channel description + trailer ---------------------------------------------------------------------
def test_spanish_description_rules():
    d = youtube_es.DESCRIPTION
    assert len(d) <= youtube_es.DESCRIPTION_MAX == 1000
    assert "no afiliado a Rockstar Games" in d
    for key, (lang, *_rest) in sitelinks.CHANNEL_LINKS.items():
        if lang == "es" and key.startswith("canal-es-"):
            assert f"https://vicereplay.com/v/{key}/" in d
    assert "tag=" not in d and "amazon." not in d                    # no affiliate link on YouTube
    assert "cada semana" not in d                                      # the rhythm is near-daily now
    assert "dónde está" in d.lower() and "cómo se hace" in d.lower() and "secretos" in d.lower()


def item(vid, channel="UC_ES", privacy="public"):
    return {"id": vid, "snippet": {"channelId": channel}, "status": {"privacyStatus": privacy}}


def test_trailer_problem():
    assert youtube_es.trailer_problem(item("y5GdfhrwDvM"), "UC_ES")
    assert "not a video" in youtube_es.trailer_problem(item("a", channel="UC_EN"), "UC_ES")
    assert "not public" in youtube_es.trailer_problem(item("a", privacy="private"), "UC_ES")
    assert youtube_es.trailer_problem(None, "UC_ES") == "not found"
    assert youtube_es.trailer_problem(item("a"), "UC_ES") is None


class FakeChannel:
    def __init__(self, videos, trailer="old"):
        self.videos = {v["id"]: v for v in videos}
        self.channel = {"description": "x", "unsubscribedTrailer": trailer}
        self.puts = []

    def req(self, method, url, tok, body=None, **k):
        if method == "PUT":
            self.puts.append(body)
            self.channel = dict(body["brandingSettings"]["channel"])
            return body, 200
        if "/videos?" in url:
            ids = url.split("id=")[1].split("&")[0].split(",")
            return {"items": [self.videos[i] for i in ids if i in self.videos]}, 200
        return {"items": [{"id": "UC_ES", "brandingSettings": {"channel": dict(self.channel)}}]}, 200


def test_set_trailer_sets_reads_back_and_logs(monkeypatch, tmp_path):
    fake = FakeChannel([item("good1")])
    monkeypatch.setattr(youtube_es, "req", fake.req)
    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(channel_en, "BRANDING_LOG", tmp_path / "log.json")
    assert youtube_es.set_trailer("tok", "UC_ES", "good1", why="test") is True
    assert fake.channel["unsubscribedTrailer"] == "good1" and fake.channel["description"] == "x"   # nothing else
    h = json.loads((tmp_path / "log.json").read_text())["history"][-1]
    assert (h["lang"], h["field"], h["before"], h["after"]) == ("es", "trailer", "old", "good1")
    assert youtube_es.set_trailer("tok", "UC_ES", "good1") is True and len(fake.puts) == 1          # idempotent


def test_set_trailer_refuses_held_private_or_foreign_video(monkeypatch, tmp_path):
    fake = FakeChannel([item("y5GdfhrwDvM"), item("priv", privacy="private"), item("en1", channel="UC_EN")])
    monkeypatch.setattr(youtube_es, "req", fake.req)
    monkeypatch.setattr(channel_en, "BRANDING_LOG", tmp_path / "log.json")
    for vid in ("y5GdfhrwDvM", "priv", "en1", "missing"):
        assert youtube_es.set_trailer("tok", "UC_ES", vid) is False
    assert fake.puts == [] and not (tmp_path / "log.json").exists()


def test_set_description_logs_before_and_after(monkeypatch, tmp_path):
    fake = FakeChannel([])
    monkeypatch.setattr(youtube_es, "req", fake.req)
    monkeypatch.setattr(time, "sleep", lambda s: None)
    monkeypatch.setattr(channel_en, "BRANDING_LOG", tmp_path / "log.json")
    assert youtube_es.set_description("tok", "UC_ES", why="test") is True
    assert fake.channel["description"] == youtube_es.DESCRIPTION and fake.channel["unsubscribedTrailer"] == "old"
    h = json.loads((tmp_path / "log.json").read_text())["history"][-1]
    assert (h["field"], h["before"], h["after"]) == ("description", "x", youtube_es.DESCRIPTION)


# --- Manual retitle (title_swap --video) -----------------------------------------------------------------------
OLD = "GTA 6 Trivia: 50 Facts, Leaks & Spoilers (Quiz)"
SNIP = {"channelId": "UC_EN", "title": OLD, "description": "desc", "categoryId": "20", "tags": ["GTA 6", "quiz"],
        "defaultLanguage": "en", "defaultAudioLanguage": "en"}


class FakeVideo:
    def __init__(self, snippet=None, loc=None):
        self.snippet = dict(snippet or SNIP)
        self.loc = loc if loc is not None else {"en": {"title": OLD, "description": "desc"}}
        self.puts = []

    def req(self, method, url, tok, body=None, **k):
        if method == "PUT":
            self.puts.append((url, body))
            self.snippet = dict(body["snippet"], channelId=self.snippet["channelId"])
            if "localizations" in body:
                self.loc = body["localizations"]
            return body, 200
        return {"items": [{"id": "vid1", "snippet": dict(self.snippet), "status": {"privacyStatus": "public"},
                           "localizations": self.loc}]}, 200


def test_snippet_body_changes_only_the_title():
    b = title_swap.snippet_body(SNIP, "New title")
    assert b == {"title": "New title", "description": "desc", "categoryId": "20", "tags": ["GTA 6", "quiz"],
                 "defaultLanguage": "en", "defaultAudioLanguage": "en"}


def test_retitle_stops_when_the_live_title_differs(monkeypatch, tmp_path):
    fake = FakeVideo(dict(SNIP, title="Something else"))
    monkeypatch.setattr(title_swap, "req", fake.req)
    ok, msg = title_swap.retitle("tok", "vid1", "GTA 6 Trivia: 50 Facts (Quiz)", OLD, "why", "UC_EN",
                                 history=tmp_path / "h.jsonl")
    assert not ok and msg.startswith("STOP") and fake.puts == [] and not (tmp_path / "h.jsonl").exists()


def test_retitle_refuses_another_channels_video(monkeypatch, tmp_path):
    fake = FakeVideo(dict(SNIP, channelId="UC_OTHER"))
    monkeypatch.setattr(title_swap, "req", fake.req)
    ok, _ = title_swap.retitle("tok", "vid1", "New", OLD, "why", "UC_EN", history=tmp_path / "h.jsonl")
    assert not ok and fake.puts == []


def test_retitle_changes_only_the_title_reads_back_and_logs(monkeypatch, tmp_path):
    fake = FakeVideo()
    monkeypatch.setattr(title_swap, "req", fake.req)
    new = "GTA 6 Trivia: 50 Facts (Quiz)"
    ok, msg = title_swap.retitle("tok", "vid1", new, OLD, "OWNER-TODO #16", "UC_EN", history=tmp_path / "h.jsonl")
    assert ok, msg
    (url, body), = fake.puts
    assert "part=snippet,localizations" in url
    assert body["snippet"] == title_swap.snippet_body(SNIP, new)
    assert body["localizations"] == {"en": {"title": new, "description": "desc"}}   # same title copy, same description
    line = json.loads((tmp_path / "h.jsonl").read_text())
    assert (line["video"], line["from"], line["to"], line["kind"], line["why"]) == ("vid1", OLD, new, "manual",
                                                                                  "OWNER-TODO #16")
    ok, msg = title_swap.retitle("tok", "vid1", new, OLD, "again", "UC_EN", history=tmp_path / "h.jsonl")
    assert ok and "nothing sent" in msg and len(fake.puts) == 1                     # idempotent


def test_retitle_dry_run_sends_nothing(monkeypatch, tmp_path):
    fake = FakeVideo()
    monkeypatch.setattr(title_swap, "req", fake.req)
    ok, msg = title_swap.retitle("tok", "vid1", "New", OLD, "why", "UC_EN", dry_run=True, history=tmp_path / "h.jsonl")
    assert ok and msg.startswith("WOULD RETITLE") and fake.puts == []
