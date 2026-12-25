from studio import cardphotos


def test_exact_names_win():
    assert cardphotos.exact("The Grotti Cheetah is GTA 6's fastest car")[0].startswith("car-grotti-cheetah")
    assert cardphotos.exact("How big is the GTA 6 map?") == ["leonida-map-poster"]
    assert cardphotos.pick("Ranking the Squalo boat", 0).startswith("media/official/car-squalo")


def test_video_picks_stay_in_the_vetted_pool():
    for text in ["Lucia's best outfits", "Jason in Vice City", "GTA 6 news", "bank vaults pay the most"]:
        name = cardphotos.pick(text, 0).rsplit("/", 1)[-1][:-4]
        assert name in cardphotos.SAFE, (text, name)


def test_photo_background_is_darkened_and_zooms():
    from studio import charts
    base = charts._photo_base("media/official/car-grotti-cheetah-01.jpg", 108, 192)
    assert base.size == (int(108 * charts.ZOOM), int(192 * charts.ZOOM))
    first, last = charts._photo_frame(base, 0, 108, 192), charts._photo_frame(base, 1, 108, 192)
    assert first.size == last.size == (108, 192) and first.tobytes() != last.tobytes()
    assert charts._photo_base("media/official/missing.jpg", 108, 192) is None


def test_no_repeat_within_a_video():
    cardphotos.reset()
    picks = [cardphotos.pick("GTA 6 news", i) for i in range(6)]
    assert len(set(picks)) == len(picks)


def test_map_poster_is_not_a_video_background():
    assert "leonida-map-poster" not in cardphotos.SAFE


def test_hook_card_punches_in():
    from studio import charts
    base = charts._photo_base("media/official/car-grotti-cheetah-01.jpg", 108, 192)
    a = charts._photo_frame(base, 0.0, 108, 192, t=0.0, hook=True)
    b = charts._photo_frame(base, 0.1, 108, 192, t=0.45, hook=True)
    assert a.tobytes() != b.tobytes()


def test_duplicate_slab_is_dropped_on_the_hook():
    from studio.make_video import _said_by_card
    assert _said_by_card("A REAL UFO", {"type": "kinetic", "lines": ["GTA 6 HAS", "A REAL UFO"]})
    assert not _said_by_card("JASON'S SECRET", {"type": "text", "text": "Jason was inspired by Steve McQueen"})


def test_hook_pictures_are_bright():
    cardphotos.reset()
    for text in ["4 GTA 6 secrets players just found", "GTA 6 has a real UFO", "The swamp in GTA 6"]:
        name = cardphotos.pick(text, 0).rsplit("/", 1)[-1][:-4]
        assert cardphotos.brightness(name) >= cardphotos.HOOK_MIN, (text, name)


def test_gun_shots_never_reach_a_video():
    """Dec 21: grassrivers-03 (long gun aimed at an alligator) and car-squalo-03 (gun out of a helicopter) left the
    video pool; no automatic pick or exact-name match may bring them back behind a card."""
    assert not cardphotos.SAFE & cardphotos.NOT_IN_VIDEO
    for text in ["swamp grassrivers alligator", "Squalo boat chase", "everglades airboat"]:
        assert not set(cardphotos.exact(text, video=True)) & cardphotos.NOT_IN_VIDEO, text
        cardphotos.reset()
        for i in range(8):
            assert cardphotos.pick(text, i).rsplit("/", 1)[-1][:-4] not in cardphotos.NOT_IN_VIDEO, (text, i)


