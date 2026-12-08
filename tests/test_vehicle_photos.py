"""A card or line that names a vehicle never plays over a photo of a different vehicle (studio/vehicle_photos.py;
lesson L-named-vehicle-wrong-photo, reviews 2 + 4 of the vehicles long guide, Dec 8)."""
import json

from studio import vehicle_photos as vp


def _ep(*segs):
    return {"slug": "test-no-such-episode", "segments": list(segs)}


def test_names_come_from_site_vehicle_records():
    keys = vp.models()
    assert "mamba" in keys and "cheetah" in keys and "stanier" in keys
    assert vp.named("Steal the '64 Declasse Mamba GT for Randy") == {"mamba"}
    assert vp.named("Any Pay 'n' Spray, after the mission") == set()


def test_review4_case_named_car_over_another_car_is_flagged():
    seg = {"text": "Short answer: any Pay 'n' Spray, after Randy's Mamba GT job.",
           "chart": {"type": "kinetic", "lines": ["GTA 6 CARS"], "sub": "after Mamba GT",
                     "bg": "photo:media/official/wyman-car-collection-02.jpg"}}
    probs = vp.problems(_ep(seg))
    assert len(probs) == 1 and "seg 0" in probs[0] and "mamba" in probs[0]


def test_car_free_background_or_exact_photo_passes():
    skyline = {"text": "Steal the Mamba GT for Randy.", "chart": {"bg": "photo:media/official/vice-city-08.jpg"}}
    exact = {"text": "The '95 Grotti Cheetah is in the garage.",
             "chart": {"bg": "photo:media/official/car-grotti-cheetah-01.jpg"}}
    unnamed = {"text": "Most of the best high-end cars have one.",
               "chart": {"bg": "photo:media/official/car-grotti-cheetah-02.jpg"}}
    assert vp.problems(_ep(skyline, exact, unnamed)) == []


def test_known_model_over_a_different_known_model_is_flagged():
    seg = {"headline": "GROTTI CHEETAH", "text": "Where to find it.",
           "chart": {"bg": "photo:media/official/car-vapid-stanier-01.jpg"}}
    probs = vp.problems(_ep(seg))
    assert probs and "stanier" in probs[0]


def test_review2_case_auto_picked_photo_from_resume_record(tmp_path):
    (tmp_path / "seg_05.resume.json").write_text(json.dumps({"photos": ["media/official/car-vapid-buggy-02.jpg"]}))
    seg = {"text": "Steal the '64 Declasse Mamba GT for Randy.", "chart": {"type": "kinetic", "lines": ["MAMBA GT"]}}
    bgs = vp.backgrounds(seg, 5, tmp_path)
    assert bgs == ["media/official/car-vapid-buggy-02.jpg"]
    assert vp.photo_model(bgs[0]) == "buggy"


def test_photo_model_classes():
    assert vp.photo_model("photo:media/official/vintage-vice-city-pack-vapid-stanier-03.jpg") == "stanier"
    assert vp.photo_model("media/official/safehouse-vehicles-02.jpg") == "another vehicle"
    assert vp.photo_model("media/official/vice-city-01.jpg") is None
    assert vp.photo_model("media/official/leonida-map-poster.jpg") is None


def test_long_form_gate_runs_the_check():
    import inspect
    from studio import longform
    assert "vehicle_photos.problems" in inspect.getsource(longform.checks)
