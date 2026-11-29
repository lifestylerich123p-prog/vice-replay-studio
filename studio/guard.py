"""Repository guard (owner Nov 29, after the public-repo confidentiality incident). Both repos are public, so every
commit and push is scanned BEFORE it leaves the machine.

    python -m studio.guard staged                 # pre-commit: staged file names + added lines
    python -m studio.guard range <from>..<to>     # pre-push: every commit in the range (added lines + author emails)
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
    "credential: GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{36}\b|\bgithub_pat_[A-Za-z0-9_]{30,}",
    "credential: Slack token": r"\bxox[baprs]-[A-Za-z0-9-]{10,}",
    "credential: private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "credential: OAuth value": r"\"(refresh_token|access_token|client_secret|api_key|password)\"\s*:\s*\"[^\"]{12,}\"",
    "credential: Google OAuth token": r"\bya29\.[A-Za-z0-9_-]{20,}",
    "credential: Facebook token": r"\bEAA[A-Za-z0-9]{40,}",
    "credential: AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "credential: bearer header": r"(?i)authorization:\s*bearer\s+[A-Za-z0-9._~+/=-]{20,}",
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
    "sensitive config file": r"(^|/)\.env(\.[^/]*)?$|\.(pem|key|p12|pfx|keystore)$|(token|client[_-]?secret|credentials|service[_-]?account)[^/]*\.json$|(^|/)(secrets|private)/",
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


def denylist_status():
    return f"private denylist: {len(_denylist())} entries" + ("" if _denylist() else " (none configured: exact private values aren't checked)")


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
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, errors="replace")


def _added(diff):
    """{file: added text} from a unified diff."""
    files, cur = {}, None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            if cur:
                files.setdefault(cur, [])
        elif cur and line.startswith("+") and not line.startswith("+++"):
            files[cur].append(line[1:])
    return {f: "\n".join(v) for f, v in files.items()}


def staged(cwd=ROOT):
    names = _git(["diff", "--cached", "--name-only", "--diff-filter=ACMR"], cwd).stdout.split("\n")
    out = []
    for n in filter(None, names):
        out += scan_name(n)
    for f, text in _added(_git(["diff", "--cached", "-U0", "--no-color"], cwd).stdout).items():
        if not f.endswith(SKIP_EXT):
            out += scan_text(text, f)
    return out


def commit_range(rng, cwd=ROOT):
    out = []
    shas = _git(["rev-list", rng], cwd).stdout.split()
    for sha in shas:
        meta = _git(["show", "-s", "--format=%ae%n%ce", sha], cwd).stdout.split()
        for e in meta:
            if EMAIL.fullmatch(e) and e.lower() not in ALLOWED_EMAILS:
                out.append(f"commit {sha[:8]}: personal email in author/committer ({mask(e)})")
        files = _git(["show", "--name-only", "--format=", sha], cwd).stdout.split("\n")
        for n in filter(None, files):
            out += [f"commit {sha[:8]}: {x}" for x in scan_name(n)]
        for f, text in _added(_git(["show", "-U0", "--no-color", "--format=", sha], cwd).stdout).items():
            if not f.endswith(SKIP_EXT):
                out += [f"commit {sha[:8]}: {x}" for x in scan_text(text, f)]
    return out


def tree(cwd=ROOT):
    out = []
    deny = _denylist()
    for f in _git(["ls-files"], cwd).stdout.split("\n"):
        if not f:
            continue
        out += scan_name(f)
        if f.endswith(SKIP_EXT):
            continue
        try:
            text = (Path(cwd) / f).read_text(errors="ignore")
        except (OSError, IsADirectoryError):
            continue
        out += scan_text(text, f, deny)
    return out


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    mode = a[0] if a else "staged"
    here = Path.cwd()  # hooks run from the top of the repository being committed/pushed (studio or website)
    if mode == "staged":
        found = staged(here)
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
    print("GUARD: clean (" + denylist_status() + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
