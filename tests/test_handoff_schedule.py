"""Dec 22 (audit OPS-3): the ops heartbeat's morning check must be scheduled after publish-run's deadline and early
enough before the first English slot to matter, in winter (EST) AND summer (EDT) time, with a second chance because
GitHub starts scheduled runs late or drops them under load. The expected jobs and their deadlines are not changed."""
import datetime as dt
import json
import re
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
NY = ZoneInfo("America/New_York")


def _crons(name):
    return re.findall(r'cron:\s*"([^"]+)"', (ROOT / ".github" / "workflows" / name).read_text())


def _hm(s):
    return dt.datetime.strptime(s, "%I:%M %p").time() if "M" in s else dt.datetime.strptime(s, "%H:%M").time()


class HeartbeatSchedule(unittest.TestCase):
    def test_morning_checks_land_between_the_deadline_and_the_first_slot(self):
        ops = json.loads((ROOT / "config" / "operators.json").read_text())
        deadline = _hm(next(j["by"] for j in ops["expected_jobs"] if j["job"] == "publish-run"))
        slot = min(_hm(s) for s in json.loads((ROOT / "config" / "channel.json").read_text())["auto_publish"]["slots"])
        for day in (dt.date(2027, 1, 15), dt.date(2027, 7, 15)):            # EST and EDT
            useful = []
            for c in _crons("ops-heartbeat.yml"):
                minute, hour = (int(x) for x in c.split()[:2])
                local = dt.datetime.combine(day, dt.time(hour, minute), tzinfo=dt.timezone.utc).astimezone(NY)
                lo = dt.datetime.combine(day, deadline, tzinfo=NY)
                hi = dt.datetime.combine(day, slot, tzinfo=NY) - dt.timedelta(minutes=45)
                if lo < local <= hi:
                    useful.append(c)
            self.assertGreaterEqual(len(useful), 2, (day, useful))          # two chances before the slot
        self.assertFalse([c for c in _crons("ops-heartbeat.yml") if c.split()[0] == "0"])  # top of the hour = most delayed

    def test_expected_jobs_unchanged(self):
        ops = json.loads((ROOT / "config" / "operators.json").read_text())
        self.assertEqual([(j["job"], j["by"]) for j in ops["expected_jobs"]],
                         [("nightly-prep", "04:30"), ("publish-run", "05:30"), ("es-director", "12:30"),
                          ("inventory", "17:30"), ("daily-report", "17:30")])  # Dec 27: full-autonomy-dec27


if __name__ == "__main__":
    unittest.main()
