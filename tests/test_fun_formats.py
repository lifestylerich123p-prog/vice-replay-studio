"""Dec 23 fun-to-watch upgrade (content/episode-format.md "Fun to watch"): recipe scaffolds carry the mood bed + SFX and
the new "sound"/"look" keys, except English map/location recipes while the English map experiments run; the closers
are text-only; the step-tutorial (English) is shorter; the opt-in multi-reveal recipe; report-only review notes and
the repeated-closer count. Existing episodes are never changed by any of this."""
import json
import re

import pytest

from studio import charts, formats

HOLD = list(formats.EN_MAP_HOLD)


def _seg(text, chart, **kw):
    return dict({"text": text, "chart": chart}, **kw)


# ---- frozen: formats.check() as it was before the Dec 23 change (git show 8a0a32b2:studio/formats.py), verbatim but
# for the module names. Its RECIPES targets and helpers are copied too, so a later edit to formats can't move this.
BEFORE_RECIPES = {"step-tutorial": ((22, 29), (55, 75)), "location-intro": ((17, 29), (45, 75)),
                  "map-challenge": ((15, 25), (35, 65)), "proof-demo": ((20, 29), (50, 75)),
                  "diagram-demo": ((20, 29), (50, 75))}
_EMOJI = re.compile("[\u2600-\u27bf\u2b00-\u2bff\U0001f000-\U0001faff]")
_PAYOFF = ("map", "tier", "versus", "list", "bars", "counter", "meter")
_OWN_MEDIA, _OWN_DIAGRAMS, _TODO = ("media/hardware/", "media/gameplay/"), "media/diagrams/", "TODO"


def _w(text):
    return len(re.findall(r"[\w'’]+", text or ""))


def _check_before_dec23(ep):
    out = []
    recipe = ep.get("recipe")
    secs_, words_ = BEFORE_RECIPES[recipe]
    segs = ep.get("short") or []
    if not segs:
        return ["no short segments"]
    keys = ("chart", "chart_es") if ep.get("short_es") else ("chart",)
    blob = json.dumps(ep, ensure_ascii=False)
    if _TODO in blob:
        out.append(f"{blob.count(_TODO)} TODO left")
    words = sum(_w(s.get("text")) for s in segs)
    lo, hi = words_
    if not lo <= words <= hi:
        out.append(f"{words} words: {recipe} wants {lo}-{hi} (~{secs_[0]}-{secs_[1]} s)")
    first = (segs[0].get("chart") or {}).get("type")
    second = (segs[1].get("chart") or {}).get("type") if len(segs) > 1 else None
    root = formats.ROOT
    if recipe == "step-tutorial":
        if first != "kinetic" or second not in _PAYOFF:
            out.append("step-tutorial: card 1 must be the kinetic answer and card 2 a finished picture (map steps/area, "
                       "list...) so the payoff shows in the first frame")
    elif recipe == "location-intro":
        if first != "kinetic" or not str(segs[0]["chart"].get("bg", "")).startswith("photo:"):
            out.append("location-intro: card 1 needs the place's own official screenshot as 'bg': 'photo:...'")
        elif not (root / segs[0]["chart"]["bg"][6:]).exists():
            out.append(f"location-intro: photo not found: {segs[0]['chart']['bg'][6:]}")
        if len(segs[0]["chart"].get("lines", [])) > 1:
            out.append("location-intro: one line of lettering on the first frame")
        if _w(segs[0].get("text")) > 12:
            out.append("location-intro: first line over 12 words (no long intros)")
    elif recipe == "map-challenge":
        if first != "quiz":
            out.append("map-challenge: card 1 must be the quiz")
        if second != "map":
            out.append("map-challenge: card 2 must be the map reveal")
    elif recipe == "proof-demo":
        if first != "versus":
            out.append("proof-demo: card 1 must be the WRONG/RIGHT versus (the mistake or question, on the photo)")
        for i, s in enumerate(segs[:-1]):
            bg = str((s.get("chart") or {}).get("bg", ""))
            if not bg.startswith("photo:") or not bg[6:].startswith(_OWN_MEDIA):
                out.append(f"proof-demo: segment {i + 1} needs our own photo (bg photo:media/hardware/... or "
                           f"media/gameplay/...)")
            elif not (root / bg[6:]).exists():
                out.append(f"proof-demo: photo not here yet: {bg[6:]}")
        if not any(s.get("result") for s in segs):
            out.append("proof-demo: no 'result' segment (the finished state on screen)")
    elif recipe == "diagram-demo":
        if first != "diagram":
            out.append("diagram-demo: card 1 must be the WRONG/RIGHT diagram")
        for i, s in enumerate(segs[:-1]):
            for key in keys:
                ch = s.get(key) or {}
                img = str(ch.get("img", ""))
                if ch.get("type") != "diagram" or not img.startswith(_OWN_DIAGRAMS):
                    out.append(f"diagram-demo: segment {i + 1} {key} needs our own diagram (type diagram, img "
                               f"{_OWN_DIAGRAMS}...)")
                elif not (root / img).exists():
                    out.append(f"diagram-demo: diagram not drawn yet: {img} (python -m studio.diagrams <set>)")
        if ep.get("card_photos") is not False:
            out.append("diagram-demo: set \"card_photos\": false (no automatic game screenshot behind the drawings)")
        if not any(s.get("result") for s in segs):
            out.append("diagram-demo: no 'result' segment (the finished state on screen)")
    for i, s in enumerate(segs):
        for key in ("chart", "chart_es"):
            ch = s.get(key) or {}
            drawn = " ".join(str(x) for x in (ch.get("lines") or []) + [ch.get("label", ""), ch.get("text", ""),
                                                                         ch.get("title", "")])
            if _EMOJI.search(drawn):
                out.append(f"segment {i + 1} {key}: emoji in card lettering (the headline font draws them as boxes; "
                           f"keep emoji for titles/comments)")
        if s.get("chart") and not s.get("chart_es") and "chart_es" in keys:
            out.append(f"segment {i + 1}: chart without chart_es")
    if not ep.get("claims"):
        out.append("no claims ledger (studio.sources): the gate will block it")
    return out


