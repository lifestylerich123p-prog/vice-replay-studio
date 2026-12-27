"""Repository guard (owner Nov 29, after the public-repo confidentiality incident). Both repos are public, so every
commit and push is scanned BEFORE it leaves the machine.

    python -m studio.guard staged                 # pre-commit: staged file names + added lines
    python -m studio.guard message <file>         # commit-msg: the message being written
    python -m studio.guard range <from>..<to>     # pre-push: every commit in the range (message, added lines, author emails)
    python -m studio.guard tree [path]            # every tracked file of a checkout (used by the release gate)

Detection is by PATTERN, never by storing the real values: credentials, personal email addresses, account/partner/
offer identifiers written next to their label, financial numbers, private correspondence, analytics exports and
sensitive config files. Exact private strings (for example real account numbers) can be listed one per line in a
private denylist OUTSIDE git: $VR_PRIVATE_DENYLIST or ~/.config/vice-replay/denylist.txt (never committed; findings
are printed masked). A line that is a deliberate, reviewed example can carry the marker `guard:allow`.
Exit code 1 on any finding, so hooks and the release gate stop.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOW_MARK = "guard:allow"
ALLOWED_EMAILS = {"noreply@anthropic.com", "noreply@github.com", "contact@vicereplay.com"}
SKIP_EXT = (".wav", ".mp3", ".mp4", ".m4a", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".woff", ".woff2",
            ".ttf", ".otf", ".db", ".onnx", ".zip", ".gz", ".bin", ".npy", ".pt")

CONTENT = {
    "credential: Google API key": r"AIza[0-9A-Za-z_-]{35}",
    "credential: OpenAI-style key": r"\bsk-(?:proj-)?[A-Za-z0-9_-]{32,}",
    "credential: GitHub token": r"\bgh[pousr]_[A-Za-z0-9_]{36,}|\bgithub_pat_[A-Za-z0-9_]{30,}",
    "credential: Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}",
    "credential: private key": r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----",
    "credential: OAuth value": r"\"(refresh_token|access_token|client_secret|api_key|password)\"\s*:\s*\"[^\"]{12,}\"",
    "credential: Google OAuth token": r"\bya29\.[A-Za-z0-9_-]{20,}",
    "credential: Facebook token": r"\bEAA[A-Za-z0-9]{40,}",
    "credential: AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "credential: bearer header": r"(?i)authorization:\s*bearer\s+[A-Za-z0-9._~+/=-]{20,}",
    # Dec 27 (security review GH-1): the formats our own tools print or read, bare or as NAME=value in any quoting
    "credential: Google client secret": r"\bGOCSPX-[A-Za-z0-9_-]{20,}",
    "credential: Google refresh token": r"\b1//0[A-Za-z0-9_-]{30,}",
    "credential: Instagram token": r"\bIG(?:QV|QW|AA)[A-Za-z0-9_-]{40,}",
    "credential: service API key": r"\bhf_[A-Za-z0-9]{30,}|\bsk_[0-9a-f]{40,}|\b[rs]k_live_[A-Za-z0-9]{16,}",
    "credential: signed token (JWT)": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}",
    "credential: password in a URL": r"https?://[^/\s:@\"']{3,}:[^/\s:@\"'{}$]{6,}@",
    "credential: webhook URL": (r"https://hooks\.slack\.com/(?:services|workflows|triggers)/[A-Za-z0-9/_-]{20,}|"
                                r"https://(?:\w+\.)?discord(?:app)?\.com/api/(?:v\d+/)?webhooks/\d{15,}/[A-Za-z0-9_-]{30,}"),
    "credential: named secret value": (r"(?i)(?:refresh_token|access_token|client_secret|app_secret|api_token|api_key|"
                                       r"secret_access_key|password)[\"']?\s*[:=]\s*[\"']?[A-Za-z0-9_\-./+]{24,}"),
    # labelled account numbers, e.g. "Partner ID: <number>", "Group Offer ID <number>", "account <number>"
    "account identifier": (r"(?i:\b(partner|publisher|media[ -]?partner|merchant|advertiser|group[ -]?offer|offer|"
                           r"affiliate|customer|member|associate|impact|rakuten|cj|awin)\s*(account\s*)?"
                           r"(ids?|no\.?|numbers?|#)\s*[:#=]?\s*\(?\d{5,}\)?|\baccount\s*(id|no\.?|number|#)?\s*[:#=]?\s*\(?\d{6,}\)?)"),
    "financial: card number": r"\b(?:\d[ -]?){13,19}\b(?=[^\n]*(?i:card|visa|mastercard|amex))",
    "financial: bank/routing number": r"(?i)\b(routing|aba|bank account|account|iban|swift|sort code)\s*(number|no\.?|#)\s*[:#=]?\s*[A-Z0-9 -]*\d{6,}",
    "financial: tax id": r"(?i)\b(ssn|ein|itin|tax id|taxpayer id)\s*[:#=]\s*\d[\d-]{7,}",
    "private correspondence": r"(?im)^(from|to|cc):\s.*@.*\n(?:.*\n){0,3}?(subject|date):\s",
}
NAMES = {
    "sensitive config file": r"(^|/)\.env(\.[^/]*)?$|\.env$|\.(pem|key|p12|pfx|keystore)$|(token|client[_-]?secret|credentials|service[_-]?account)[^/]*\.json$|(^|/)(secrets|private)/",
    # Dec 27 (GH-8): what sign-in tools and editors drop next to the code
    "key, login or cookie file": (r"\.(pickle|pkl|token|netrc|npmrc|pypirc)$|(^|/)(_netrc|id_(rsa|dsa|ecdsa|ed25519)[^/]*|"
                                  r"cookies[^/]*\.txt|denylist[^/]*\.txt|oauth[^/]*\.json)$|creds[^/]*\.json$|"
                                  r"token[^/]*\.txt$"),
    # database/vice.db is the one database in git (its content is not scanned as text: SKIP_EXT)
    "database file": r"^(?!database/vice\.db$).*\.(db|sqlite3?)$|\.(db|sqlite3?)-(journal|wal|shm)$",
    "confidential agreement or tax/finance document": r"(agreement|contract|w-?9|w-?8|1099|tax[_ -]?form|bank|statement|invoice|payout)[^/]*\.(pdf|docx?|xlsx?|csv|txt)$",
    "private correspondence file": r"\.(eml|msg|mbox)$",
    "analytics/revenue export": r"(associates|earnings|orders|commission|impact|rakuten|analytics|search[_ -]?console|performance|payout)[^/]*\.(csv|tsv|xlsx?)$|(^|/)content/revenue/",
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@(gmail|googlemail|yahoo|hotmail|outlook|live|icloud|me|aol|proton|protonmail|gmx)\.[a-z.]{2,}\b", re.I)


def _denylist():
    """Exact private strings, kept OUTSIDE git: a file ($VR_PRIVATE_DENYLIST or ~/.config/vice-replay/denylist.txt)
    and/or the environment variable VR_PRIVATE_DENYLIST_VALUES (comma-separated, set in the environment's settings)."""
    vals = [v.strip() for v in os.environ.get("VR_PRIVATE_DENYLIST_VALUES", "").split(",") if v.strip()]
    p = os.environ.get("VR_PRIVATE_DENYLIST") or os.path.expanduser("~/.config/vice-replay/denylist.txt")
    try:
        vals += [l.strip() for l in open(p, encoding="utf-8") if l.strip() and not l.startswith("#")]
    except OSError:
        pass
    return vals


DENYLIST_EMPTY = ("private denylist UNCHECKED: 0 entries, so exact private values (account/offer numbers) were NOT "
                  "checked; restore ~/.config/vice-replay/denylist.txt or set VR_PRIVATE_DENYLIST_VALUES")


def denylist_status():
    # Dec 22 (audit OPS-4): an empty denylist is never reported as clean; it is a WARNING (it doesn't block)
    n = len(_denylist())
    return f"private denylist: {n} entries" if n else "WARNING: " + DENYLIST_EMPTY


def mask(s):
    s = str(s)
    return s[:2] + "…" + s[-1:] if len(s) > 4 else "…"


def scan_text(text, where="", deny=None):
    """Findings for one blob of text (added lines or a whole file)."""
    out = []
    deny = _denylist() if deny is None else deny
    for i, line in enumerate(text.splitlines(), 1):
        if ALLOW_MARK in line:
            continue
        for name, pat in CONTENT.items():
            if name == "private correspondence":
                continue
            m = re.search(pat, line)
            if m:
                out.append(f"{where}:{i}: {name} ({mask(m.group(0))})")
        for m in EMAIL.finditer(line):
            if m.group(0).lower() not in ALLOWED_EMAILS:
                out.append(f"{where}:{i}: personal email address ({mask(m.group(0))})")
        low = line.lower()
        for d in deny:
            if d.lower() in low:
                out.append(f"{where}:{i}: private denylist entry ({mask(d)})")
    if re.search(CONTENT["private correspondence"], text):
        out.append(f"{where}: looks like an email (From/To + Subject headers)")
    return out


def scan_name(path):
    return [f"{path}: {name}" for name, pat in NAMES.items() if re.search(pat, path, re.I)]


def _git(args, cwd):
    # Dec 22 (audit OPS-5): raw UTF-8 names (git quoted "site/gu\303\255as/a.json" and those files were never scanned)
    return subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=cwd, capture_output=True,
                          encoding="utf-8", errors="replace")