def test_excluding_a_picture_moves_no_other_card(monkeypatch):
    """Excluded pictures keep their place in the rotation and pass their turn on: every card whose picture wasn't
    excluded renders exactly as before, so already-checked reserves don't change background."""
    texts = ["swamp grassrivers alligator", "Squalo boat chase", "GTA 6 news", "secret island boat", "Vice City nightlife",
             "hidden places on the map", "fastest car", "everglades airboat", "Port Gellhorn motel", "city skyline"]
    before = {}
    monkeypatch.setattr(cardphotos, "NOT_IN_VIDEO", set())
    monkeypatch.setattr(cardphotos, "SAFE", cardphotos.SAFE | {"grassrivers-03", "car-squalo-03", "grassrivers-04",
                                                               "vice-city-17", "vice-city-03", "port-gellhorn-01"})
    for t in texts:
        for i in range(4):
            cardphotos.reset()
            before[(t, i)] = cardphotos.pick(t, i)
    monkeypatch.undo()
    moved = 0
    for (t, i), old in before.items():
        cardphotos.reset()
        new = cardphotos.pick(t, i)
        assert new.rsplit("/", 1)[-1][:-4] not in cardphotos.NOT_IN_VIDEO
        if old.rsplit("/", 1)[-1][:-4] not in cardphotos.NOT_IN_VIDEO:
            assert new == old, (t, i, old, new)
        else:
            moved += 1
    assert moved  # the sample does hit excluded pictures, so the skip path is exercised


def test_qa_blocks_an_excluded_picture_named_on_a_card():
    from studio import cardphotos as c
    assert "vice-city-03" not in c.SAFE and "grassrivers-04" not in c.SAFE
    src = open("studio/vice/viewcheck.py").read()
    assert "pool = cardphotos.SAFE" in src


def test_new_official_pictures_are_explicit_only():
    """Dec 21: the postcard/site pictures can be named on a card ("bg": "photo:...") but are never auto-picked, so
    adding them moved no existing card."""
    import os
    for n in cardphotos.EXPLICIT_ONLY:
        assert n in cardphotos.SAFE and os.path.exists(f"media/official/{n}.jpg"), n
        assert not any(n.startswith(prefix) for _, prefix in cardphotos.EXACT), n
    for t in ["Vice City skyline", "grassrivers swamp", "Leonida Keys boat", "Port Gellhorn", "Ambrosia refinery"]:
        for i in range(6):
            cardphotos.reset()
            assert cardphotos.pick(t, i).rsplit("/", 1)[-1][:-4] not in cardphotos.EXPLICIT_ONLY


def test_no_pink_headline_over_lettering_at_the_top():
    """Dec 25: 'ACTIVA LA GRABACIÓN' was drawn over the card's own 'GRABACIÓN' (lettering at the top of the frame)."""
    from studio.make_video import slab_covered
    top = {"type": "kinetic", "lines": ["CONFIGURACIONES", "GRABACIÓN"], "band": "top"}
    assert slab_covered("ACTIVA LA GRABACIÓN", top)
    assert not slab_covered("ACTIVA LA GRABACIÓN", {k: v for k, v in top.items() if k != "band"})  # room for it: keep
    assert slab_covered("GRABACIÓN", {k: v for k, v in top.items() if k != "band"})  # the card already says it


def test_follow_button_stays_clear_of_the_captions():
    """Dec 25: the caption 'DID YOU ESCAPE?' touched the lower edge of the follow button on the closing card."""
    from studio import brand
    im = brand.headline_card("", 1080, 1920, True, "FOLLOW FOR DAILY GTA 6").convert("RGBA")
    px = im.load()
    rows = [y for y in range(900, 1500) if px[540, y][3] > 200]
    assert rows and max(rows) <= 1236  # a spoken word at its largest starts at about y 1250
    assert min(rows) >= 1100  # and the button stays under the card's lettering


def test_closing_card_drops_the_small_line_under_the_follow_button():
    """Dec 25: the button covered 'Health · Stamina · Focus' on the closing card."""
    from studio.make_video import clear_of_button
    c = {"type": "kinetic", "lines": ["YOUR REWARD", "PERMANENT BOOST"], "sub": "Health · Stamina · Focus"}
    assert clear_of_button(c) == {"type": "kinetic", "lines": ["YOUR REWARD", "PERMANENT BOOST"]}
    assert c["sub"]  # the episode itself is not changed
    assert clear_of_button(dict(c, band="top"))["sub"]
    assert clear_of_button({"type": "list", "sub": "x"})["sub"] == "x"
