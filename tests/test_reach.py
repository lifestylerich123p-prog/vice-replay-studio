"""studio.reach (Dec 23): YouTube Reporting API reach reports, offline with a fake HTTP layer.

Covers: job dedupe (never a second reach job, other jobs untouched), the Spanish token guard, pagination, CSV ->
compact rows, 'not available yet' (never 0), report-id dedupe + createdAfter, the download-host guard, scrubbing.
"""
import gzip
import io
import json
import re
import urllib.error
import urllib.parse

import pytest

from studio import reach

TOKEN = "test-access-key"  # not a real token shape: the repo guard flags ya29.<20+ chars>


class FakeResp:
    def __init__(self, body):
        self.body = body if isinstance(body, bytes) else json.dumps(body).encode()

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeYouTube:
    """Routes Reporting API requests to canned answers and records every call (method, url, headers, body)."""

    def __init__(self, types=(), jobs=(), report_pages=(), media=None, errors=None):
        self.types, self.jobs = list(types), list(jobs)
        self.report_pages = list(report_pages)  # list of pages; each page = list of report dicts
        self.media = media or {}
        self.errors = errors or {}
        self.calls = []

    def __call__(self, request, timeout=60):
        url = request.full_url
        u = urllib.parse.urlparse(url)
        q = urllib.parse.parse_qs(u.query)
        self.calls.append({"method": request.get_method(), "url": url, "path": u.path, "query": q,
                           "headers": dict(request.header_items()),
                           "body": json.loads(request.data) if request.data else None})
        for frag, (code, body) in self.errors.items():
            if frag in url:
                raise urllib.error.HTTPError(url, code, "err", {}, io.BytesIO(body.encode()))
        if u.path == "/v1/reportTypes":
            return FakeResp(self._page(self.types, "reportTypes", q))
        if u.path == "/v1/jobs" and request.get_method() == "GET":
            return FakeResp(self._page(self.jobs, "jobs", q))
        if u.path == "/v1/jobs" and request.get_method() == "POST":
            body = json.loads(request.data)
            job = {"id": f"job-{len(self.jobs) + 1}", "reportTypeId": body["reportTypeId"], "name": body["name"],
                   "createTime": "2026-12-23T15:00:00.123456789Z"}
            self.jobs.append(job)
            return FakeResp(job)
        if u.path.endswith("/reports"):
            i = int(q.get("pageToken", ["0"])[0])
            page = self.report_pages[i] if i < len(self.report_pages) else []
            out = {"reports": page}
            if i + 1 < len(self.report_pages):
                out["nextPageToken"] = str(i + 1)
            return FakeResp(out)
        if u.path.startswith("/v1/media/"):
            return FakeResp(self.media[u.path])
        raise AssertionError(f"unexpected call {request.get_method()} {url}")

    @staticmethod
    def _page(items, key, q, size=2):
        start = int(q.get("pageToken", ["0"])[0])
        out = {key: items[start:start + size]}
        if start + size < len(items):
            out["nextPageToken"] = str(start + size)
        return out

    def posts(self):
        return [c for c in self.calls if c["method"] == "POST"]


@pytest.fixture(autouse=True)
def no_live_credentials(monkeypatch):
    """Review Dec 23: a test that reached studio.youtube_upload.token() refreshed the owner's real key, spent a quota
    unit, wrote content/learn/quota.json and failed in CI (no secrets). No test in this file may touch live keys: a test
    that needs a token stubs reach.get_token or the function it tests."""
    from studio import youtube_es, youtube_upload

    def live(*a, **k):
        raise AssertionError("a reach test reached live YouTube credentials")
    monkeypatch.setattr(youtube_upload, "token", live)
    monkeypatch.setattr(youtube_es, "token_for", live)


@pytest.fixture
def tmp_state(tmp_path, monkeypatch):
    monkeypatch.setattr(reach, "JOBS", tmp_path / "reach-jobs.json")
    monkeypatch.setattr(reach, "DIR", tmp_path / "reach")
    return tmp_path


def install(monkeypatch, fake):
    monkeypatch.setattr(reach, "_urlopen", fake)
    return fake


TYPES = [{"id": "channel_basic_a2", "name": "User activity"},
         {"id": "channel_reach_combined_a1", "name": "Reach combined"},
         {"id": "channel_reach_basic_a1", "name": "Reach basic"},
         {"id": "channel_reach_old_a0", "name": "old", "deprecateTime": "2026-01-01T00:00:00Z"},
         {"id": "content_owner_reach_a1", "name": "owner", "systemManaged": True}]