DIFF = ["--no-color", "--no-ext-diff", "--src-prefix=a/", "--dst-prefix=b/"]  # the header format _added reads


def _unquote(p):
    """git's C-style quoted path ("b/we\\"ird.json", octal bytes) -> the real path; unquoted paths unchanged."""
    if len(p) < 2 or p[0] != '"' or p[-1] != '"':
        return p
    esc = {"a": 7, "b": 8, "t": 9, "n": 10, "v": 11, "f": 12, "r": 13, '"': 34, "\\": 92}
    raw, out, i = p[1:-1], bytearray(), 0
    while i < len(raw):
        c = raw[i]
        if c == "\\" and raw[i + 1:i + 4].isdigit() and len(raw[i + 1:i + 4]) == 3:
            out.append(int(raw[i + 1:i + 4], 8) & 0xFF)
            i += 4
        elif c == "\\" and i + 1 < len(raw) and raw[i + 1] in esc:
            out.append(esc[raw[i + 1]])
            i += 2
        else:
            out += c.encode("utf-8")
            i += 1
    return out.decode("utf-8", errors="replace")


def _added(diff):
    """{file: added text} from a unified diff. A header it can't read keeps its raw text as the name, so the added lines
    are still scanned (Dec 22, audit OPS-5: unreadable headers used to drop every line of that file)."""
    files, cur, hunk = {}, None, False
    for line in diff.splitlines():
        if line.startswith(("diff --git ", "diff --cc ", "diff --combined ")):
            cur, hunk = None, False
        elif not hunk and line.startswith("+++ "):
            name = line[4:][:-1] if line.endswith("\t") else line[4:]  # git adds a tab after a name with a space
            name = _unquote(name)
            cur = None if name == "/dev/null" else (name[2:] if name.startswith("b/") else name)
            if cur:
                files.setdefault(cur, [])
        elif line.startswith("@@"):
            hunk = True
        elif hunk and cur and line.startswith("+"):  # inside a hunk, an added "++ x" line is content, not a header
            files[cur].append(line[1:])
    return {f: "\n".join(v) for f, v in files.items()}


