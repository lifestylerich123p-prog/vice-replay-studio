"""Dec 26: the still map pictures stopped building when a pin was renamed, and a rebuild would have overwritten the
easter eggs guide's corrected sentences."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("map_pictures", ROOT / "tools" / "map_pictures.py")
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)


def test_every_pinned_egg_still_exists_on_the_map():
    by = mp.pins_by_title()
    assert not [t for t, _, _ in mp.EGGS if t not in by]


def test_a_rebuild_changes_only_the_picture_size_in_the_guide():
    old = '<img src="/img/maps/a.jpg" width="10" height="20" alt="x"><li>Corrected words</li><img src="/img/maps/b.jpg" width="1" height="2">'
    assert mp.set_size(old, "a.jpg", 30, 40) == old.replace('width="10" height="20"', 'width="30" height="40"')


def test_the_guide_shows_every_picture():
    text = (ROOT / "site/guides/gta-6-easter-eggs.json").read_text()
    assert not [n for n, *_ in mp.PICTURES if n not in text]
    json.loads(text)
