"""Clock shifter for test runs (Dec 23, upgrade scan round 2 TB-3): runs the suite as if it were a later day, so a time
bomb (a fixed date in a test, a window over live data) shows up weeks before the day it fires. Stdlib only.

    FAKE_NOW=2027-02-01T09:00:00-05:00 PYTHONPATH="$PWD/tools/clockshift" python -m pytest tests -q

Does NOTHING unless FAKE_NOW is set. With it, datetime.datetime.now/today/utcnow, datetime.date.today and
time.time/time_ns/localtime/gmtime/strftime/ctime read FAKE_NOW plus the time since this process started (the clock
keeps ticking, so timeouts still work; time.monotonic/perf_counter are untouched). Python loads this file at startup
because it is named sitecustomize.py and its folder is on PYTHONPATH (use an absolute path: a test that starts a
subprocess in another folder keeps the shim). The next sitecustomize on sys.path (e.g. the system one) still runs
first. Known limits: file mtimes are not shifted (a file written now looks FAKE_NOW - now old), and every child Python
process restarts its clock at FAKE_NOW. Dec 23 (round 2 review, TB-3d): clocks outside Python stay real (git commit
and author times, SQLite datetime('now') / CURRENT_TIMESTAMP, ffmpeg, node / Playwright), and a child Python started
with a scrubbed environment (no FAKE_NOW, or no PYTHONPATH to this folder) runs at real time; so any comparison across
processes or tools mixes the shifted and the real clock. CI: the pytest-clockshift jobs (+10 and +40 days) in
.github/workflows/tests.yml.
"""
import os as _os
import sys as _sys

_HERE = _os.path.dirname(_os.path.realpath(__file__))
CLOCKSHIFT_DELTA = None   # seconds added to the real clock; None = not shifted (the probe test reads this)


def _chain():
    """Run the next sitecustomize on sys.path (this folder excluded), so a system one keeps working."""
    import importlib.machinery
    import importlib.util
    path = [p for p in _sys.path if _os.path.realpath(p or ".") != _HERE]
    spec = importlib.machinery.PathFinder.find_spec("sitecustomize", path)
    if spec is None or spec.loader is None:
        return
    mod = importlib.util.module_from_spec(spec)
    _sys.modules["_clockshift_chained_sitecustomize"] = mod
    spec.loader.exec_module(mod)


try:
    _chain()
except Exception as _e:  # noqa: BLE001 - as site.py does for its own sitecustomize: say so, keep starting
    print(f"clockshift: the chained sitecustomize failed: {type(_e).__name__}: {_e}", file=_sys.stderr)

_target = _os.environ.get("FAKE_NOW")
if _target:
    import datetime as _dt
    import time as _time

    real_datetime = _dt.datetime
    real_date = _dt.date
    _real_time = _time.time
    _real_time_ns = _time.time_ns
    _real_localtime = _time.localtime
    _real_gmtime = _time.gmtime
    _real_strftime = _time.strftime
    _real_ctime = _time.ctime
    # a bad FAKE_NOW raises here: site.py prints "Error in sitecustomize" and the clock stays real (the CI job's check
    # step then fails, so the run never passes unshifted)
    _delta = real_datetime.fromisoformat(_target).timestamp() - _real_time()
    CLOCKSHIFT_DELTA = _delta

    def _fake_time():
        return _real_time() + _delta

    def _fake_time_ns():
        return _real_time_ns() + int(_delta * 1_000_000_000)

    def _fake_localtime(secs=None):
        return _real_localtime(_fake_time() if secs is None else secs)

    def _fake_gmtime(secs=None):
        return _real_gmtime(_fake_time() if secs is None else secs)

    def _fake_strftime(fmt, t=None):
        return _real_strftime(fmt, _fake_localtime() if t is None else t)

    def _fake_ctime(secs=None):
        return _real_ctime(_fake_time() if secs is None else secs)

    class _DateMeta(type):
        def __instancecheck__(cls, obj):
            return isinstance(obj, real_date)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, real_date)

    class _DatetimeMeta(_DateMeta):
        def __instancecheck__(cls, obj):
            return isinstance(obj, real_datetime)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, real_datetime)

    class FakeDate(real_date, metaclass=_DateMeta):
        @classmethod
        def today(cls):
            d = real_datetime.fromtimestamp(_fake_time()).date()
            return real_date(d.year, d.month, d.day)

    class FakeDatetime(real_datetime, FakeDate, metaclass=_DatetimeMeta):
        @classmethod
        def now(cls, tz=None):
            return real_datetime.fromtimestamp(_fake_time(), tz)

        @classmethod
        def today(cls):
            return real_datetime.fromtimestamp(_fake_time())

        @classmethod
        def utcnow(cls):
            return real_datetime.fromtimestamp(_fake_time(), _dt.timezone.utc).replace(tzinfo=None)

    FakeDate.__name__ = FakeDate.__qualname__ = "date"
    FakeDatetime.__name__ = FakeDatetime.__qualname__ = "datetime"
    FakeDate.__module__ = FakeDatetime.__module__ = "datetime"
    _dt.date = FakeDate
    _dt.datetime = FakeDatetime
    _time.time = _fake_time
    _time.time_ns = _fake_time_ns
    _time.localtime = _fake_localtime
    _time.gmtime = _fake_gmtime
    _time.strftime = _fake_strftime
    _time.ctime = _fake_ctime