# ---- job dedupe ------------------------------------------------------------------------------------------------------
def test_creates_one_basic_reach_job_when_none_exists(tmp_state, monkeypatch):
    fake = install(monkeypatch, FakeYouTube(types=TYPES, jobs=[{"id": "j-other", "reportTypeId": "channel_basic_a2"}]))
    job, how, others = reach.ensure_job("en", TOKEN)
    assert how == "created" and job["reportTypeId"] == "channel_reach_basic_a1"
    assert len(fake.posts()) == 1 and fake.posts()[0]["body"]["reportTypeId"] == "channel_reach_basic_a1"
    assert [j["id"] for j in others] == ["j-other"]  # other report types are only listed
    # the GET for jobs came before the POST (list first, never blind-create)
    kinds = [(c["method"], c["path"]) for c in fake.calls]
    assert kinds.index(("GET", "/v1/jobs")) < kinds.index(("POST", "/v1/jobs"))


def test_existing_reach_job_is_reused_never_duplicated(tmp_state, monkeypatch):
    existing = {"id": "j-reach", "reportTypeId": "channel_reach_combined_a1", "createTime": "2026-12-01T00:00:00Z"}
    fake = install(monkeypatch, FakeYouTube(types=TYPES, jobs=[{"id": "j-other", "reportTypeId": "channel_basic_a2"},
                                                               existing]))
    job, how, others = reach.ensure_job("es", TOKEN)
    assert job["id"] == "j-reach" and how == "existing job reused"
    assert fake.posts() == []
    # running setup twice against the same channel still leaves exactly one reach job
    fake2 = install(monkeypatch, FakeYouTube(types=TYPES))
    reach.ensure_job("en", TOKEN)
    reach.ensure_job("en", TOKEN)
    assert len(fake2.posts()) == 1
    assert sum(reach.is_reach(j["reportTypeId"]) for j in fake2.jobs) == 1


def test_dry_run_creates_nothing_and_no_reach_type_creates_nothing(tmp_state, monkeypatch):
    fake = install(monkeypatch, FakeYouTube(types=TYPES))
    job, how, _ = reach.ensure_job("en", TOKEN, dry_run=True)
    assert how.startswith("would create") and fake.posts() == []
    fake = install(monkeypatch, FakeYouTube(types=[TYPES[0], TYPES[3], TYPES[4]]))  # only deprecated/managed reach
    job, how, _ = reach.ensure_job("en", TOKEN)
    assert job is None and fake.posts() == []


def test_setup_cli_records_job_without_channel_ids_or_tokens(tmp_state, monkeypatch):
    install(monkeypatch, FakeYouTube(types=TYPES))
    monkeypatch.setattr(reach, "get_token", lambda lang: TOKEN)
    assert reach.main(["setup", "--lang", "en"]) == 0
    saved = json.loads(reach.JOBS.read_text())
    assert saved["en"]["job_id"] == "job-1" and saved["en"]["report_type"] == "channel_reach_basic_a1"
    assert saved["en"]["job_created"].startswith("2026-12-23T15:00")
    text = reach.JOBS.read_text()
    assert TOKEN not in text and "ya29" not in text and not re.search(r"UC[\w-]{22}", text)


# ---- token guard ---------------------------------------------------------------------------------------------------
def test_spanish_token_goes_through_the_channel_guard(monkeypatch):
    from studio import youtube_es as y
    seen = {}
    monkeypatch.setattr(y, "config", lambda: {"vice-replay-es": {"channel_id": "ES-ID"}})
    monkeypatch.setattr(y, "token_for", lambda cid, env: seen.setdefault("for", (cid, "tok-es")) and "tok-es")
    monkeypatch.setattr(y, "check_channel", lambda tok: seen.setdefault("checked", tok))
    assert reach.get_token("es") == "tok-es"
    assert seen["for"][0] == "ES-ID" and seen["checked"] == "tok-es"


