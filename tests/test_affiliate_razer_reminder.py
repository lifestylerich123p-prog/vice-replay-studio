"""Dec 22 (audit WEB-4): the Razer activation gate closes once the contract check is more than 35 days old (Jan 5,
2027 for the Nov 30 check) and nothing said so beforehand. `studio.affiliate status` now reminds the owner in the
last 7 days, with the closing date. The 35-day rule and the contract data are unchanged. The gift finder's pointer
to "Razer link on our gear page" shows only while that link can show there. Synthetic configuration only."""
import copy
import datetime as dt
import re
from pathlib import Path

from studio import affiliate

CHECKED = dt.date(2026, 11, 30)
GOOD = {
    "name": "Razer", "enabled": True, "tracking_url": "https://example-track.test/abc", "link_domains": ["example-track.test"],
    "contract": {"status": "ACTIVE_CONTRACT_CONFIRMED", "effective": "2026-11-29", "last_checked": CHECKED.isoformat(),
                 "expires": None, "notices": []},
    "verification": {k: {"ok": True, "date": "2026-12-01"} for k in affiliate.RAZER_REQUIRED_CHECKS},
    "channels": ["website"], "links": {},
}


def remind(days, **change):
    info = copy.deepcopy(GOOD)
    info.update(change)
    return affiliate.razer_recheck_reminder(info, today=CHECKED + dt.timedelta(days=days))


def test_window_is_not_extended():
    assert affiliate.CONTRACT_MAX_AGE_DAYS == 35
    assert affiliate.razer_gate(GOOD, today=CHECKED + dt.timedelta(days=35))[0]
    assert not affiliate.razer_gate(GOOD, today=CHECKED + dt.timedelta(days=36))[0]


def test_reminder_only_in_the_last_week_before_the_gate_closes():
    assert remind(27) == ""
    for d in (28, 31, 35):
        msg = remind(d)
        assert "2027-01-05" in msg and "last_checked" in msg and f"{d} days ago" in msg, msg
    assert remind(36) == ""  # closed: the gate's own reason says so from here on
    assert remind(30, enabled=False) == ""


def test_status_prints_the_reminder(monkeypatch, capsys):
    monkeypatch.setattr(affiliate, "razer_recheck_reminder", lambda *a, **k: "Razer contract re-check due: X")
    affiliate.main(["status"])
    assert "REMINDER (needs owner): Razer contract re-check due: X" in capsys.readouterr().out


def test_gift_finder_pointer_follows_the_gate():
    import ast
    src = (Path(__file__).resolve().parent.parent / "tools" / "site_guides.py").read_text()  # never import it
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "giftfinder_html")
    body = ast.get_source_segment(src, fn)
    assert "razer_gate(" in body
    assert re.search(r'Razer link on our gear page.*?if razer_live else ""', body, re.S)
