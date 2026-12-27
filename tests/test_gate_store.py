"""Dec 27 security review: a damaged approvals.json stops the gate (F4), verify never erases what another run recorded
(F8), an unreadable queue is a hold (F12), a fact date in the future is no check (F13), and the emergency stop covers
the upload run's title swap (F1). All with stubs: nothing here contacts YouTube."""
import datetime as dt
import json
import multiprocessing
import runpy
import sys

import pytest

from studio import approvals as ap
from studio import longform, safety, spend, wakeup

from tests.test_approvals import NOW, SLOT, _sched, _verify_world, evaluate, world  # noqa: F401
from tests.test_longform import NOW as LF_NOW
from tests.test_longform import SLOT as LF_SLOT
from tests.test_longform import world as long_world  # noqa: F401
from tests.test_spend import EN_ONLY, _gate
from tests.test_spend import NOW as SPEND_NOW

VID = "Zz0_testid1"
KEY = "a:short:youtube-en"
LATE = dt.datetime(2026, 11, 28, 8, 40, tzinfo=ap.ET)


def _damage(data):
    ap.STORE.write_text("<<<<<<< Updated upstream\n" + json.dumps(data) + "\n>>>>>>> Stashed changes\n")
    return ap.STORE.read_bytes()


# --- F4 ---

def test_f4_a_damaged_store_stops_the_gate_and_is_never_overwritten(world, monkeypatch):  # noqa: F811
    calls = _verify_world(world, monkeypatch, {}, lambda m, u: {"items": []})
    was = _damage({KEY: _sched(VID)})
    for act in (lambda: evaluate(world), lambda: ap.verify(now=LATE, fix=True),
                lambda: ap.set_state("a", "short", "youtube-en", "RENDERED"),
                lambda: ap.require("a", "short", "youtube-en", now=NOW), lambda: ap.reconcile("a", "short", "youtube-en")):
        with pytest.raises(ap.Blocked, match="unreadable: restore it from git"):
            act()
    assert ap.STORE.read_bytes() == was and calls == []
    ap.STORE.write_text("[]")                        # valid JSON, but not a record map
    with pytest.raises(ap.Blocked, match="unreadable"):
        ap.set_state("a", "short", "youtube-en", "RENDERED")
    ap.STORE.unlink()                                # no file yet = no records, as before
    assert evaluate(world)["state"] == "AUTO_APPROVED"


@pytest.mark.parametrize("argv", [["verify"], ["status"], ["evaluate", "EP"], ["reconcile", "EP"]])
def test_f4_the_commands_say_so_without_a_traceback(world, monkeypatch, argv):  # noqa: F811
    _damage({})
    monkeypatch.setattr(sys, "argv", ["approvals"] + [str(world["ep"]) if x == "EP" else x for x in argv])
    with pytest.raises(SystemExit) as e:
        ap.main()
    assert str(e.value).startswith("BLOCKED: approvals.json is unreadable")


def test_f4_long_videos_and_the_wake_up_say_so_too(long_world, monkeypatch, capsys):  # noqa: F811
    _damage({})
    monkeypatch.setattr(sys, "argv", ["longform", "check", str(long_world["ep"]), "--at", " ".join(LF_SLOT)])
    with pytest.raises(SystemExit) as e:
        longform.main()
    assert str(e.value).startswith("BLOCKED: approvals.json is unreadable")
    assert wakeup._verify(VID) is False and "BLOCKED: approvals.json is unreadable" in capsys.readouterr().out


@pytest.mark.filterwarnings("ignore:.*found in sys.modules")
def test_f4_the_real_command_catches_what_longform_raises(long_world, monkeypatch):  # noqa: F811
    """`python -m studio.approvals` is a second copy of the module with its own Blocked class, so the one longform raises
    got past it: the command must run the imported module."""
    _damage({})
    monkeypatch.setattr(sys, "argv", ["approvals", "evaluate", str(long_world["ep"]), "--item", "main", "--at", " ".join(LF_SLOT)])
    with pytest.raises(SystemExit, match="^BLOCKED: approvals.json is unreadable"):
        ap.main()
    monkeypatch.setattr(ap, "main", lambda: sys.exit("the imported module"))
    monkeypatch.setattr(sys, "argv", ["approvals", "--help"])  # harmless if the second copy ever runs again
    with pytest.raises(SystemExit, match="the imported module"):
        runpy.run_module("studio.approvals", run_name="__main__")