class TestSoundAndLookKeys:
    def test_tutorial_recipes_get_the_mood_bed_sfx_and_the_new_keys(self):
        for recipe in ("step-tutorial", "proof-demo", "diagram-demo"):
            ep = formats.new(recipe, "gta6-t", "GTA 6 t", steps="Vice City|A", hold=HOLD)
            assert "music" not in ep and "sfx" not in ep, recipe  # the renderer default: mood bed + SFX
            assert ep["mood"] == "bright" and ep["sound"] == 2 and ep["look"] == 2, recipe

    def test_english_map_recipes_keep_todays_audio_while_the_experiments_run(self):
        for recipe in formats.MAP_RECIPES:
            ep = formats.new(recipe, "gta6-t", "GTA 6 t", place="Key Lento", finds="Vice City|A;Key Lento|B",
                             options="Key Lento;Port Gellhorn;Ambrosia", hold=HOLD)
            assert "sound" not in ep and "look" not in ep, recipe
            assert ep["music"] == "none" and ep["sfx"] is False and "en-route-card-2026-12" in ep["music_reason"]
            assert ep["mood"] == "night"
            spanish = formats.new(recipe, "gta6-t-es", "GTA 6 t", place="Key Lento", finds="Vice City|A;Key Lento|B",
                                  options="Key Lento;Port Gellhorn;Ambrosia", es_only=True, hold=HOLD)
            assert spanish["sound"] == 2 and spanish["look"] == 2 and spanish["es_only"] is True
            assert "music" not in spanish
            after = formats.new(recipe, "gta6-t", "GTA 6 t", place="Key Lento", finds="Vice City|A;Key Lento|B",
                                options="Key Lento;Port Gellhorn;Ambrosia", hold=[])
            assert after["sound"] == 2 and "music" not in after  # once both experiments are read

    def test_the_hold_follows_experiments_json(self, tmp_path):
        p = tmp_path / "experiments.json"
        p.write_text(json.dumps({"experiments": [
            {"id": "en-route-card-2026-12", "status": "running from 2026-12-23"},
            {"id": "en-named-next", "status": "closed 2027-01-05: read"}]}))
        assert formats.english_map_hold(p) == ["en-route-card-2026-12"]
        assert formats.english_map_hold(tmp_path / "missing.json") == HOLD  # unreadable: the safe side
        assert set(formats.english_map_hold()) <= set(HOLD)

    def test_scaffold_keys_match_the_engine_and_the_fingerprint(self):
        """The scaffold writes exactly the values the renderer switches on, and the approval fingerprint sees them
        (renderdeps.SHARED_KEYS), so a sound/look change is never invisible to the gate."""
        from studio import make_video, renderdeps
        assert formats.ENGINE == {"sound": make_video.SOUND_PLAN, "look": make_video.LOOK_PLAN}
        assert all(isinstance(v, int) for v in formats.ENGINE.values())
        assert set(formats.ENGINE) <= set(renderdeps.SHARED_KEYS)


