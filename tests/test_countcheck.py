"""Dec 24 (L-absence-claims, repeat 1): lines that count guides need the right number and a recorded search."""
import json

from studio import countcheck as c


def _ep(line="Two guides say the night runs until 4.", hosts=("vice.com", "game8.co", "www.gtabase.com"), **kw):
    ev = [{"url": f"https://{h}/x", "type": "guide", "quote": "until 4 AM"} for h in hosts]
    ev.append({"url": "https://www.rockstargames.com/x", "type": "official", "quote": "map"})
    return {"slug": "x", "segments": [{"text": line}, {"text": "Look up."}],
            "claims": [{"claim": "until 4", "keywords": ["until 4"], "evidence": ev}], **kw}


def test_count_higher_than_the_ledger_is_wrong_for_sure():
    certain, _ = c.problems(_ep("Four guides say the night runs until 4."))
    assert len(certain) == 1 and "says 4, the ledger shows 3" in certain[0]
    assert c.problems(_ep("Three guides say the night runs until 4."))[0] == []


def test_low_count_is_a_place_to_look():
    assert len(c.low(_ep())) == 1
    assert c.low(_ep("Three guides say the night runs until 4.")) == []


def test_counted_lines_need_a_recorded_search_and_a_change_needs_a_new_one():
    ep = _ep("Three guides give you until 4.")
    assert len(c.problems(ep)[1]) == 1
    c.record(ep, "Dec 24: all saved pages of the 3 sites", at="2026-12-24")
    assert c.problems(ep) == ([], [])
    ep["segments"][0]["text"] = "Three guides say you have until 4."
    assert len(c.problems(ep)[1]) == 1


def test_small_text_spanish_and_vague_counts_are_read():
    ep = {"segments": [{"text": "Go in.", "sub": "according to one wiki", "text_es": "Dos guías dicen que es gratis."},
                       {"text": "Another one just says pay."}, {"text": "The guides disagree here."}, {"text": "One night, she's in the trunk."}]}
    assert [w for w, _ in c.counted(ep)] == ["main[0].text_es", "main[0].sub", "main[1].text", "main[2].text"]


def test_record_from_the_command_line_keeps_the_file_format(tmp_path, capsys):
    p = tmp_path / "e.json"
    p.write_text(json.dumps(_ep("Three guides give you until 4."), indent=1) + "\n")
    assert c.main([str(p)]) == 1
    assert c.main([str(p), "--record", "Dec 24: searched"]) == 0
    assert c.main([str(p)]) == 0 and p.read_text().endswith("}\n")
    p.write_text(json.dumps(_ep("Five guides give you until 4."), indent=1))
    assert c.main([str(p), "--record", "Dec 24: searched"]) == 1 and "count_audit" not in p.read_text()


def test_tails_show_the_words_right_after_a_quote():
    ep = _ep(hosts=("vice.com",))
    ep["claims"][0]["evidence"][0]["quote"] = "the fee is optional the first time around"
    page = lambda url: "She wakes up. The fee is  optional the first time around. And the very last. Go in."
    assert c.tails(ep, page)[0][3].startswith(". And the very last.")
    assert c.tails(ep, lambda url: "nothing here")[0][3] is None
