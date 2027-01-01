import datetime as dt
import sqlite3

from studio import tidy


def test_youtube_retention_deletes_only_old_other_channel_data(tmp_path, monkeypatch):
    monkeypatch.setattr(tidy, "ROOT", tmp_path)
    learn = tmp_path / "content" / "learn"
    learn.mkdir(parents=True)
    (learn / "market-2026-10-01.md").write_text("old")
    (learn / "market-es-2026-11-20.md").write_text("new")
    (learn / "lessons.md").write_text("ours")
    comp = tmp_path / "research" / "competitors"
    comp.mkdir(parents=True)
    (comp / "competitors-2026-10-10.json").write_text("{}")
    (tmp_path / "database").mkdir()
    con = sqlite3.connect(tmp_path / "database" / "vice.db")
    con.execute("CREATE TABLE competitor_videos (video_id TEXT, fetched_at TEXT)")
    con.execute("CREATE TABLE metric_snapshots (video_id TEXT, taken_at TEXT)")
    con.executemany("INSERT INTO competitor_videos VALUES (?, ?)", [("a", "2026-10-01T00:00:00Z"), ("b", "2026-11-20T00:00:00Z")])
    con.execute("INSERT INTO metric_snapshots VALUES ('ours', '2026-09-01T00:00:00Z')")
    con.commit()
    con.close()
    gone = []
    tidy.youtube_retention(False, gone, today=dt.date(2026, 11, 23))
    assert not (learn / "market-2026-10-01.md").exists()
    assert (learn / "market-es-2026-11-20.md").exists() and (learn / "lessons.md").exists()
    assert not (comp / "competitors-2026-10-10.json").exists()
    con = sqlite3.connect(tmp_path / "database" / "vice.db")
    assert [r[0] for r in con.execute("SELECT video_id FROM competitor_videos")] == ["b"]
    assert con.execute("SELECT COUNT(*) FROM metric_snapshots").fetchone()[0] == 1  # our own numbers stay


def test_a_folder_another_render_just_made_is_kept(tmp_path, monkeypatch):
    """Dec 25: two renders side by side; the first one's cleanup removed the second one's new, still empty work folder."""
    import os
    import time
    monkeypatch.setattr(tidy, "ROOT", tmp_path)
    for name in ("queued_files", "youtube_retention", "retire_stock"):
        monkeypatch.setattr(tidy, name, lambda *a, **k: set())
    (tmp_path / "content" / "learn").mkdir(parents=True)
    new, old = tmp_path / "output" / "b" / "work_b-short", tmp_path / "output" / "a" / "work_a-short"
    new.mkdir(parents=True)
    old.mkdir(parents=True)
    now = time.time()  # both times from the test's own clock: GitHub also runs the tests with the date moved forward
    hours_ago = now - 3 * 3600
    os.utime(new, (now, now))
    os.utime(old, (hours_ago, hours_ago))
    tidy.clean(False)
    assert new.is_dir() and not old.exists()


def test_a_video_still_waiting_for_its_slot_is_kept(tmp_path, monkeypatch):
    """Jan 1: the English upload's cleanup deleted the Spanish render (3 days old) one step before its own upload."""
    import json
    import os
    import time
    monkeypatch.setattr(tidy, "ROOT", tmp_path)
    for name in ("queued_files", "youtube_retention", "retire_stock"):
        monkeypatch.setattr(tidy, name, lambda *a, **k: set())
    learn = tmp_path / "content" / "learn"
    learn.mkdir(parents=True)
    today = dt.datetime.now(tidy.ET).date()
    day = lambda n: [(today + dt.timedelta(days=n)).isoformat(), "9:00 PM"]
    (learn / "approved_queue.json").write_text(json.dumps({"items": [
        {"slug": "both-today", "item": "short", "en": day(0), "es": day(0)},
        {"slug": "es-later", "item": "short", "en": day(-3), "es": day(4)},
        {"slug": "done", "item": "short", "en": day(-4), "es": day(-3)},
        {"slug": "no-slot", "item": "short"}]}))
    files = {}
    for slug in ("both-today", "es-later", "done", "no-slot", "not-booked"):
        d = tmp_path / "output" / slug
        d.mkdir(parents=True)
        (d / "uploaded.json").write_text("{}")
        files[slug] = d / f"{slug}-short-es.mp4"
        files[slug].write_bytes(b"x")
        old = time.time() - 3 * 86400
        os.utime(files[slug], (old, old))
    tidy.clean(False)
    assert {s for s, f in files.items() if f.exists()} == {"both-today", "es-later"}


def test_a_queue_that_cannot_be_read_deletes_no_video(tmp_path, monkeypatch):
    monkeypatch.setattr(tidy, "ROOT", tmp_path)
    learn = tmp_path / "content" / "learn"
    learn.mkdir(parents=True)
    (learn / "approved_queue.json").write_text("{broken")
    assert tidy.booked_slugs() is None