def test_spanish_guard_refusal_stops_before_any_reporting_call(tmp_state, monkeypatch):
    from studio import youtube_es as y
    monkeypatch.setattr(y, "config", lambda: {"vice-replay-es": {"channel_id": "ES-ID"}})
    monkeypatch.setattr(y, "token_for", lambda cid, env: "tok-wrong")

    def refuse(tok):
        raise SystemExit("YT_SPANISH_REFRESH_TOKEN belongs to the ENGLISH channel (Vice Replay) UCabcdefghijklmnopqrstuv")
    monkeypatch.setattr(y, "check_channel", refuse)
    fake = install(monkeypatch, FakeYouTube(types=TYPES))
    with pytest.raises(reach.ReachError) as e:
        reach.get_token("es")
    assert "ENGLISH" in str(e.value) and "UCabcdefghijklmnopqrstuv" not in str(e.value)
    reach.save({"es": {"job_id": "j-es", "job_created": "2026-12-20T00:00:00Z"}})
    line = reach.fetch("es")
    assert "unavailable" in line and fake.calls == []  # nothing was sent with the refused key
    assert reach.main(["types", "--lang", "es"]) == 1 and fake.calls == []


def test_english_uses_the_english_channel_key(monkeypatch):
    from studio import youtube_upload
    monkeypatch.setattr(youtube_upload, "token", lambda *a: "tok-en")
    assert reach.get_token("en") == "tok-en"


# ---- pagination ------------------------------------------------------------------------------------------------------
def test_pagination_follows_next_page_token(monkeypatch):
    types = [{"id": f"t{i}"} for i in range(5)]
    fake = install(monkeypatch, FakeYouTube(types=types))
    got = reach.report_types(TOKEN)
    assert [t["id"] for t in got] == ["t0", "t1", "t2", "t3", "t4"]
    assert len([c for c in fake.calls if c["path"] == "/v1/reportTypes"]) == 3
    assert all(c["headers"].get("Authorization") == f"Bearer {TOKEN}" for c in fake.calls)


# ---- CSV -> compact rows -----------------------------------------------------------------------------------------
CSV = ("date,channel_id,video_id,live_or_on_demand,subscribed_status,country_code,"
       "video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"
       "20261221,UCabcdefghijklmnopqrstuv,vidA,on_demand,subscribed,US,1000,0.05\n"
       "20261221,UCabcdefghijklmnopqrstuv,vidA,on_demand,not_subscribed,MX,3000,0.01\n"
       "20261221,UCabcdefghijklmnopqrstuv,vidB,on_demand,not_subscribed,US,500,0.1\n"
       "20261221,UCabcdefghijklmnopqrstuv,vidC,on_demand,not_subscribed,US,,\n")


def test_csv_compacts_to_one_weighted_row_per_video_per_day():
    out = reach.compact(CSV.encode())
    rows = {r["video_id"]: r for r in out["2026-12-21"]}
    assert rows["vidA"]["impressions"] == 4000
    assert rows["vidA"]["ctr"] == pytest.approx((1000 * 0.05 + 3000 * 0.01) / 4000)  # 0.02, weighted, not averaged
    assert rows["vidB"] == {"date": "2026-12-21", "video_id": "vidB", "impressions": 500, "ctr": 0.1, "views": None}
    assert rows["vidC"]["impressions"] is None and rows["vidC"]["ctr"] is None  # blank stays blank, never 0
    assert all(r["views"] is None for r in rows.values())  # this report type has no views column


def test_csv_gzip_views_and_default_day():
    raw = "video_id,views,video_thumbnail_impressions\nvidA,7,100\nvidA,3,50\n"
    out = reach.compact(gzip.compress(raw.encode()), default_day="2026-12-20")
    assert out == {"2026-12-20": [{"date": "2026-12-20", "video_id": "vidA", "impressions": 150, "ctr": None,
                                   "views": 10}]}
    assert reach.compact(b"") == {}


def test_day_file_has_no_channel_ids_and_blank_cells(tmp_state):
    path = reach.write_day("en", "2026-12-21", reach.compact(CSV)["2026-12-21"])
    text = path.read_text()
    assert text.splitlines()[0] == "date,video_id,impressions,ctr,views"
    assert text.splitlines()[1].startswith("2026-12-21,vidA,4000,0.02,")  # most impressions first
    assert "UC" not in text and ",0," not in text.replace("0.02", "")
    assert reach.read_day(path)[-1]["impressions"] is None


# ---- fetch: dedupe, createdAfter, host guard, not available yet ---------------------------------------------------
def _report(rid, day, created):
    return {"id": rid, "jobId": "j-en", "startTime": f"{day}T08:00:00Z", "endTime": f"{day}T08:00:00Z",
            "createTime": created, "downloadUrl": f"https://youtubereporting.googleapis.com/v1/media/CHANNEL/x/{rid}"}