class TestClosers:
    def test_scaffold_closers_are_text_only(self):
        for recipe in formats.RECIPES:
            ep = formats.new(recipe, "gta6-t", "GTA 6 t", steps="Vice City|A", place="Key Lento",
                             finds="Vice City|A;Key Lento|B", options="Key Lento;Port Gellhorn;Ambrosia", hold=HOLD)
            for key in ("chart", "chart_es"):
                drawn = " ".join(ep["short"][-1][key].get("lines", []))  # location-intro ends on its detail card
                assert not formats.EMOJI.search(drawn), (recipe, key, drawn)
            assert not [i for i in formats.check(ep) if "emoji" in i], recipe
        st = formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="Vice City|A", hold=HOLD)
        assert st["short"][-1]["chart"]["lines"] == ["WORKED?", "YES OR NO"]
        assert st["short"][-1]["chart_es"]["lines"] == ["¿TE SALIÓ?", "¿SÍ O NO?"]
        assert st["short"][-1]["chart_es"]["locale"] == "es"

    def test_closer_kind_flags_plugs_and_open_opinion_questions_only(self):
        assert formats.closer_kind("Full guide on our site, link in bio.") == "plug"
        assert formats.closer_kind("Which one would you pick?") == "opinion"
        assert formats.closer_kind("¿Cuál prefieres?") == "opinion"
        for ok in ("Found it? Comment yes.", "Seen one yet? Comment yes, because", "¿Te salió? Comenta que sí.",
                   "Worked? Yes or no.", ""):
            assert formats.closer_kind(ok) is None, ok

    def test_closer_key_takes_the_final_clause(self):
        assert formats.closer_key("Seen one yet? Comment yes.") == "comment yes"
        assert formats.closer_key("Tell me below, because") == "tell me below because"
        assert formats.closer_key("¿Ya viste uno? Comenta que sí.") == "comenta que sí"

    def test_repeats_counts_closers_and_first_cards_apart_from_variety(self):
        k = {"type": "kinetic", "lines": ["X"]}
        m = {"type": "map", "at": "Vice City"}
        same = {"short": [_seg("Hook.", k), _seg("Map.", m), _seg("Found it? Comment yes.", k)]}
        other = {"short": [_seg("Hook.", {"type": "quiz"}), _seg("Map.", m), _seg("Worked? Tell me why.", k)]}
        eps = {"a": same, "b": same, "c": same, "d": other}
        items = [{"slug": s, "item": "short", "en": ["2026-12-2" + str(i), "8:00 AM"]} for i, s in enumerate("abcd")]
        rep = formats.repeats("en", 12, items=items, load=eps.get)
        assert rep["n"] == 4
        assert rep["closers"] == [("comment yes", 3)]
        assert rep["first_cards"] == [("kinetic hook on the finished map card", 3)]
        rows, warn = formats.variety("en", today="2026-12-19", items=items, load=eps.get)
        assert all("closer" not in w for w in warn)  # the template warning list keeps its meaning
        assert formats.repeats("en", 2, items=items, load=eps.get)["n"] == 2  # only the newest n


