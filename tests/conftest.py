"""Shared test isolation (Dec 8): no test writes to the live database/vice.db.

Before this, tests that ran the rights check without patching the path (test_charts, test_formats) appended rows such
as subject 'a' or 'media/somewhere-else/x.jpg' to the real rights_audit table on every run, so each release left
vice.db modified and the production audit log polluted (lesson L-tests-write-live-db). Every test now gets its own
database file; a test that needs a specific one still sets studio.vice.db.DB_PATH itself (its monkeypatch wins).
"""
import pytest


@pytest.fixture(autouse=True)
def _isolated_vice_db(tmp_path_factory, monkeypatch):
    from studio.vice import db
    monkeypatch.setattr(db, "DB_PATH", tmp_path_factory.mktemp("vicedb") / "vice.db")
    yield