def test_fetch_downloads_new_reports_once_and_resumes_after_the_last(tmp_state, monkeypatch):
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    r1, r2 = _report("101", "2026-12-20", "2026-12-21T10:00:00Z"), _report("102", "2026-12-21", "2026-12-22T10:00:00Z")
    media = {"/v1/media/CHANNEL/x/101": CSV.replace("20261221", "20261220").encode(),
             "/v1/media/CHANNEL/x/102": CSV.encode()}
    fake = install(monkeypatch, FakeYouTube(report_pages=[[r2], [r1]], media=media))  # two pages, newest first
    line = reach.fetch("en", tok=TOKEN)
    assert "2 new report(s)" in line and "2 day file(s)" in line and "4,500 impressions" in line
    assert "views: not in this report type" in line
    assert sorted(p.name for p in reach.DIR.iterdir()) == ["en-2026-12-20.csv", "en-2026-12-21.csv"]
    st = json.loads(reach.JOBS.read_text())["en"]
    assert st["report_ids"] == ["101", "102"] and st["last_report_created"] == "2026-12-22T10:00:00Z"
    assert st["last_data_date"] == "2026-12-21"
    # the same reports again (YouTube may still list them): nothing is downloaded twice
    fake = install(monkeypatch, FakeYouTube(report_pages=[[r1, r2]], media=media))
    line = reach.fetch("en", tok=TOKEN)
    assert "no new report" in line
    assert [c for c in fake.calls if "/media/" in c["path"]] == []
    assert fake.calls[0]["query"]["createdAfter"] == ["2026-12-22T10:00:00Z"]
    assert TOKEN not in reach.JOBS.read_text()


def test_newer_report_for_the_same_day_replaces_the_file(tmp_state, monkeypatch):
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    old, new = _report("201", "2026-12-21", "2026-12-22T10:00:00Z"), _report("202", "2026-12-21", "2026-12-23T10:00:00Z")
    media = {"/v1/media/CHANNEL/x/201": b"date,video_id,video_thumbnail_impressions\n20261221,vidA,10\n",
             "/v1/media/CHANNEL/x/202": b"date,video_id,video_thumbnail_impressions\n20261221,vidA,99\n"}
    install(monkeypatch, FakeYouTube(report_pages=[[new, old]], media=media))
    reach.fetch("en", tok=TOKEN)
    assert reach.read_day(reach.DIR / "en-2026-12-21.csv")[0]["impressions"] == "99"


def test_download_to_another_host_is_refused_without_sending_the_key(tmp_state, monkeypatch):
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    bad = dict(_report("301", "2026-12-21", "2026-12-22T10:00:00Z"), downloadUrl="https://evil.example.com/x")
    fake = install(monkeypatch, FakeYouTube(report_pages=[[bad]]))
    line = reach.fetch("en", tok=TOKEN)
    assert "stopped early" in line and "refused" in line
    assert all(urllib.parse.urlparse(c["url"]).netloc == reach.HOST for c in fake.calls)
    st = json.loads(reach.JOBS.read_text())["en"]
    assert "301" not in st.get("report_ids", []) and not st.get("last_report_created")  # retried next time


def test_not_available_yet_never_zero(tmp_state, monkeypatch):
    import datetime as dt
    now = dt.datetime(2026, 12, 23, 20, 0, tzinfo=dt.timezone.utc)
    # no job at all: no network call, no file
    fake = install(monkeypatch, FakeYouTube())
    assert "not available yet" in reach.fetch("en", now=now) and fake.calls == []
    assert not reach.JOBS.exists()
    # job made 5 h ago, YouTube has no report yet
    reach.save({"en": {"job_id": "j-en", "report_type": "channel_reach_basic_a1",
                       "job_created": "2026-12-23T15:00:00.123456789Z", "how": "created"}})
    install(monkeypatch, FakeYouTube(report_pages=[[]]))
    line = reach.fetch("en", tok=TOKEN, now=now)
    assert "not available yet" in line and "5 h old" in line and " 0 " not in line
    assert not reach.DIR.exists()
    st = reach.status(now=now)
    assert "not available yet" in st[0] and "no job" in st[1]


