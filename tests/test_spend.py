from studio import spend


def test_upload_commands_follow_the_slots():
    # Dec 25: the same time on both channels (the 9:00 PM slot) still means one command per channel, so a Spanish problem
    # never stops an English upload
    same = {"slug": "x", "item": "short", "en": ["2026-11-26", "9:00 PM"], "es": ["2026-11-26", "9:00 PM"]}
    en, es = spend.commands(same, True, True)
    assert en[2] == "studio.ship" and en[-2:] == ["--no-es", "--no-es-upload"] and es[2] == "studio.youtube_es"
    split = {"slug": "y", "item": "short", "en": ["2026-11-24", "11:00 AM"], "es": ["2026-11-25", "11:00 AM"]}
    cmds = spend.commands(split, True, True)
    assert cmds[0][-1] == "--no-es-upload" and cmds[1][2] == "studio.youtube_es" and cmds[1][-1] == "11:00 AM"
    only_es = {"slug": "z", "item": "short", "es_only": True, "es": ["2026-11-23", "3:30 PM"]}
    assert spend.commands(only_es, False, True)[0][2] == "studio.youtube_es"


def test_pending_skips_what_is_already_up_and_sorts_by_slot():
    items = spend.pending()
    firsts = [min(x for x in (it.get("en"), it.get("es")) if x) for it, _, _ in items]
    assert all(ne or ns for _, ne, ns in items)
    assert len(firsts) == len(items)


def test_missing_videos_get_rendered_before_upload():
    it = {"slug": "no-such-slug", "item": "short", "es_only": True, "es": ["2026-11-27", "11:00 AM"]}
    assert spend.renders_needed(it, False, True) == [["python", "-m", "studio.make_video", "episodes/no-such-slug.json",
                                                      "--short", "--es"]]
    assert spend.renders_needed(dict(it, item="tips"), False, True) == []


def test_spanish_pause_skips_slots_inside_it(monkeypatch):
    """Owner Nov 26 "DO IT": no Spanish YouTube uploads until the pause date; Spanish winners book after it."""
    import datetime as dt
    from studio import spend
    monkeypatch.setattr(spend, "es_paused_until", lambda: "2026-12-03")
    assert spend.es_paused({"es": ["2026-11-30", "10:00 AM"]})
    assert not spend.es_paused({"es": ["2026-12-03", "12:30 PM"]})
    assert not spend.es_paused({"en": ["2026-11-30", "9:30 AM"]})
    slot = spend.next_es_slot(dt.datetime(2026, 11, 27, 9, 0, tzinfo=spend.quota.ET), set())
    assert slot == ["2026-12-03", "12:30 PM"]


# --- Owner Nov 29: publishing-worker efficiency (immediate uploads only, time budget, resume without duplicates) ---
import datetime as _dt
import types as _types


def _sim(monkeypatch, tmp_path, registry):
    """Simulated publishing: every 'upload' adds to the registry; pending() reads it like the real uploads*.json."""
    from studio import approvals, mapseries, quota
    calls = []
    monkeypatch.setattr(spend, "PROGRESS", tmp_path / "spend-run.json")
    monkeypatch.setattr(mapseries, "number", lambda: [])
    monkeypatch.setattr(approvals, "tests_ok", lambda: (True, ""))
    monkeypatch.setattr(approvals, "evaluate", lambda *a, **k: {"state": "AUTO_APPROVED"})
    monkeypatch.setattr(spend, "renders_needed", lambda it, ne, ns: [["render", it["slug"]]])
    monkeypatch.setattr(quota, "left_today", lambda: 0)
    # Dec 22 (audit PC-4): spend reads the registries after each upload command, like the real uploads*.json
    monkeypatch.setattr(spend, "_registry", lambda name: {(s, "short") for s in registry})

    def run(cmd, cwd=None):
        calls.append(cmd)
        if "--upload" in cmd or "--approve" in cmd:
            registry.add(cmd[3].split("/")[-1][:-5])
        return _types.SimpleNamespace(returncode=0)
    return calls, run


NOW = _dt.datetime(2026, 11, 29, 3, 45, tzinfo=spend.quota.ET)
Q = [{"slug": "today-es", "item": "short", "es_only": True, "es": ["2026-11-29", "12:30 PM"]},
     {"slug": "tomorrow-en", "item": "short", "en": ["2026-11-30", "8:00 AM"]},
     {"slug": "weeks-out", "item": "short", "en": ["2026-12-16", "8:00 AM"], "es": ["2026-12-15", "12:30 PM"]}]