def test_f4_the_upload_run_stops_before_doing_anything(monkeypatch, tmp_path, capsys):
    calls, run = _gate(monkeypatch, tmp_path, set())
    was = _damage({})
    r = spend.upload(now=SPEND_NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert calls == [] and r["failed"] == "approvals.json" and r["uploaded"] == [] and ap.STORE.read_bytes() == was
    assert "unreadable: restore it from git" in capsys.readouterr().out


def test_f4_damage_during_the_upload_run_stops_it(monkeypatch, tmp_path):
    key = "tomorrow-en:short:youtube-en"
    failed = {key: {"slug": "tomorrow-en", "item": "short", "platform": "youtube-en", "state": "FAILED"}}
    calls, run = _gate(monkeypatch, tmp_path, set(), failed, lambda cmd: "reconcile" in cmd and bool(_damage(failed)))
    r = spend.upload(now=SPEND_NOW, run=run, clock=lambda: 0.0, items=[(EN_ONLY[0], True, False)])
    assert r["failed"] == "approvals.json" and not [c for c in calls if "--upload" in c]


# --- F8 ---

def test_f8_verify_keeps_an_upload_recorded_while_it_asked_youtube(world, monkeypatch):  # noqa: F811
    b = {"slug": "b", "item": "short", "platform": "youtube-en", "state": "UPLOADING", "publish": ["2026-11-29", "8:00 AM"]}

    def answer(method, url):                         # another run finishes b's upload during verify's call
        ap.set_state("b", "short", "youtube-en", "SCHEDULED", video_id="Zz0_testid2")
        return {"items": [{"id": VID, "status": {"privacyStatus": "public"}}]}
    _verify_world(world, monkeypatch, {KEY: _sched(VID), "b:short:youtube-en": b}, answer)
    assert ap.verify(now=LATE)[0].startswith("PUBLISHED")
    store = json.loads(ap.STORE.read_text())
    assert store[KEY]["state"] == "PUBLISHED" and store[KEY]["published_verified"]
    assert (store["b:short:youtube-en"]["state"], store["b:short:youtube-en"]["video_id"]) == ("SCHEDULED", "Zz0_testid2")


def test_f8_verify_leaves_a_record_that_changed_meanwhile(world, monkeypatch):  # noqa: F811
    changed = {KEY: _sched("Zz0_testid2")}           # the record now belongs to another video

    def answer(method, url):
        ap.STORE.write_text(json.dumps(changed))
        return {"items": [{"id": VID, "status": {"privacyStatus": "public"}}]}
    _verify_world(world, monkeypatch, {KEY: _sched(VID)}, answer)
    ap.verify(now=LATE)
    assert json.loads(ap.STORE.read_text()) == changed


def test_f8_damage_while_youtube_was_asked_keeps_the_report(world, monkeypatch):  # noqa: F811
    was = []

    def answer(method, url):
        was.append(_damage({KEY: _sched(VID)}))
        return {"items": [{"id": VID, "status": {"privacyStatus": "public"}}]}
    _verify_world(world, monkeypatch, {KEY: _sched(VID)}, answer)
    lines = ap.verify(now=LATE)
    assert lines[0].startswith("PUBLISHED") and "gate records not updated" in lines[-1]
    assert ap.STORE.read_bytes() == was[0]


def _writer(store, name):
    ap.STORE = store
    for i in range(15):
        ap.set_state(f"{name}{i}", "short", "youtube-en", "RENDERED")


def test_f8_two_writers_at_once_lose_nothing(world):  # noqa: F811
    ctx = multiprocessing.get_context("fork")
    ps = [ctx.Process(target=_writer, args=(ap.STORE, n)) for n in "xy"]
    [p.start() for p in ps]
    [p.join(30) for p in ps]
    assert [p.exitcode for p in ps] == [0, 0] and len(json.loads(ap.STORE.read_text())) == 30


# --- F12 ---

def test_f12_verify_never_publishes_with_an_unreadable_queue(world, monkeypatch):  # noqa: F811
    late = {"id": VID, "status": {"privacyStatus": "private", "uploadStatus": "processed",
                                  "publishAt": "2026-11-28T13:00:00Z"}}
    calls = _verify_world(world, monkeypatch, {KEY: _sched(VID)}, lambda m, u: {"items": [late]})
    ap.QUEUE.write_text("<<<<<<< Updated upstream\n" + json.dumps({"paused": ["gta6-x"]}))
    lines = ap.verify(now=LATE, fix=True)
    assert not [c for c in calls if c[0] == "PUT"], calls
    assert any("NOT PUBLIC" in x and "approved_queue.json unreadable: not recovering" in x for x in lines), lines


# --- F13 ---

def test_f13_a_fact_date_in_the_future_is_held(world):  # noqa: F811
    from studio import fallback
    for day, held in (("2026-11-27", False), ("2026-11-28", True), ("2027-11-27", True)):
        ap.FACTS.write_text(json.dumps({"gta6-x": {"date": day, "note": "ok"}}))
        # 11:30 PM in New York is already tomorrow in UTC: New York's date counts
        now = dt.datetime(2026, 11, 28, 4, 30, tzinfo=dt.timezone.utc)
        _, review, _ = ap.checks(world["ep"], "short", "youtube-en", SLOT, now)
        why = [x for x in review if "a date in the future" in x]
        assert bool(why) == held, (day, review)
        assert not held or fallback.FACT_STEP.search(why[0])   # the backup run re-reads the pages, as for a stale date


def test_f13_long_videos_too(long_world):  # noqa: F811
    for day, held in (("2026-12-08", False), ("2026-12-09", True)):
        ap.FACTS.write_text(json.dumps({"gta6-shops": {"date": day, "note": "ok"}}))
        _, review, _ = longform.checks(long_world["ep"], LF_SLOT, LF_NOW)
        assert any("a date in the future" in x for x in review) == held, (day, review)


# --- F1 (the upload run's part) ---

@pytest.mark.parametrize("stopped", [True, False])
def test_f1_no_title_swap_while_the_emergency_stop_is_on(monkeypatch, tmp_path, stopped):
    calls, run = _gate(monkeypatch, tmp_path, set())
    monkeypatch.setattr(safety, "STOP", tmp_path / "emergency-stop.json")
    safety.write_json(safety.STOP, {"stopped": stopped, "why": "test"})
    monkeypatch.setattr(spend.quota, "left_today", lambda *a: 9000)
    spend.upload(now=SPEND_NOW, run=run, clock=lambda: 0.0, items=[])
    assert any("studio.title_swap" in c for c in calls) != stopped


def test_f4_booking_and_calendar_stop_on_a_damaged_store(world):  # noqa: F811
    from studio import calcheck, schedule
    was = _damage({KEY: _sched(VID)})
    for act in (lambda: schedule.place("a", "en"), lambda: calcheck.check(queue={"items": []}), lambda: calcheck.live()):
        with pytest.raises(ap.Blocked, match="unreadable"):
            act()
    assert ap.STORE.read_bytes() == was