class TestStepTutorial:
    def test_english_targets_are_shorter_and_spanish_keeps_the_old_ones(self):
        r = formats.RECIPES["step-tutorial"]
        assert r["seconds"] == (15, 20) and r["words"][1] <= 50 and r["max_steps"] == 3
        assert r["seconds_es"] == (22, 29) and r["words_es"] == (55, 75)

    def test_card_two_is_the_map_only_for_printed_labels(self):
        on_map = formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="Vice City|A;Key Lento|B", hold=HOLD)
        assert on_map["short"][1]["chart"]["style"] == "steps"
        off_map = formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="the bank's back door|A", hold=HOLD)
        two = off_map["short"][1]["chart"]
        assert two["type"] == "list" and len(two["items"]) == 1  # ONE finished-result picture
        assert two["type"] in charts.PAYOFF_TYPES  # the hook still opens on the finished picture
        assert formats.check(off_map) and not [i for i in formats.check(off_map) if "payoff shows" in i]

    def test_more_than_three_english_steps_ask_for_a_connected_set(self):
        with pytest.raises(ValueError, match="connected set"):
            formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="A|1;B|2;C|3;D|4", hold=HOLD)
        es = formats.new("step-tutorial", "gta6-t-es", "GTA 6 t", steps="A|1;B|2;C|3;D|4", es_only=True, hold=HOLD)
        assert [s["chart"].get("n") for s in es["short"] if s["chart"]["type"] == "countdown"] == [1, 2, 3, 4]

    def test_optional_catch_card_sits_before_the_closer(self):
        ep = formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="Vice City|A", catch="Skip the alarm", hold=HOLD)
        assert ep["short"][-2]["chart"]["lines"] == ["SKIP THE ALARM"]
        plain = formats.new("step-tutorial", "gta6-t", "GTA 6 t", steps="Vice City|A", hold=HOLD)
        assert len(plain["short"]) == len(ep["short"]) - 1

    def test_spanish_only_words_count_the_spanish_lines(self):
        ep = {"recipe": "step-tutorial", "recipe_version": 2, "es_only": True, "claims": [{}], "short": [
            _seg("x", {"type": "kinetic"}, text_es=" ".join(["palabra"] * 30), chart_es={"type": "kinetic"}),
            _seg("x", {"type": "map"}, text_es=" ".join(["palabra"] * 30), chart_es={"type": "map"})]}
        assert not [i for i in formats.check(ep) if "words" in i]  # 60 Spanish words: inside 55-75
        ep.pop("es_only")
        assert [i for i in formats.check(ep) if "words" in i] == ["2 words: step-tutorial wants 32-50 (~15-20 s)"]
        ep.pop("recipe_version")  # written before Dec 23: the old rule (English "text" against 55-75)
        ep["es_only"] = True
        assert [i for i in formats.check(ep) if "words" in i] == ["2 words: step-tutorial wants 55-75 (~22-29 s)"]

    def test_scaffolds_carry_the_recipe_version_which_is_a_render_key(self):
        from studio import renderdeps
        for recipe in formats.RECIPES:
            ep = formats.new(recipe, "gta6-t", "GTA 6 t", steps="Vice City|A", place="Key Lento",
                             finds="Vice City|A;Key Lento|B", options="Key Lento;Port Gellhorn;Ambrosia", hold=HOLD)
            assert ep["recipe_version"] == formats.RECIPE_VERSION == 2 and formats.new_style(ep), recipe
        # Dec 24: it changes the picture rotation and the audio mix, so it must change the fingerprint an approval is
        # bound to; an episode without the key keeps the fingerprint it was approved with
        old = {"short": [{"text": "x"}], "sound": 2, "look": 2}
        assert "recipe_version" in renderdeps.SHARED_KEYS
        assert renderdeps.video_inputs(old)["episode"] == {"sound": 2, "look": 2}
        assert renderdeps.h(renderdeps.video_inputs(dict(old, recipe_version=2))) != renderdeps.h(renderdeps.video_inputs(old))
        assert not formats.new_style({"look": 2}) and not formats.new_style({})  # an upgraded older Short keeps its targets
        assert not formats.new_style({"recipe_version": "two"}) and not formats.new_style({"look": "2"})

    def test_new_targets_only_for_new_style_episodes(self):
        seventy = " ".join(["word"] * 70)
        old = {"recipe": "step-tutorial", "claims": [{}], "short": [
            _seg(seventy, {"type": "kinetic"}), _seg("Map.", {"type": "map", "at": "Vice City"})]}
        assert not [i for i in formats.check(old) if "words" in i]  # 71 words: inside the old 55-75
        assert [i for i in formats.check(dict(old, recipe_version=2)) if "words" in i] == [
            "71 words: step-tutorial wants 32-50 (~15-20 s)"]
        upgraded = dict(old, sound=2, look=2)  # an older Short given the new sound/look keeps the old 55-75 words
        assert not [i for i in formats.check(upgraded) if "words" in i]

    def test_review_notes_are_for_new_how_tos_only(self):
        ep = json.load(open("episodes/gta6-jewelry-store-rob-how.json"))
        assert not formats.new_style(ep)
        notes = formats.review_notes(ep, hold=HOLD)
        for gone in ("multi-row list", "countdown steps", "aims at 15-20 s"):  # a booked How-To is never re-cut
            assert not any(gone in n for n in notes), gone
        assert all("for new Shorts" in n for n in notes if "music off" in n)
        assert formats.check(ep) == []  # booked: OK before and after Dec 23
        fresh = formats.review_notes(dict(ep, recipe_version=2), hold=HOLD)
        assert any("multi-row list" in n for n in fresh)
        assert any("countdown steps" in n for n in fresh)
        assert any("aims at 15-20 s" in n for n in fresh)

    def test_check_is_unchanged_for_every_episode_written_before(self):
        """Dec 24 review: check() on every existing recipe episode without the new marker gives exactly what the
        pre-Dec 23 rule gave (frozen below as _check_before_dec23), so no booked or reserve file is told to change."""
        seen = 0
        for p in sorted((formats.ROOT / "episodes").glob("*.json")):
            ep = json.loads(p.read_text())
            if ep.get("recipe") not in BEFORE_RECIPES or formats.new_style(ep):
                continue
            seen += 1
            assert formats.check(ep) == _check_before_dec23(ep), p.name
        assert seen  # Dec 24: 13 step-tutorial / diagram-demo How-Tos (booked, reserve or published) were checked