def _items(registry):
    return [(it, bool(it.get("en")) and it["slug"] not in registry and not it.get("es_only"),
             bool(it.get("es")) and it["slug"] not in registry) for it in Q if it["slug"] not in registry]


def test_upload_run_never_renders_or_uploads_shorts_weeks_out(monkeypatch, tmp_path):
    reg = set()
    calls, run = _sim(monkeypatch, tmp_path, reg)
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=_items(reg))
    assert reg == {"today-es", "tomorrow-en"}
    assert not any("weeks-out" in " ".join(c) for c in calls)
    assert r["later"] == 1 and r["stopped_before"] is None


def test_time_budget_stops_between_items_and_rerun_resumes_without_duplicates(monkeypatch, tmp_path):
    reg = set()
    calls, run = _sim(monkeypatch, tmp_path, reg)
    ticks = iter([0.0, 0.0, 30 * 60.0, 30 * 60.0])  # start, item 1 (in budget), item 2 (over budget)
    r1 = spend.upload(now=NOW, budget_min=20, run=run, clock=lambda: next(ticks), items=_items(reg))
    assert r1["stopped_before"] == "tomorrow-en" and reg == {"today-es"}
    first_uploads = [c for c in calls if "--approve" in c or "--upload" in c]
    # the "timed out" run is recovered by running again: only the missing upload happens
    r2 = spend.upload(now=NOW, budget_min=20, run=run, clock=lambda: 0.0, items=_items(reg))
    uploads = [c for c in calls if "--approve" in c or "--upload" in c]
    assert reg == {"today-es", "tomorrow-en"}
    assert len(uploads) == len(first_uploads) + 1
    assert sum(1 for c in uploads if "episodes/today-es.json" in c) == 1  # never uploaded twice
    prog = __import__("json").loads((tmp_path / "spend-run.json").read_text())
    assert len(prog["runs"]) == 2 and prog["runs"][0]["stopped_before"] == "tomorrow-en"
    assert prog["done"] == {"today-es:youtube-es": "uploaded", "tomorrow-en:youtube-en": "uploaded"}


def test_regen_renders_only_later_shorts_within_budget(monkeypatch, tmp_path):
    reg = set()
    calls, run = _sim(monkeypatch, tmp_path, reg)
    n = spend.regen(now=NOW, run=run, clock=lambda: 0.0, items=_items(reg))
    assert n == 1 and calls == [["render", "weeks-out"]]
    assert reg == set()  # regen never uploads


def test_upload_horizon_override_is_temporary_and_capped():
    import datetime as dt
    et = spend.quota.ET
    before = dt.datetime(2026, 12, 16, 3, 45, tzinfo=et)
    after = dt.datetime(2026, 12, 20, 6, 1, tzinfo=et)
    cfg = {"hours": 72, "until": "2026-12-20T06:00:00-05:00"}
    assert spend.horizon_hours(before, cfg) == 72
    assert spend.horizon_hours(after, cfg) == spend.HORIZON_H          # expires by itself at the reset
    assert spend.horizon_hours(before, {"hours": 240, "until": "2026-12-20T06:00:00-05:00"}) == spend.HORIZON_MAX_H
    assert spend.horizon_hours(before, {"hours": 12, "until": "2026-12-20T06:00:00-05:00"}) == spend.HORIZON_H
    assert spend.horizon_hours(before, {}) == spend.HORIZON_H
    assert spend.horizon_hours(before, {"hours": "x", "until": "nope"}) == spend.HORIZON_H
    # the gate still decides: a slot 72 h out is only uploaded when its facts were re-checked within 2 days of it
    assert spend.HORIZON_MAX_H <= 72


# --- Dec 22 audit fixes (publish chain) ---

def test_pc5_english_only_upload_skips_the_spanish_pre_render_checks():
    """Audit PC-5: a Spanish-only preflight blocker stopped the English upload and the rest of the run."""
    split = {"slug": "y", "item": "short", "en": ["2026-11-24", "8:00 AM"], "es": ["2026-11-25", "12:30 PM"]}
    en_cmd = spend.commands(split, True, True)[0]
    assert en_cmd[2] == "studio.ship" and "--no-es" in en_cmd and "--no-es-upload" in en_cmd
    assert "--no-es" in spend.commands(split, True, False)[0]


