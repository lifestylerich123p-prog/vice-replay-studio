"""Dec 20: a long-form guide with a site_target gets its own counted /v/<slug>/ page (utm_medium=long); a long video
without one, and Shorts' behaviour, are unchanged."""
import tempfile
from pathlib import Path

from studio import sitelinks


def test_long_guide_detection():
    assert sitelinks.long_guide({"format": "guide", "site_target": "/guides/x/", "segments": []})
    assert not sitelinks.long_guide({"format": "guide", "segments": []})
    assert not sitelinks.long_guide({"format": "guide", "site_target": "/guides/x/", "short": [{}]})


def test_long_guide_page_counts_apart():
    html = sitelinks.page({"slug": "gta6-x-guide", "title": "GTA 6 X guide", "format": "guide",
                           "site_target": "/guides/gta-6-stolen-cars-guide/"}, "en")
    assert "/guides/gta-6-stolen-cars-guide/" in html and "utm_medium=long" in html
    assert "utm_campaign=gta6-x-guide" in html and "noindex" in html


def test_build_writes_the_long_guide_page():
    with tempfile.TemporaryDirectory() as d:
        sitelinks.build(site=d)
        assert (Path(d) / "v" / "gta6-rare-car-locations-guide" / "index.html").exists()
