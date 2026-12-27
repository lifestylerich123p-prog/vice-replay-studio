"""Dec 27 (security review F11): the source reader follows only http(s), takes the address as an address and stops at a
fixed page size. Only a server on this machine is contacted."""
import gzip
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from types import SimpleNamespace

import pytest

from studio import sourcecheck

PAGE = ("<p>Año nuevo in GTA 6</p>\r\n" * 60).encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/ftp":
            self.send_response(302)
            self.send_header("Location", "ftp://127.0.0.1/x")
            self.end_headers()
            return
        body = gzip.compress(b"a" * 40_000_000 if self.path == "/bomb" else PAGE)
        self.send_response(200)
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


@pytest.fixture
def site(monkeypatch):
    for k in ("no_proxy", "NO_PROXY"):
        monkeypatch.setenv(k, "127.0.0.1")
    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()
    srv.server_close()


def test_a_page_that_grows_too_large_is_unreadable(site):
    assert sourcecheck.MAX_PAGE <= 20_000_000
    code, body, rc = sourcecheck.fetch_raw(site + "/bomb")
    assert (code, body, rc) == (0, "", 63)
    assert sourcecheck.classify(code, body, rc) == "error-63"


def test_a_normal_page_reads_as_before(site):
    code, body, rc = sourcecheck.fetch_raw(site + "/page")
    assert (code, rc) == (200, 0)
    assert body == PAGE.decode().replace("\r\n", "\n")
    assert sourcecheck.classify(code, body, rc) == "readable"


def test_a_redirect_to_another_protocol_is_not_followed(site):
    code, body, rc = sourcecheck.fetch_raw(site + "/ftp")
    assert rc == 1 and not body  # curl: protocol refused


def test_the_address_is_never_an_option():
    seen = []

    def run(cmd, **_):
        seen.append(cmd)
        return SimpleNamespace(returncode=0, stdout="page\n200")
    sourcecheck.fetch_raw("-Kevil", run=run)
    assert seen[0][-2:] == ["--", "-Kevil"]
    for opt in ("--proto", "--proto-redir"):
        assert seen[0][seen[0].index(opt) + 1] == "=http,https"