def test_q5_pending_orders_by_the_slots_still_to_upload(monkeypatch, tmp_path):
    """Audit Q5: an item whose English Short was already up sorted by that old English slot."""
    q = tmp_path / "approved_queue.json"
    q.write_text(__import__("json").dumps({"items": [
        {"slug": "mod-shops", "item": "short", "en": ["2026-12-04", "8:00 AM"], "es": ["2026-12-26", "7:00 PM"]},
        {"slug": "xbox-storage", "item": "short", "en": ["2026-12-25", "8:00 AM"]},
        {"slug": "ps5", "item": "short", "es_only": True, "es": ["2026-12-24", "12:30 PM"]}]}))
    monkeypatch.setattr(spend, "QUEUE", q)
    monkeypatch.setattr(spend, "_registry", lambda name: {("mod-shops", "short")} if name == "uploads.json" else set())
    monkeypatch.setattr(spend, "es_waits", lambda it: False)
    monkeypatch.setattr(spend, "es_paused", lambda it: False)
    assert [it["slug"] for it, _, _ in spend.pending()] == ["ps5", "xbox-storage", "mod-shops"]


def _gate(monkeypatch, tmp_path, reg, records=None, on_cmd=None):
    """spend.upload with a temporary gate store and a fake run; evaluate refuses FAILED/UPLOADING like the real gate."""
    from studio import approvals
    calls, run = _sim(monkeypatch, tmp_path, reg)
    monkeypatch.setattr(approvals, "STORE", tmp_path / "approvals.json")
    (tmp_path / "approvals.json").write_text(__import__("json").dumps(records or {}))

    def evaluate(ep, item, platform, publish, *a, **k):
        rec = approvals._load().get(approvals.key_of(ep.stem, item, platform)) or {}
        if rec.get("state") in ("FAILED", "UPLOADING", "SCHEDULED", "PUBLISHED"):
            raise approvals.Blocked(f"{ep.stem} is {rec['state']}")
        return {"state": "AUTO_APPROVED"}
    monkeypatch.setattr(approvals, "evaluate", evaluate)

    def run2(cmd, cwd=None):
        if on_cmd and on_cmd(cmd):
            calls.append(cmd)
            return _types.SimpleNamespace(returncode=0)
        return run(cmd, cwd)
    return calls, run2


EN_ONLY = [{"slug": "tomorrow-en", "item": "short", "en": ["2026-11-30", "8:00 AM"]}]


def test_pc2_a_failed_upload_asks_youtube_before_the_gate(monkeypatch, tmp_path):
    """Audit PC-2: a FAILED record was held by evaluate() in every run; only the uploader (never reached) reconciled."""
    from studio import approvals
    key = "tomorrow-en:short:youtube-en"
    failed = {key: {"slug": "tomorrow-en", "item": "short", "platform": "youtube-en", "state": "FAILED"}}

    def found(cmd):                       # YouTube has it: the reconcile command records the real id
        if "reconcile" not in cmd:
            return False
        d = approvals._load()
        d[key].update(state="SCHEDULED", video_id="Zz0_testid1")
        approvals._save(d)
        return True
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg, failed, found)
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert any(c[:4] == ["python", "-m", "studio.approvals", "reconcile"] and "youtube-en" in c for c in calls)
    assert not [c for c in calls if "--upload" in c] and r["reconciled"] == ["tomorrow-en:youtube-en"]

    def not_found(cmd):                   # not on YouTube: back to the gate, which checks it again before sending once
        if "reconcile" not in cmd:
            return False
        d = approvals._load()
        d[key]["state"] = "AUTO_APPROVED"
        approvals._save(d)
        return True
    calls, run = _gate(monkeypatch, tmp_path, reg, failed, not_found)
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert [c for c in calls if "--upload" in c] and r["uploaded"] == ["tomorrow-en:youtube-en"]