class TestMultiReveal:
    def _filled(self):
        k = {"type": "kinetic", "lines": ["2 SHOPS", "+ THE CODE"]}
        ep = formats.new("multi-reveal", "gta6-t", "GTA 6 t", finds="Little Cuba|Shop 1;Vice Beach|Shop 2",
                         payoff="CODE 0451", hold=[])
        lines = ["Two shops and the safe code, here.",
                 "Shop one sits in Little Cuba, right by the water.",
                 "Shop two is on Vice Beach, next to the pier.",
                 "And the safe code is zero four five one.",
                 "Found both? Comment yes."]
        for seg, line in zip(ep["short"], lines):
            seg["text"] = line
        ep["short"][0]["chart"] = k
        ep["claims"] = [{"claim": "shop 1"}, {"claim": "shop 2"}, {"claim": "code"}]
        return ep

    def test_scaffold_shape_and_tag(self):
        ep = formats.new("multi-reveal", "gta6-t", "GTA 6 t", finds="Little Cuba|A;Vice Beach|B;Key Lento|C", hold=[])
        kinds = [s["chart"]["type"] for s in ep["short"]]
        assert kinds == ["kinetic", "map", "map", "map", "kinetic", "kinetic"]
        assert ep["structure"] == "multi-reveal" and ep["recipe"] == "multi-reveal"
        assert all(s.get("answer") for s in ep["short"][1:-1])
        assert [s["chart"]["n"] for s in ep["short"][1:4]] == [1, 2, 3]
        with pytest.raises(ValueError):
            formats.new("multi-reveal", "gta6-t", "GTA 6 t", finds="Little Cuba|A", hold=[])
        r = formats.RECIPES["multi-reveal"]
        assert r["seconds"] == (15, 19) and r["words"][1] <= 50

    def test_filled_episode_passes_check_and_lands_find_two_in_the_window(self):
        ep = self._filled()
        assert [i for i in formats.check(ep) if "TODO" not in i] == []  # the Spanish lines are still placeholders
        notes = formats.review_notes(ep, hold=[])
        assert any(n.startswith("a new reveal card starts at") for n in notes), notes
        assert not any("pin line" in n for n in notes)
        assert not any("claims" in n for n in notes)

    def test_check_flags_a_single_find_and_a_missing_tag(self):
        ep = self._filled()
        del ep["short"][2]
        ep.pop("structure")
        issues = formats.check(ep)
        assert any("2+ separate verified finds" in i for i in issues)
        assert any('"structure": "multi-reveal"' in i for i in issues)

    def test_short_pin_lines_and_english_hold_are_noted(self):
        ep = self._filled()
        ep["short"][1]["text"] = "Little Cuba."
        notes = formats.review_notes(ep, hold=HOLD)
        assert any("pin line" in n for n in notes)
        assert any("English multi-reveal waits" in n for n in notes)
        ep["es_only"] = True
        assert not any("English multi-reveal waits" in n for n in formats.review_notes(ep, hold=HOLD))