def _names(out):
    return [n for n in out.split("\0") if n]


def staged(cwd=ROOT):
    names = _names(_git(["diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR"], cwd).stdout)
    out = []
    for n in names:
        out += scan_name(n)
    for f, text in _added(_git(["diff", "--cached", "-U0", *DIFF], cwd).stdout).items():
        if not f.endswith(SKIP_EXT):
            out += scan_text(text, f)
    return out


def message(path):
    """The commit message git is about to use (commit-msg hook). `git commit -v` appends the diff below a scissors line:
    not part of the message, and removed lines there must not block taking a secret out."""
    text = Path(path).read_text(encoding="utf-8", errors="replace")
    return scan_text(re.split(r"(?m)^\S+ -+ >8 -+$", text)[0], "commit message")


def commit_range(rng, cwd=ROOT):
    out = []
    shas = _git(["rev-list", rng], cwd).stdout.split()
    for sha in shas:
        # Dec 27 (GH-2): the message is public too, and commit-msg can be skipped (--no-verify, a website merge)
        ae, ce, msg = (_git(["show", "-s", "--format=%ae%n%ce%n%B", sha], cwd).stdout.split("\n", 2) + ["", ""])[:3]
        out += [f"commit {sha[:8]}: {x}" for x in scan_text(msg, "message")]
        for e in (ae.strip(), ce.strip()):
            if EMAIL.fullmatch(e) and e.lower() not in ALLOWED_EMAILS:
                out.append(f"commit {sha[:8]}: personal email in author/committer ({mask(e)})")
        files = _names(_git(["show", "--name-only", "-z", "--format=", sha], cwd).stdout)
        for n in files:
            out += [f"commit {sha[:8]}: {x}" for x in scan_name(n)]
        for f, text in _added(_git(["show", "-U0", *DIFF, "--format=", sha], cwd).stdout).items():
            if not f.endswith(SKIP_EXT):
                out += [f"commit {sha[:8]}: {x}" for x in scan_text(text, f)]
    return out