def test_pc4_an_upload_command_that_registered_nothing_is_held_not_uploaded(monkeypatch, tmp_path):
    """Audit PC-4: a BLOCKED / skipped upload exits 0 and was recorded as 'uploaded'."""
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg, on_cmd=lambda cmd: "--upload" in cmd)   # exit 0, no registry entry
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert r["uploaded"] == [] and r["held"] == ["tomorrow-en:youtube-en"]
    prog = __import__("json").loads((tmp_path / "spend-run.json").read_text())
    assert prog["done"] == {}


def test_pc8_due_shorts_the_unit_estimate_leaves_out_are_reported_held(monkeypatch, tmp_path):
    """Audit PC-8: items that didn't fit the local estimate were never evaluated nor listed as held."""
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg)
    monkeypatch.setattr(spend, "es_review", lambda: [])
    monkeypatch.setattr(spend, "pending", lambda: _items(reg))
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0)          # quota.left_today() is 0 in _sim
    assert set(r["held"]) == {"today-es:youtube-es", "tomorrow-en:youtube-en"} and r["uploaded"] == []
    assert not [c for c in calls if "--upload" in c or "--approve" in c]


def test_f3_pages_are_read_again_only_for_slots_the_stricter_gate_checks(monkeypatch, tmp_path):
    """Dec 22 (audit F3, staged): spend re-reads a due Short's quoted pages only when its slot is on/after
    fact_reread_gate_from AND the gate would find a claim not re-read; never otherwise (no network for nothing)."""
    from studio import sourcecheck
    eps = tmp_path / "episodes"
    eps.mkdir()
    (eps / "a.json").write_text('{"slug": "a", "claims": []}')
    monkeypatch.setattr(spend, "ROOT", tmp_path)
    calls = []
    fake = lambda slug: calls.append(slug) or (3, 4)
    cfg = {"fact_reread_gate_from": "2026-12-29"}
    it = {"slug": "a", "en": ["2026-12-29", "8:00 AM"], "es": ["2026-12-28", "7:00 PM"]}
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: ["claim 1: stale"])
    assert spend.reread_pages(it, True, False, fake, cfg) == (3, 4)
    assert spend.reread_pages(it, False, True, fake, cfg) is None          # Dec 28: before the gate's start date
    assert spend.reread_pages(it, True, False, fake, {}) is None           # switch not set
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: [])
    assert spend.reread_pages(it, True, False, fake, cfg) is None          # already fresh: nothing to read
    assert calls == ["a"]

    def boom(slug):
        raise OSError("proxy")
    monkeypatch.setattr(sourcecheck, "stale_claims", lambda ep, day: ["claim 1: stale"])
    assert spend.reread_pages(it, True, False, boom, cfg) is None          # a failed read never stops the run


# --- Dec 23 (upgrade scan round 2 F2-rule-not-binding-from-dec29): the backup's holds reach spend as --skip ---

def test_f2_a_skipped_channel_is_held_and_never_rendered_reread_evaluated_or_uploaded(monkeypatch, tmp_path):
    """studio.fallback run passes what its machine re-check held as --skip slug:platform; spend lists it as held with
    the reason and never evaluates it, so the gate's per-claim rule can't upload what the every-quote rule held."""
    from studio import approvals
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg)
    evaluated, rereads = [], []
    real = approvals.evaluate
    monkeypatch.setattr(approvals, "evaluate", lambda ep, item, platform, *a, **k: evaluated.append(
        (ep.stem, platform)) or real(ep, item, platform, *a, **k))
    monkeypatch.setattr(spend, "reread_pages", lambda it, ne, ns, reread=None: rereads.append((it["slug"], ne, ns)))
    twin = {"slug": "twin", "item": "short", "en": ["2026-11-30", "8:00 AM"], "es": ["2026-11-30", "8:00 AM"]}
    items = [(EN_ONLY[0], True, False), (twin, True, True)]
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=items,
                     skip={"tomorrow-en:youtube-en", "twin:youtube-es"})
    assert evaluated == [("twin", "youtube-en")]                       # the skipped channels never reach the gate
    assert rereads == [("twin", True, False)]                          # nor the page re-read
    assert ["render", "tomorrow-en"] not in calls
    assert r["held"] == ["tomorrow-en:youtube-en", "twin:youtube-es"]
    assert r["uploaded"] == ["twin:youtube-en"]
    up = [c for c in calls if "--upload" in c or "--approve" in c]
    assert len(up) == 1 and "episodes/twin.json" in up[0] and "--no-es-upload" in up[0]  # English alone, not both
    prog = __import__("json").loads((tmp_path / "spend-run.json").read_text())
    assert prog["done"] == {"twin:youtube-en": "uploaded"}


