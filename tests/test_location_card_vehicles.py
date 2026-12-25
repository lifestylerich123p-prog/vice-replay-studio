"""Dec 25 (lesson L-named-vehicle-wrong-photo, repeat): in a "where is it" Short (recipe_version 2 with a map card) the
word "car" means THE car the video leads to. The picture rotation used to answer it with any car photo: DRIVESHAFT
GAUNTLET over an off-road buggy, BURNISHED ALVINO (a motorbike) over a red sports car, a cabin's car over a green truck."""
import itertools
from pathlib import Path

import pytest

from studio import cardphotos as cp
from studio import make_video as mv
from studio import vehicle_photos as vp

LINES = ["DRIVESHAFT It's the DriveShaft Gauntlet, and you don't need a Key Cloner. DRIVESHAFT GAUNTLET",
         "PRINCIPE Look for a purple bike, the Burnished Alvino. PRINCIPE BURNISHED ALVINO",
         "REGISTER THE CAR Register the car outside too. It may not come back.",
         "In Chapter 1, you leave it at Brian's garage. YOUR PHOENIX",
         "Open the trunk of the car out front.", "Toma un bote hasta la isla y mira el agua", "Take a boat to the island",
         "Nothing named here at all", "The world is full of secrets"]


@pytest.fixture(autouse=True)
def clean():
    yield
    cp.reset()


def _stem(p):
    return Path(p).stem


def test_a_location_short_never_shows_a_vehicle_its_line_does_not_name():
    for line, i, rot in itertools.product(LINES, range(0, 7), (None, 0, 1, 2)):
        cp.reset(safe_scenery=True, no_cars=True)
        name = _stem(cp.pick(line, i, rotate=rot))
        assert not cp.shows_vehicle(name), (line, i, rot, name)
        assert name in cp.SAFE and name not in cp.NOT_IN_VIDEO


def test_the_exact_vehicle_is_still_shown_when_the_line_names_it():
    cp.reset(safe_scenery=True, no_cars=True)
    assert _stem(cp.pick("The Grotti Cheetah is in the garage", 3)).startswith("car-grotti-cheetah")


def test_a_whole_short_gets_different_pictures():
    cp.reset(safe_scenery=True, no_cars=True)
    got = [cp.pick(line, i) for i, line in enumerate(LINES[:6])]
    assert len(set(got)) == len(got)


def test_every_other_video_keeps_its_old_pictures():
    """How-tos about driving may show cars, and nothing already approved may move."""
    for line, i in itertools.product(LINES, range(0, 7)):
        cp.reset()
        old = cp.pick(line, i)
        cp.reset(no_cars=False)
        assert cp.pick(line, i) == old
    cp.reset()
    assert cp.shows_vehicle(_stem(cp.pick(LINES[2], 3)))
    assert cp._NO_CARS == [False]


def test_make_video_turns_it_on_for_new_location_shorts_only():
    src = Path(mv.__file__).read_text()
    assert 'no_cars=_recipe2 and any((s.get("chart") or {}).get("type") == "map" for s in segments)' in src


def test_spanish_ganado_is_not_the_vapid_ganado():
    assert not cp.exact("Y listo, has ganado el trofeo oculto.")
    assert _stem(cp.exact("the Vapid Ganado")[0]) .startswith("car-vapid-ganado")
    assert "ganado" not in vp.named("Y listo, has ganado el trofeo.") and "ganado" in vp.named("Drive the Vapid Ganado")