def tree(cwd=ROOT):
    out = []
    deny = _denylist()
    for f in _names(_git(["ls-files", "-z"], cwd).stdout):
        out += scan_name(f)
        if f.endswith(SKIP_EXT):
            continue
        try:
            text = (Path(cwd) / f).read_text(errors="ignore")
        except IsADirectoryError:  # a submodule or a link to a folder: its own files are listed where they live
            continue
        except FileNotFoundError:  # deleted here but still tracked: scan what git holds
            r = _git(["show", f":{f}"], cwd)
            if r.returncode:
                out.append(f"{f}: tracked file could not be read, NOT scanned")
                continue
            text = r.stdout
        except OSError as e:  # Dec 22 (audit OPS-5): an unreadable tracked file is a finding, never a silent skip
            out.append(f"{f}: tracked file could not be read ({type(e).__name__}), NOT scanned")
            continue
        out += scan_text(text, f, deny)
    return out


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    mode = a[0] if a else "staged"
    here = Path.cwd()  # hooks run from the top of the repository being committed/pushed (studio or website)
    if mode == "staged":
        found = staged(here)
    elif mode == "message" and len(a) > 1:
        found = message(a[1])
    elif mode == "range":
        found = commit_range(a[1], here)
    elif mode == "prepush":  # git pre-push hook: stdin lines "<local ref> <local sha> <remote ref> <remote sha>"
        found = []
        for line in sys.stdin.read().splitlines():
            parts = line.split()
            if len(parts) != 4 or set(parts[1]) == {"0"}:
                continue
            rng = parts[1] if set(parts[3]) == {"0"} else f"{parts[3]}..{parts[1]}"
            if set(parts[3]) == {"0"}:  # new branch: only commits not already on the remote
                shas = _git(["rev-list", parts[1], "--not", "--remotes"], here).stdout.split()
                for sha in shas:
                    found += commit_range(f"{sha}~1..{sha}" if _git(["rev-parse", "-q", "--verify", sha + "~1"], here).returncode == 0 else sha, here)
            else:
                found += commit_range(rng, here)
    elif mode == "tree":
        found = tree(Path(a[1]) if len(a) > 1 else ROOT)
    else:
        print(__doc__)
        return 2
    if found:
        print("GUARD: BLOCKED (public repository). Fix these, or mark a reviewed example line with 'guard:allow':")
        for x in found[:60]:
            print("  - " + x)
        if len(found) > 60:
            print(f"  … {len(found) - 60} more")
        return 1
    if mode == "message":  # pre-commit has just printed the status line (denylist warning included)
        return 0
    if not _denylist():  # Dec 22 (audit OPS-4): patterns passed, but exact private values were not checked
        print("GUARD: no pattern findings. " + denylist_status())
        return 0
    print("GUARD: clean (" + denylist_status() + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