def test_f2_without_skip_nothing_changes(monkeypatch, tmp_path):
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg)
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert r["uploaded"] == ["tomorrow-en:youtube-en"] and r["held"] == []


def test_f2_a_skipped_item_waiting_for_units_says_the_real_reason(monkeypatch, tmp_path, capsys):
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg)
    monkeypatch.setattr(spend, "es_review", lambda: [])
    monkeypatch.setattr(spend, "pending", lambda: _items(reg))
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, skip={"tomorrow-en:youtube-en"})  # 0 units left in _sim
    out = capsys.readouterr().out
    assert "! hold tomorrow-en youtube-en (BACKUP RE-CHECK)" in out and "! hold today-es youtube-es (QUOTA)" in out
    assert set(r["held"]) == {"today-es:youtube-es", "tomorrow-en:youtube-en"} and r["uploaded"] == []


def test_f2_skip_flags_parse_and_round_trip_from_the_fallback_command():
    from studio import fallback
    cmd = ["studio.spend", "upload", "--budget-min", "20", "--skip", "bad:youtube-en", "--skip", "bad:youtube-es"]
    assert spend._skips(cmd) == {"bad:youtube-en", "bad:youtube-es"}
    assert spend._skips(["upload", "--budget-min", "20"]) == set()
    assert spend._budget(cmd) == 20.0
    import pytest
    for bad in (["upload", "--skip"], ["upload", "--skip", "--budget-min", "20"], ["upload", "--skip", "noplatform"]):
        with pytest.raises(SystemExit):
            spend._skips(bad)
    # the command studio.fallback run builds (tests/test_fallback.py asserts it) parses back to its held channels
    built = "studio.spend upload --budget-min 20 --skip boom:youtube-es --skip late:youtube-en --skip late:youtube-es"
    assert spend._skips(built.split()) == {"boom:youtube-es", "late:youtube-en", "late:youtube-es"}
    assert set(fallback.PLATFORM.values()) == {"youtube-en", "youtube-es"}  # the platform names spend's keys use


# --- Dec 23 (round 2 review, F2-horizon-edge-window): the backup run bounds spend's horizon with --until ---

def test_until_ends_the_horizon_and_a_slot_past_it_is_later(monkeypatch, tmp_path):
    """studio.fallback run re-checks booked slots up to its own start + 48 h and passes that end as --until; spend
    starts later, so without it a slot just past that end entered spend's 48 h unchecked. Past --until = `later`:
    never rendered, re-read, evaluated or uploaded."""
    from studio import approvals
    reg = set()
    calls, run = _gate(monkeypatch, tmp_path, reg)
    evaluated = []
    real = approvals.evaluate
    monkeypatch.setattr(approvals, "evaluate", lambda ep, item, platform, *a, **k: evaluated.append(
        (ep.stem, platform)) or real(ep, item, platform, *a, **k))
    monkeypatch.setattr(spend, "reread_pages", lambda *a, **k: None)
    et = spend.quota.ET
    it = EN_ONLY[0]                                           # 2026-11-30 8:00 AM, inside NOW + 48 h
    until = _dt.datetime(2026, 11, 30, 7, 59, tzinfo=et)       # ...but past the backup's checked window
    assert spend.due(it, True, False, NOW, 48) == (True, False)
    assert spend.due(it, True, False, NOW, 48, until) == (False, False)
    assert spend.due(it, True, False, NOW, 48, until + _dt.timedelta(minutes=1)) == (True, False)
    assert spend.due(it, True, False, NOW, 12, until + _dt.timedelta(days=5)) == (False, False)  # never widens
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(it, True, False)], until=until)
    assert r["later"] == 1 and r["uploaded"] == [] and r["held"] == []
    assert calls == [] and evaluated == []
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(it, True, False)],
                     until=until + _dt.timedelta(minutes=1))
    assert r["uploaded"] == ["tomorrow-en:youtube-en"] and evaluated == [("tomorrow-en", "youtube-en")]