class TestReviewNotes:
    def test_music_off_needs_a_reason_unless_owner_gameplay(self):
        ep = {"music": "none", "short": [_seg("Hook here.", {"type": "kinetic"})]}
        assert any("music off without a reason" in n for n in formats.review_notes(ep, hold=[]))
        ep["music_reason"] = "owner gameplay carries its own game sound"
        assert not any("music off" in n for n in formats.review_notes(ep, hold=[]))
        ep.pop("music_reason")
        ep["short"][0]["media"] = "media/gameplay/clip.mp4"
        assert not any("music off" in n for n in formats.review_notes(ep, hold=[]))

    def test_english_map_short_with_the_new_keys_during_the_hold_is_noted(self):
        ep = {"category": "location", "sound": 2, "look": 2, "short": [_seg("x", {"type": "kinetic"})]}
        assert any("remove them" in n for n in formats.review_notes(ep, hold=HOLD))
        assert not any("remove them" in n for n in formats.review_notes(ep, hold=[]))
        ep["es_only"] = True
        assert not any("remove them" in n for n in formats.review_notes(ep, hold=HOLD))

    def test_still_opening_map_zoom_callout_and_devices(self):
        ep = {"category": "how-to", "short": [
            _seg("Here it is.", {"type": "map", "at": "Vice City"}, zoom={"x": 0.5, "y": 0.5}),
            _seg("Ring.", {"type": "kinetic"}, callout={"x": 0.5, "y": 0.5}),
            _seg("Wrong or right.", {"type": "versus"})]}
        notes = " | ".join(formats.review_notes(ep, hold=[]))
        assert "opens on a bare map card" in notes
        assert "never zoom map cards" in notes
        assert "hand-placed callout" in notes and "mappins.where" not in notes
        assert "devices" in notes and '"device"' in notes
        ep["device"] = "callout"
        assert '"device":' not in " | ".join(formats.review_notes(ep, hold=[]))
        spot = {"category": "location", "short": [_seg("Here.", {"type": "kinetic"}, callout={"x": 0.5, "y": 0.4})]}
        assert any("none until their readouts" in n for n in formats.review_notes(spot, hold=HOLD))
        assert not any("none until their readouts" in n for n in formats.review_notes(spot, hold=[]))

    def test_callout_notes_follow_the_pin_key(self):
        """Dec 24 review: a {"pin": ...} callout on a map card is placed by the renderer (make_video.pin_callout), so
        no note; hand-typed x/y on a map card miss the pin, so the note asks for {"pin": ...}; a pin callout on a
        card without a map draws no ring."""
        def notes(seg):
            return [n for n in formats.review_notes({"category": "how-to", "device": "callout", "short": [
                _seg("Hook here.", {"type": "kinetic"}), seg]}, hold=[]) if "callout" in n]
        map_card = {"type": "map", "at": "Vice City", "label": "here"}
        assert notes(_seg("Right here.", map_card, callout={"pin": True, "at": 0.5})) == []
        assert notes(_seg("Right here.", map_card, callout={"pin": 1, "at": 0.5, "label": "B"})) == []
        typed = notes(_seg("Right here.", map_card, callout={"x": 0.5, "y": 0.4, "at": 0.5}))
        assert len(typed) == 1 and '"pin": true' in typed[0] and "miss the pin" in typed[0]
        off_map = notes(_seg("A list.", {"type": "list", "items": [["A", "1"]]}, callout={"pin": True}))
        assert len(off_map) == 1 and "map cards only" in off_map[0] and "no ring" in off_map[0]
        row = notes(_seg("A list.", {"type": "list", "items": [["A", "1"]]}, callout={"x": 0.5, "y": 0.4}))
        assert len(row) == 1 and "frame grab" in row[0]
        for n in typed + off_map + row:
            assert "mappins.where" not in n
        steps = {"type": "map", "style": "steps", "steps": [{"at": "Vice City"}, {"at": "Key Lento"}]}
        assert notes(_seg("Stop two.", steps, callout={"pin": 2})) == []
        for bad, card in ((3, steps), ("two", steps), (0, steps), (False, steps), (2, map_card)):
            got = notes(_seg("Here.", card, callout={"pin": bad}))
            assert len(got) == 1 and "names no pin" in got[0], (bad, got)

    def test_notes_never_change_the_six_priorities(self):
        """review() keeps its six (priority, ok, note) rows; the notes are a separate list."""
        ep = json.load(open("episodes/gta6-jewelry-store-rob-how.json"))
        assert len(formats.review(ep)) == 6
        assert all(isinstance(n, str) for n in formats.review_notes(ep, hold=HOLD))