def test_api_errors_explain_the_owner_step_and_scrub_ids(tmp_state, monkeypatch):
    body = json.dumps({"error": {"code": 403, "status": "PERMISSION_DENIED", "message":
                                 "YouTube Reporting API has not been used in project 123456789012 before or it is "
                                 "disabled. Enable it by visiting https://console.developers.google.com/apis/api/"
                                 "youtubereporting.googleapis.com/overview?project=123456789012 then retry."}})
    install(monkeypatch, FakeYouTube(errors={"/v1/reportTypes": (403, body)}))
    with pytest.raises(reach.ReachError) as e:
        reach.report_types(TOKEN)
    msg = str(e.value)
    assert "YouTube Reporting API" in msg and "Enable" in msg and "123456789012" not in msg and "\n" not in msg
    # fetch with the same failure: a line, never an exception (a daily run can't fail because of it)
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    install(monkeypatch, FakeYouTube(errors={"/reports": (403, body)}))
    monkeypatch.setattr(reach, "get_token", lambda lang: TOKEN)
    out = reach.fetch_all(["en"])
    assert out[0].startswith("reach en: unavailable") and "123456789012" not in out[0]


def test_network_refusal_is_reported_not_raised(tmp_state, monkeypatch):
    def down(request, timeout=60):
        raise urllib.error.URLError("Tunnel connection failed: 403 Forbidden")
    monkeypatch.setattr(reach, "_urlopen", down)
    with pytest.raises(reach.ReachError) as e:
        reach.list_jobs(TOKEN)
    assert "unreachable" in str(e.value)
    monkeypatch.setattr(reach, "get_token", lambda lang: TOKEN)
    reach.save({"es": {"job_id": "j-es"}})
    assert "unavailable" in reach.fetch_all(["es"])[0]


def test_scrub_removes_tokens_channel_ids_emails_and_project_numbers():
    fake_oauth = "ya29" + ".abc-def"  # built at runtime, short: never a credential-shaped literal in the repo
    s = reach._scrub(f"Bearer {TOKEN} {fake_oauth} UCabcdefghijklmnopqrstuv someone@example.com ?project=my-proj 123456789012")
    assert TOKEN not in s and fake_oauth not in s and "UCabc" not in s and "@example.com" not in s and "my-proj" not in s
    assert "123456789012" not in s


def test_fractional_create_times_order_by_time_not_by_text(tmp_state, monkeypatch):
    # "10:00:00Z" sorts AFTER "10:00:00.5Z" as text; by time it is earlier: the later report must win and be the resume point
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    a = _report("401", "2026-12-21", "2026-12-22T10:00:00Z")
    b = _report("402", "2026-12-21", "2026-12-22T10:00:00.500000000Z")
    media = {"/v1/media/CHANNEL/x/401": b"date,video_id,video_thumbnail_impressions\n20261221,vidA,1\n",
             "/v1/media/CHANNEL/x/402": b"date,video_id,video_thumbnail_impressions\n20261221,vidA,2\n"}
    install(monkeypatch, FakeYouTube(report_pages=[[b, a]], media=media))
    reach.fetch("en", tok=TOKEN)
    assert reach.read_day(reach.DIR / "en-2026-12-21.csv")[0]["impressions"] == "2"
    assert json.loads(reach.JOBS.read_text())["en"]["last_report_created"] == "2026-12-22T10:00:00.500000000Z"


def test_unreadable_download_keeps_earlier_progress_and_retries_it(tmp_state, monkeypatch):
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    good, bad = _report("501", "2026-12-20", "2026-12-21T10:00:00Z"), _report("502", "2026-12-21", "2026-12-22T10:00:00Z")
    media = {"/v1/media/CHANNEL/x/501": b"date,video_id,video_thumbnail_impressions\n20261220,vidA,5\n",
             "/v1/media/CHANNEL/x/502": b"\x1f\x8b\x08truncated"}
    install(monkeypatch, FakeYouTube(report_pages=[[good, bad]], media=media))
    monkeypatch.setattr(reach, "get_token", lambda lang: TOKEN)
    line = reach.fetch_all(["en"])[0]
    assert "1 new report(s)" in line and "stopped early" in line and "could not be read" in line
    st = json.loads(reach.JOBS.read_text())["en"]
    assert st["report_ids"] == ["501"] and st["last_report_created"] == "2026-12-21T10:00:00Z"
    assert (reach.DIR / "en-2026-12-20.csv").exists() and not (reach.DIR / "en-2026-12-21.csv").exists()


