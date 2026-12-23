"""Dec 23 (upgrade scan round 2 TB-4): /vice report's pending-submission count reads every dated tracker row, not only
rows starting '| 2026' (studio/vice/report.py pending_rows). Synthetic tracker lines only."""
from studio.vice import report

HEAD = ["| Date | Campaign | Clip file | Posted on | Link | Posted at | Submitted at | Within 30 min? | Views | Earned |",
        "|---|---|---|---|---|---|---|---|---|---|"]


def _row(date, submitted=""):
    return f"| {date} | lacy-gta6 | clip | YouTube Shorts | https://example.invalid/x | 7:49 AM ET | {submitted} | | | |"


def test_rows_from_both_years_count():
    lines = HEAD + [_row("2026-12-30"), _row("2027-01-02")]
    assert len(report.pending_rows(lines)) == 2


def test_submitted_rows_headers_and_prose_do_not_count():
    lines = ["# Campaign clip tracker", "", "Submit every clip within 30 minutes."] + HEAD + [
        _row("2027-01-02", submitted="8:05 AM ET"),
        "| 2026 | short row |",                      # used to raise IndexError
        "|2027-01-03|x|y|z|w|v||||",               # no spaces around the cells: still a real, unsubmitted row
    ]
    got = report.pending_rows(lines)
    assert got == ["|2027-01-03|x|y|z|w|v||||"]


def test_matches_the_old_rule_for_2026_rows():
    lines = HEAD + [_row("2026-11-19"), _row("2026-11-20", submitted="9:00 AM ET")]
    old = [x for x in lines if x.startswith("| 2026") and x.split("|")[7].strip() == ""]
    assert report.pending_rows(lines) == old
