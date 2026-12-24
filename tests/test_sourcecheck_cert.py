"""Dec 24: a site with one server whose certificate has expired (PowerPyx) is read from a healthy one; a certificate
that never checks out is never accepted."""
from types import SimpleNamespace

from studio import sourcecheck


def _curl(codes, seen):
    def run(cmd, **_):
        seen.append(cmd)
        rc = codes[min(len(seen), len(codes)) - 1]
        return SimpleNamespace(returncode=rc, stdout="\n000" if rc else "page\n200")
    return run


def test_an_expired_certificate_is_tried_again_and_a_healthy_server_is_read():
    seen = []
    assert sourcecheck.fetch_raw("https://x.test/a", run=_curl([60, 60, 0], seen), sleep=lambda s: None) == (200, "page", 0)
    assert len(seen) == 3


def test_a_certificate_that_never_checks_out_is_never_accepted():
    seen = []
    code, body, rc = sourcecheck.fetch_raw("https://x.test/a", run=_curl([60], seen), sleep=lambda s: None)
    assert (code, body, rc) == (0, "", 60) and len(seen) == sourcecheck.CERT_TRIES
    assert sourcecheck.classify(code, body, rc) == "error-60"
    assert not any(a in ("-k", "--insecure") for cmd in seen for a in cmd)


def test_other_failures_are_not_repeated():
    for rc in (28, 56, 6):
        seen = []
        sourcecheck.fetch_raw("https://x.test/a", run=_curl([rc], seen), sleep=lambda s: None)
        assert len(seen) == 1, rc