# ---- review fixes (Dec 23) --------------------------------------------------------------------------------------------
def test_summary_top_is_ranked_by_impressions_not_by_id():
    rows = [{"date": "2026-12-21", "video_id": v, "impressions": n, "ctr": 0.1, "views": None}
            for v, n in (("aaa", 10), ("bbb", 20), ("ccc", 30), ("zzz", 9000))]
    line = reach._summary("en", 1, [("2026-12-21", rows)], None)
    assert "top: zzz 9,000" in line


def test_summary_uses_the_newer_report_for_the_same_day():
    old = [{"date": "2026-12-21", "video_id": "vidA", "impressions": 10, "ctr": None, "views": None}]
    new = [{"date": "2026-12-21", "video_id": "vidA", "impressions": 99, "ctr": None, "views": None}]
    line = reach._summary("en", 2, [("2026-12-21", old), ("2026-12-21", new)], None)
    assert "99 impressions" in line and "10 impressions" not in line


def test_ctr_is_weighted_only_over_rows_that_report_one():
    body = "date,video_id,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n" \
           "20261221,vidA,1000,0.05\n20261221,vidA,1000,\n"
    out = reach.compact(body.encode(), "2026-12-21")
    rows = out["2026-12-21"]
    assert rows[0]["impressions"] == 2000 and rows[0]["ctr"] == 0.05


def test_redirect_to_another_host_is_refused():
    import urllib.request
    h = reach._SameHostRedirect()
    req = urllib.request.Request(f"https://{reach.HOST}/v1/x", headers={"Authorization": "Bearer t"})
    with pytest.raises(reach.ReachError):
        h.redirect_request(req, None, 302, "Found", {}, "https://evil.example.com/x")


def test_fetch_never_raises_on_a_non_json_body(tmp_state, monkeypatch):
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})

    def broken(*a, **k):
        raise ValueError("Expecting value: line 1 column 1 (char 0)")
    monkeypatch.setattr(reach, "paged", broken)
    line = reach.fetch("en", tok=TOKEN)
    assert line.startswith("reach en: unavailable")
    assert "Expecting value" in json.loads(reach.JOBS.read_text())["en"]["last_error"]


def test_load_ignores_a_state_file_that_is_not_an_object(tmp_state):
    reach.JOBS.parent.mkdir(parents=True, exist_ok=True)
    reach.JOBS.write_text("[1, 2]")
    assert reach.load() == {}
    reach.status()  # documented never to raise


def test_cut_off_download_keeps_earlier_progress(tmp_state, monkeypatch):
    import http.client
    reach.save({"en": {"job_id": "j-en", "job_created": "2026-12-19T00:00:00Z"}})
    good, bad = _report("601", "2026-12-20", "2026-12-21T10:00:00Z"), _report("602", "2026-12-21", "2026-12-22T10:00:00Z")
    media = {"/v1/media/CHANNEL/x/601": b"date,video_id,video_thumbnail_impressions\n20261220,vidA,5\n"}
    fake = FakeYouTube(report_pages=[[good, bad]], media=media)

    def opener(request, timeout=60):
        if request.full_url.endswith("/602"):
            raise http.client.IncompleteRead(b"x" * 13, 500)
        return fake(request, timeout)
    monkeypatch.setattr(reach, "_urlopen", opener)
    line = reach.fetch("en", tok=TOKEN)
    assert "1 new report(s)" in line and "stopped early" in line
    st = json.loads(reach.JOBS.read_text())["en"]
    assert st["report_ids"] == ["601"]


def test_redirect_to_plain_http_on_the_same_host_is_refused():
    import urllib.request
    h = reach._SameHostRedirect()
    req = urllib.request.Request(f"https://{reach.HOST}/v1/x", headers={"Authorization": "Bearer t"})
    with pytest.raises(reach.ReachError):
        h.redirect_request(req, None, 302, "Found", {}, f"http://{reach.HOST}/x")


def test_damaged_language_entries_never_raise(tmp_state):
    reach.JOBS.parent.mkdir(parents=True, exist_ok=True)
    for bad in ('{"en": "pending"}', '{"en": ["x"]}', '{"en": {"job_id": "j1", "job_created": 1734900000}}',
                '{"en": {"job_id": "j1", "last_fetch": 5}}'):
        reach.JOBS.write_text(bad)
        reach.status()
        assert reach.fetch("en", tok=TOKEN).startswith("reach en:")
