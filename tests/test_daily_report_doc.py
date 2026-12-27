"""Dec 27 (lesson L-report-prompt-drift): the 1:05 PM report's checklist lives in docs/DAILY-REPORT.md, and it keeps the
steps that docs/AUTOMATION.md, docs/OPS-JOBS.md and the GitHub alerts rely on (they had silently gone from the task text)."""
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
NEEDED = ("studio.learn --mine", "studio.doctor", "studio.openslots", "issues?state=open", "studio.approvals verify", "studio.calcheck --live",
          "studio.sitecheck --live", "studio.site_stale", "guide-reread", "studio.affscan --live", "--queue --drain 4",
          "studio.affiliate status", "studio.linkhealth", "studio.guidelaunch --due", "studio.targets", "studio.howto status",
          "studio.watchreadout --save", "studio.expreadout --save", '"job": "daily-report"', "studio.release studio")


def test_the_report_keeps_every_step_others_rely_on():
    text = (DOCS / "DAILY-REPORT.md").read_text()
    assert [n for n in NEEDED if n not in text] == []


def test_the_schedule_register_points_at_it():
    row = next(l for l in (DOCS / "AUTOMATION.md").read_text().splitlines() if "owner report | daily 1:05 PM" in l)
    assert "docs/DAILY-REPORT.md" in row
