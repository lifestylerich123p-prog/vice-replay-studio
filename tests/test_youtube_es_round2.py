"""Dec 23 upgrade scan round 2 GH-4: the Spanish uploader asks the gate with the exact description it is about to
send (approvals.require refuses any text the gate didn't check)."""
import datetime as dt

from studio import approvals, youtube_es
from tests.test_youtube_es import _es_world


def test_the_uploader_passes_the_description_it_sends(tmp_path, monkeypatch):
    seen, sent = [], []
    _es_world(tmp_path, monkeypatch, dt.datetime.now(youtube_es.ET) + dt.timedelta(hours=3))
    monkeypatch.setattr(approvals, "require", lambda *a, **k: seen.append(k) or {})
    real_upload = youtube_es.upload
    monkeypatch.setattr(youtube_es, "upload", lambda tok, path, title, desc, *a, **k: sent.append(desc) or
                        real_upload(tok, path, title, desc, *a, **k))
    youtube_es.main()
    ep = {"slug": "gta6-x", "short": [{"text": "a", "text_es": "b"}],
          "short_es": {"title": "GTA 6: dónde está X #Shorts", "description": "Dónde."}}
    assert seen and seen[0]["description"] == youtube_es.final_description(ep, ep["short_es"])
    assert sent == [seen[0]["description"]]          # the checked text is the one handed to upload()
