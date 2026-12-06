"""Impl 002.3 #1 (owner Dec 6): rebuilding content/INDEX.md in a fresh container must not erase verified YouTube ids.
The committed publishing receipts (content/learn/uploads.json = English channel, uploads-es.json = Spanish channel) are
the authority; local output/<slug>/uploaded.json only exists where the upload ran and can only add a flagged id."""
import json
import os
import time

from studio import tidy

EN_ID, ES_ID, OLD_ID, LOCAL_ID = "AAAAAAAAAA1", "BBBBBBBBBB2", "CCCCCCCCCC3", "DDDDDDDDDD4"


def _tree(tmp_path, monkeypatch, en=None, es=None):
    monkeypatch.setattr(tidy, "ROOT", tmp_path)
    learn = tmp_path / "content" / "learn"
    learn.mkdir(parents=True)
    (tmp_path / "episodes").mkdir()
    for slug in ("map-a", "map-b"):
        (tmp_path / "episodes" / f"{slug}.json").write_text(json.dumps({"slug": slug, "title": slug.upper()}))
    reg_en = {EN_ID: {"slug": "map-a", "item": "short", "title": "A", "uploaded": "2026-12-01T08:00:00"},
              OLD_ID: {"slug": "map-a", "item": "short-repeat", "title": "A", "uploaded": "", "hidden": "set private"}}
    reg_es = {ES_ID: {"slug": "map-a", "item": "short", "title": "A es", "uploaded": "2026-12-01T12:30:00"}}
    (learn / "uploads.json").write_text(json.dumps(reg_en if en is None else en))
    (learn / "uploads-es.json").write_text(json.dumps(reg_es if es is None else es))
    return learn


def _local(tmp_path, slug, data):
    d = tmp_path / "output" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "uploaded.json").write_text(data if isinstance(data, str) else json.dumps(data))
    return d / "uploaded.json"


def _row(tmp_path, slug):
    for line in (tmp_path / "content" / "INDEX.md").read_text().splitlines():
        if f"| {slug} |" in line:
            return line
    return ""


def test_fresh_container_without_local_history_shows_every_registry_id(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)  # no output/ folder at all: a fresh clone
    assert tidy.write_index() == []
    row = _row(tmp_path, "map-a")
    assert f"short: {EN_ID}" in row and f"es short: {ES_ID}" in row
    assert f"short-repeat: {OLD_ID} (private)" in row  # existing published (now private) video keeps its id


def test_missing_or_incomplete_local_records_never_hide_registry_ids(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)
    _local(tmp_path, "map-a", "{not json")  # corrupt receipt
    _local(tmp_path, "map-b", {"short": {"title": "no id yet"}, "news": "pending"})  # incomplete receipt
    problems = tidy.write_index()
    assert f"short: {EN_ID}" in _row(tmp_path, "map-a")
    assert _row(tmp_path, "map-b").endswith("| - |")  # nothing invented
    assert any("unreadable" in p for p in problems)


def test_local_receipt_can_add_a_flagged_id_but_not_replace_a_registry_record(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)
    _local(tmp_path, "map-b", {"short": {"id": LOCAL_ID}})
    problems = tidy.write_index()
    assert f"short: {LOCAL_ID} (local receipt only, not in uploads.json)" in _row(tmp_path, "map-b")
    assert any(LOCAL_ID in p and "no registry record" in p for p in problems)


def test_conflicting_slug_keeps_the_registry_record_and_reports_it(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)
    _local(tmp_path, "map-b", {"short": {"id": EN_ID}})  # local says map-b, registry says map-a
    problems = tidy.write_index()
    assert EN_ID in _row(tmp_path, "map-a") and EN_ID not in _row(tmp_path, "map-b")
    assert any(EN_ID in p and "registry kept" in p for p in problems)


def test_wrong_channel_records_are_reported_not_shown_as_verified(tmp_path, monkeypatch):
    # the same id in both channel registries
    _tree(tmp_path, monkeypatch, es={EN_ID: {"slug": "map-a", "item": "short", "title": "x", "uploaded": ""}})
    problems = tidy.write_index()
    assert "CONFLICT: in both channel registries" in _row(tmp_path, "map-a")
    assert any("wrong-channel" in p for p in problems)


def test_english_receipt_for_a_spanish_channel_video_is_a_wrong_channel_record(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)
    _local(tmp_path, "map-a", {"short": {"id": ES_ID}})
    problems = tidy.write_index()
    row = _row(tmp_path, "map-a")
    assert f"es short: {ES_ID}" in row and row.count(ES_ID) == 1  # shown once, as the Spanish channel's
    assert any(ES_ID in p and "wrong-channel" in p for p in problems)


def test_repeated_rebuilds_are_identical_and_never_drop_an_id_the_index_showed(tmp_path, monkeypatch):
    learn = _tree(tmp_path, monkeypatch)
    tidy.write_index()
    first = (tmp_path / "content" / "INDEX.md").read_text()
    tidy.write_index()
    assert (tmp_path / "content" / "INDEX.md").read_text() == first
    # a checkout whose registry lacks the record (stale branch, bad merge): the id stays, flagged, reported
    (learn / "uploads.json").write_text(json.dumps({}))
    problems = tidy.write_index()
    assert f"short: {EN_ID} (kept from the previous index; no receipt in this checkout)" in _row(tmp_path, "map-a")
    assert any(EN_ID in p and "previous index" in p for p in problems)


def test_rebuild_keeps_the_earliest_date(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch)
    idx = tmp_path / "content" / "INDEX.md"
    idx.write_text("| 2026-11-26 | map-b | Short | MAP-B | - |\n")  # earlier date from a full-history checkout
    tidy.write_index()
    assert _row(tmp_path, "map-b").startswith("| 2026-11-26 |")


def test_receipt_for_a_deleted_episode_file_is_still_listed(tmp_path, monkeypatch):
    _tree(tmp_path, monkeypatch, en={EN_ID: {"slug": "gone-ep", "item": "short", "title": "Gone",
                                              "uploaded": "2026-11-20T09:00:00"}})
    tidy.write_index()
    assert _row(tmp_path, "gone-ep") == f"| 2026-11-20 | gone-ep | receipt only | Gone | short: {EN_ID} |"


def test_cleaning_and_rebuilding_preserve_every_publishing_receipt(tmp_path, monkeypatch):
    learn = _tree(tmp_path, monkeypatch)
    receipt = _local(tmp_path, "map-a", {"short": {"id": EN_ID}})
    old = time.time() - 10 * 86400
    video = receipt.parent / "map-a-short.mp4"
    video.write_bytes(b"x")
    for f in (receipt, video):
        os.utime(f, (old, old))
    before = {p: p.read_bytes() for p in (learn / "uploads.json", learn / "uploads-es.json", receipt)}
    monkeypatch.setattr(tidy, "youtube_retention", lambda dry, gone: None)
    monkeypatch.setattr(tidy, "retire_stock", lambda dry, gone: None)
    tidy.clean(False)
    tidy.write_index()
    tidy.write_index()
    assert not video.exists()  # the old render is cleaned
    assert {p: p.read_bytes() for p in before} == before  # receipts untouched