class TestRecords:
    def test_running_experiments_record_the_straddle(self):
        d = json.loads((formats.ROOT / "content" / "learn" / "experiments.json").read_text())
        by_id = {e["id"]: e for e in d["experiments"]}
        for xid in ("es-native-hook", "es-guia-numerada-2026-12", "en-route-card-2026-12", "en-named-next"):
            notes = [n for n in by_id[xid].get("straddle_notes", []) if n.get("date") == "2026-12-23"]
            assert len(notes) == 1, xid
            assert "code hash" in notes[0]["note"] and '"sound": 2' in notes[0]["note"], xid

    def test_docs_carry_the_rules(self):
        root = formats.ROOT
        fmt = (root / "content" / "episode-format.md").read_text()
        assert "## Fun to watch (Dec 23)" in fmt and "music_reason" in fmt and "never `zoom` a map card" in fmt.lower()
        backlog = (root / "docs" / "EXPERIMENT-BACKLOG.md").read_text()
        assert "Operational definition" in backlog and "Blind coding" in backlog and "Cap" in backlog
        for doc in ("docs/HOWTO.md", ".claude/commands/daily-video.md", ".claude/agents/vice-replay-es-director.md"):
            text = (root / doc).read_text()
            assert "Fun to watch" in text.replace("FUN TO WATCH", "Fun to watch") and "rendercheck" in text, doc