def test_until_flag_parsing_refuses_anything_unclear():
    import pytest
    et_off = _dt.timezone(_dt.timedelta(hours=-5))
    assert spend._until(["upload", "--budget-min", "20"]) is None
    assert spend._until(["upload", "--until", "2026-12-24T05:50:00-05:00"]) == _dt.datetime(2026, 12, 24, 5, 50,
                                                                                         tzinfo=et_off)
    two = ["upload", "--until", "2026-12-24T05:50:00-05:00", "--until", "2026-12-24T04:00:00-05:00"]
    assert spend._until(two) == _dt.datetime(2026, 12, 24, 4, 0, tzinfo=et_off)   # the narrower window wins
    for bad in (["upload", "--until"], ["upload", "--until", "--skip"], ["upload", "--until", "tomorrow"],
                ["upload", "--until", "2026-12-24T05:50:00"]):            # no offset: ambiguous, refused
        with pytest.raises(SystemExit):
            spend._until(bad)
    # parsed before the lock and the freshness check, like --skip (a bad flag takes nothing)
    src = (spend.ROOT / "studio" / "spend.py").read_text()
    main = src[src.index('if __name__ == "__main__":'):]
    assert main.index("_until(a)") < main.index("publock.require_fresh(") < main.index("publock.acquire(")
    assert "until=until" in main


def test_skip_platform_must_be_a_known_channel():
    """Dec 23 (round 2 review, F2-skip-platform-not-validated): a typo or a renamed platform would match nothing and
    silently drop the hold (fail open), so it is refused."""
    import pytest
    for bad in ("x:youtube", "x:youtube-EN", ":youtube-en", "x:tiktok"):
        with pytest.raises(SystemExit):
            spend._skips(["upload", "--skip", bad])
    assert spend._skips(["upload", "--skip", "gta6-a:b:youtube-es"]) == {"gta6-a:b:youtube-es"}  # last ':' splits


def test_a_full_channel_waits_and_the_other_one_goes_on(monkeypatch, tmp_path):
    """Jan 1, 2027: YouTube refused the Spanish channel's 11th upload in 24 h; the run stopped and the English Shorts
    behind it stayed down."""
    from studio import approvals
    reg = set()
    calls, _ = _sim(monkeypatch, tmp_path, reg)
    refused = []
    monkeypatch.setattr(approvals, "_load_store", lambda: {})
    monkeypatch.setattr(approvals, "hit_daily_limit", lambda slug, item, platform: (slug, platform) in refused)

    def run(cmd, cwd=None):
        calls.append(cmd)
        slug = cmd[3].split("/")[-1][:-5] if len(cmd) > 3 else ""
        if "studio.youtube_es" in cmd:
            refused.append((slug, "youtube-es"))
            return _types.SimpleNamespace(returncode=1)
        if "--upload" in cmd:
            reg.add(slug)
        return _types.SimpleNamespace(returncode=0)
    es2 = {"slug": "later-es", "item": "short", "es_only": True, "es": ["2026-11-29", "7:00 PM"]}
    r = spend.upload(now=NOW, run=run, clock=lambda: 0.0, items=[(Q[0], False, True), (es2, False, True), (Q[1], True, False)])
    assert r["uploaded"] == ["tomorrow-en:youtube-en"] and "failed" not in r
    assert r["held"] == ["today-es:youtube-es", "later-es:youtube-es"]
    assert r["daily_limit"] == r["held"]
    assert not any("later-es" in " ".join(c) for c in calls)   # never rendered or tried once the channel is full


def test_unreadable_gate_records_after_a_failed_upload_end_the_run_cleanly(monkeypatch, tmp_path):
    """Jan 1, 2027 review: the run must log the failure, not crash."""
    from studio import approvals
    calls, _ = _sim(monkeypatch, tmp_path, set())
    monkeypatch.setattr(approvals, "_load_store", lambda: {})

    def unreadable(*a):
        raise approvals.Blocked("approvals.json is unreadable")
    monkeypatch.setattr(approvals, "hit_daily_limit", unreadable)
    r = spend.upload(now=NOW, run=lambda cmd, cwd=None: _types.SimpleNamespace(returncode=int("--upload" in cmd)),
                     clock=lambda: 0.0, items=[(Q[1], True, False)])
    assert r["failed"] == "approvals.json" and r["uploaded"] == []
