"""Dec 22 (audit F1): two claims cut on Dec 1 were still on the interactive map in other words: the jets "in the north
half of Mile Zero Air Station" (only one guide says north half; the others agree on "by the hangars") and Barnacle
Beauties "closest to Jason's house" (no readable source says so). sitecheck only knew the Dec 1 wordings, so it never
saw them. The pins are reworded, the live wordings are registered as variants, and the site data is scanned for every
phrase and variant, ignoring case and accents. Correction history ("corrections") is never rendered and is skipped."""
import json
import unicodedata
from pathlib import Path

from studio import sources

ROOT = Path(__file__).resolve().parent.parent
CUT = sources.cut_entries()  # still cut: an entry reopened by the Nov 28 rule is not in it
PINS = {p["id"]: p for p in json.loads((ROOT / "site" / "map-pins.json").read_text())["pins"]}


def norm(s):
    s = unicodedata.normalize("NFKD", s.replace("\u2019", "'"))
    return " ".join("".join(c for c in s if not unicodedata.combining(c)).lower().split())


def wordings():
    for c in CUT:
        for w in [c.get("phrase")] + list(c.get("variants") or []):
            if w:
                yield c.get("phrase"), norm(w)


def strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k != "corrections":  # dated history of what a pin used to say; the builder never reads it
                yield from strings(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f"{path}/{i}")
    elif isinstance(node, str):
        yield path, node


def test_site_data_and_builder_carry_no_cut_claim():
    hits = []
    texts = [(str(f.relative_to(ROOT)) + p, s) for f in sorted((ROOT / "site").rglob("*.json"))
             for p, s in strings(json.loads(f.read_text(encoding="utf-8")))]
    texts.append(("tools/site_guides.py", (ROOT / "tools" / "site_guides.py").read_text(encoding="utf-8")))
    for where, s in texts:
        low = norm(s)
        hits += [f"{where}: {w!r} ({phrase})" for phrase, w in wordings() if w in low]
    assert not hits, hits


def test_the_wordings_found_live_are_registered():
    variants = {c["phrase"]: [norm(v) for v in c.get("variants") or []] for c in CUT}
    for w in ("north half of Mile Zero", "mitad norte de Mile Zero"):
        assert norm(w) in variants["north half of the base"], w
    for w in ("closest to Jason's house", "más cercana a la casa de Jason"):
        assert norm(w) in variants["closest barber"], w


def test_pins_keep_only_what_sources_agree_on():
    jets, barber = PINS["military-base-jets"], PINS["barnacle-beauties-barber-salon"]
    for lang in ("en", "es"):
        assert not any(w in norm(jets[lang]["d"]) for w in ("north half", "mitad norte")), jets[lang]["d"]
        assert not any(w in norm(barber[lang]["d"]) for w in ("closest", "mas cercana", "jason")), barber[lang]["d"]
    assert "hangars" in jets["en"]["d"] and "hangares" in jets["es"]["d"]
    for p in (jets, barber):  # the change is traceable
        assert any(c.get("date") == "2026-12-22" and c.get("from_en") for c in p.get("corrections", [])), p["id"]


def test_answers_pages_drop_the_short_whose_title_makes_the_claim():
    # studio.answers leaves out Shorts whose title holds a cut PHRASE (it doesn't read variants)
    from studio import sources
    up = json.loads((ROOT / "content" / "learn" / "uploads.json").read_text())
    rows = up if isinstance(up, list) else list(up.values())
    title = next(r["title"] for r in rows if isinstance(r, dict) and r.get("slug") == "gta6-barber-shop-where")
    assert any(p in title.lower() for p in sources.cut_phrases()), title


def test_a_cut_claim_comes_back_only_with_the_whole_proof():
    """Dec 31: the registry's own rule (owner Nov 28) in code: 2+ sites with quotes, an independent check, dated after the cut."""
    q = [{"url": "https://www.gtabase.com/a", "quote": "x"}, {"url": "https://game8.co/b", "quote": "y"}]
    good = {"phrase": "p", "status": "confirmed", "checked": "2026-12-07", "why": "one source",
            "confirmed": {"on": "2026-12-31", "by": "independent check", "sources": q}}
    assert sources.reopened(good)
    k = good["confirmed"]
    for bad in ({**good, "status": "unverified"}, {**good, "why": ""}, {**good, "confirmed": None}, {**good, "checked": None},
                {**good, "confirmed": {**k, "by": ""}}, {**good, "confirmed": {**k, "on": "2026-12-07"}},
                {**good, "confirmed": {**k, "sources": q[:1]}}, {**good, "confirmed": {**k, "sources": [q[0], {**q[0], "url": "https://m.gtabase.com/c"}]}},
                {**good, "confirmed": {**k, "sources": [q[0], {**q[1], "quote": " "}]}}):
        assert not sources.reopened(bad), bad


def test_an_incomplete_confirmation_is_still_cut(tmp_path):
    f = tmp_path / "cut.json"
    f.write_text(json.dumps({"claims": [{"phrase": "the moon is a garage", "status": "confirmed", "checked": "2026-12-07", "why": "w"}]}))
    assert sources.cut_hits("Yes, the moon is a garage.", sources.cut_phrases(f), sources.cut_entries(f)) == ["the moon is a garage"]


def test_every_reopened_entry_in_the_registry_is_complete():
    raw = json.loads((ROOT / "content" / "learn" / "cut-claims.json").read_text())["claims"]
    assert [c["phrase"] for c in raw if c.get("status") == "confirmed" and not sources.reopened(c)] == []
