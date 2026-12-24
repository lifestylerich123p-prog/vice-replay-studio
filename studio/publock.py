"""Publishing coordination between containers (owner Dec 20: "Implement protection against stale schedules, duplicate
bookings and simultaneous upload workers"; lesson L-worker-stale-queue-dec20).

What happened on Dec 20: at the weekly reset the ops worker's queued 3:45 AM publish run started in its own container
from an older copy of approved_queue.json. It uploaded the right Dec 20 Shorts, then booked Monday's 8:00 AM English slot
for a Short the main chat had already booked for a different one, and started a second upload run while the main chat
was uploading Monday. Nothing was duplicated only because the main chat interrupted it. Three guards make it mechanical:

1. ``fresh()``: a run that books or uploads must contain everything on GitHub main (fetch, then origin/main has to be an
   ancestor of HEAD). A checkout that is behind is refused before it changes anything: pull --rebase first.
2. ``QueueGuard``: right before each upload, GitHub main's approved_queue.json is read again and compared with the queue
   committed when the run started. If another container booked that slot for a DIFFERENT Short, or moved this Short,
   during the run, the item is held (never uploaded). This run's own unpushed placements are not conflicts.
3. A lease lock on the branch ``claude/publish-lock`` (one small commit per acquire/release, pushed WITHOUT force, so
   GitHub accepts exactly one winner): one upload run at a time across every container. The lease expires after
   LEASE_MIN minutes so a crashed run can't block publishing; a dead run of this same container is taken over at once.
   A holder from any other container is never judged dead or ours: only its lease frees it (Dec 22, audit PC-1: every
   Claude container's host name is "vm", so the host name can't tell containers apart).

The lock file holds no account, session or personal data: the holder is a 10-character container key + the pid. The key
hashes this machine's kernel boot id with a random id kept once per container OUTSIDE git
($XDG_STATE_HOME/vice-replay/container-id, else ~/.config/vice-replay/container-id); GitHub Actions runners work the
same way. If GitHub can't be reached, nothing is booked or uploaded (refused, never assumed free).

    python -m studio.publock status        # who holds the lock, and whether this checkout is current
    python -m studio.publock check         # fresh() only (exit 1 when behind GitHub main)
"""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANCH = "claude/publish-lock"
LOCK_FILE = "lock.json"
QUEUE = "content/learn/approved_queue.json"
LEASE_MIN = 60
NET_ERR = re.compile(r"could not resolve|unable to access|connection|timed out|rpc failed|early eof|proxy|"
                     r"remote end hung up|temporarily unavailable|returned error: 5\d\d", re.I)


class Refused(SystemExit):
    """Raised (as SystemExit, so a CLI stops with the message) when a run must not book or upload."""


def _git(root, *args, check=False, input=None):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, input=input)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {(r.stderr or r.stdout).strip()[:200]}")
    return r


def _net(root, *args, waits=(0, 2, 4, 8, 16)):
    """A git network call with the retries + backoff the repo's rules ask for; Refused when GitHub stays out of reach."""
    r = None
    for w in waits:
        time.sleep(w)
        r = _git(root, *args)
        if r.returncode == 0 or not NET_ERR.search(r.stderr or ""):
            return r
    raise Refused(f"can't reach GitHub ({(r.stderr or '').strip()[:160]}): nothing booked or uploaded; try again later.")


# Dec 22 (audit PC-1): the holder's container part was sha256(host name), and every Claude container is called "vm",
# so another container's live run read as dead (its pid isn't in our namespace) or as ours (same pid). The key now
# mixes the kernel boot id (differs per VM) with a random id stored once outside git (differs per container even when
# two share a kernel); either one differing makes the containers different. Without a stored id the key is per
# process: stricter (only the lease frees our own crashed run), never looser.
BOOT_ID = Path("/proc/sys/kernel/random/boot_id")
_PROC_ID = uuid.uuid4().hex
_KEYS = {}


def _id_file():
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return Path(base) / "vice-replay" / "container-id"


def _stored_id(path):
    """This container's random id (created once, never replaced); '' when it can't be read or written."""
    for _ in range(2):
        try:
            s = path.read_text().strip()
            return s if re.fullmatch(r"[0-9a-f]{32}", s) else ""
        except FileNotFoundError:
            pass
        except OSError:
            return ""
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(prefix=".container-id.", dir=str(path.parent))
            try:
                with os.fdopen(fd, "w") as fh:
                    fh.write(uuid.uuid4().hex + "\n")
                os.link(tmp, path)  # atomic, and never replaces an id another process wrote first
            finally:
                os.unlink(tmp)
        except FileExistsError:
            pass
        except OSError:
            return ""
    return ""


def container_key():
    path = _id_file()
    if str(path) not in _KEYS:
        try:
            boot = BOOT_ID.read_text().strip()
        except OSError:
            boot = ""
        mix = f"{boot}|{_stored_id(path) or _PROC_ID}"
        _KEYS[str(path)] = hashlib.sha256(mix.encode()).hexdigest()[:10]
    return _KEYS[str(path)]


def me():
    return f"{container_key()}:{os.getpid()}"


def _now():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


# ---------------------------------------------------------------- 1. fresh checkout
def fresh(root=ROOT, fetch=True):
    """(True, '') when HEAD contains every commit of origin/main; otherwise (False, why)."""
    if fetch:
        r = _net(root, "fetch", "-q", "origin", "main")
        if r.returncode:
            return False, f"git fetch origin main failed: {(r.stderr or '').strip()[:160]}"
    behind = _git(root, "rev-list", "--count", "HEAD..origin/main")
    if behind.returncode:
        return False, f"can't compare with origin/main: {(behind.stderr or '').strip()[:160]}"
    n = int(behind.stdout.strip() or 0)
    if n:
        return False, (f"this checkout is {n} commit(s) behind GitHub main: another container booked, uploaded or "
                       f"released since it was pulled. Run `git pull --rebase origin main` first (stale schedule guard, "
                       f"owner Dec 20).")
    return True, ""


def require_fresh(what, root=ROOT):
    ok, why = fresh(root)
    if not ok:
        raise Refused(f"{what} REFUSED: {why}")


# ---------------------------------------------------------------- 2. bookings changed by another container mid-run
def _slots(queue):
    """{(lang, date, time): slug} and {(slug, lang): (date, time)} from an approved_queue.json dict."""
    by_slot, by_item = {}, {}
    for it in (queue or {}).get("items", []):
        for lang in ("en", "es"):
            s = it.get(lang)
            if isinstance(s, (list, tuple)) and len(s) == 2:
                by_slot.setdefault((lang, s[0], s[1]), it["slug"])
                by_item[(it["slug"], lang)] = (s[0], s[1])
    return by_slot, by_item


def _queue_at(root, rev):
    r = _git(root, "show", f"{rev}:{QUEUE}")
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def slot_conflict(it, lang, base, remote):
    """'' when nobody else changed this item's slot since the run started; otherwise why it must not be uploaded.
    `base` = the queue committed at HEAD when the run started (fresh() made sure it contained GitHub main then);
    `remote` = GitHub main now. Local, not-yet-pushed bookings of THIS run differ from base and are fine; a difference
    between base and remote was made by someone else during the run."""
    if remote is None:
        return "GitHub main's approved_queue.json can't be read: not uploading (refused, never assumed free)"
    slot = it.get(lang)
    if not slot:
        return ""
    b_slot, b_item = _slots(base)
    r_slot, r_item = _slots(remote)
    key = (lang, slot[0], slot[1])
    if r_slot.get(key) not in (b_slot.get(key), it["slug"], None):
        return (f"GitHub main now books {lang.upper()} {slot[0]} {slot[1]} for {r_slot[key]} (another container "
                f"changed it during this run), not {it['slug']}: held, pull and re-plan")
    there = r_item.get((it["slug"], lang))
    if there and there != b_item.get((it["slug"], lang)) and there != tuple(slot):
        return (f"GitHub main moved {it['slug']} {lang.upper()} to {there[0]} {there[1]} during this run: held, pull "
                f"and re-plan")
    return ""


class QueueGuard:
    """Used by `python -m studio.spend upload`: base queue at start, GitHub main re-read before each upload."""

    def __init__(self, root=ROOT):
        self.root = root
        self.base = _queue_at(root, "HEAD") or {}

    def check(self, it, lang):
        r = _net(self.root, "fetch", "-q", "origin", "main")
        remote = _queue_at(self.root, "origin/main") if r.returncode == 0 else None
        return slot_conflict(it, lang, self.base, remote)


# ---------------------------------------------------------------- 3. one upload run at a time (lease on GitHub)
def read_lock(root=ROOT):
    r = _net(root, "fetch", "-q", "origin", f"+refs/heads/{BRANCH}:refs/remotes/origin/{BRANCH}")
    if r.returncode:
        if "couldn't find remote ref" in (r.stderr or "").lower():
            return "", {}
        raise Refused(f"can't read the publish lock ({(r.stderr or '').strip()[:160]}): not uploading.")
    head = _git(root, "rev-parse", "-q", "--verify", f"refs/remotes/origin/{BRANCH}").stdout.strip()
    if not head:
        return "", {}
    text = _git(root, "show", f"{head}:{LOCK_FILE}").stdout
    try:
        return head, json.loads(text)
    except ValueError:
        return head, {}


def _alive_here(holder):
    """True if holder is a live process of THIS container (same container key); False if it is ours and dead; None if
    it belongs to another container (then only its lease expiry frees it)."""
    host, _, pid = (holder or "").partition(":")
    if host != container_key():
        return None
    try:
        os.kill(int(pid), 0)
        return True
    except (ValueError, ProcessLookupError):
        return False
    except PermissionError:
        return True


def held_by_other(lock, now=None):
    """'' when the lock is free for us; else a description of the live holder."""
    if not lock or lock.get("act") != "hold" or lock.get("holder") == me():
        return ""
    now = now or _now()
    if _parse(lock["expires"]) <= now:
        return ""
    if _alive_here(lock.get("holder")) is False:
        return ""
    return (f"another upload run holds the publish lock ({lock.get('what', '?')}, holder {lock.get('holder')}, since "
            f"{lock.get('t')}, lease until {lock.get('expires')})")


def _push_lock(root, head, data):
    text = json.dumps(data, indent=1) + "\n"
    blob = _git(root, "hash-object", "-w", "--stdin", input=text, check=True).stdout.strip()
    tree = _git(root, "mktree", input=f"100644 blob {blob}\t{LOCK_FILE}\n", check=True).stdout.strip()
    msg = f"publish lock: {data['act']} ({data.get('what', '')})"
    commit = _git(root, "commit-tree", tree, *(["-p", head] if head else []), "-m", msg, check=True).stdout.strip()
    r = _net(root, "push", "--porcelain", "origin", f"{commit}:refs/heads/{BRANCH}")
    if r.returncode == 0:
        _git(root, "update-ref", f"refs/remotes/origin/{BRANCH}", commit)
        return True
    if re.search(r"rejected|non-fast-forward|fetch first|stale info|already exists", (r.stdout or "") + (r.stderr or "")):
        return False  # someone else moved the lock first: re-read and decide again
    raise Refused(f"publish lock push refused ({(r.stderr or r.stdout or '').strip()[:200]}): not uploading.")


def acquire(what, root=ROOT, lease_min=LEASE_MIN):
    for _ in range(8):
        head, lock = read_lock(root)
        other = held_by_other(lock)
        if other:
            raise Refused(f"upload run REFUSED: {other}. Wait for it to finish (or for the lease to expire); never run "
                          f"two upload runs at once (owner Dec 20).")
        now = _now()
        data = {"act": "hold", "holder": me(), "what": what, "t": _iso(now),
                "expires": _iso(now + dt.timedelta(minutes=lease_min))}
        if _push_lock(root, head, data):
            return data
        time.sleep(0.5)
    raise Refused("the publish lock kept changing under us: not uploading, try again.")


def release(root=ROOT):
    """Free the lock if we hold it (best effort: an unreleased lease simply expires)."""
    try:
        for _ in range(4):
            head, lock = read_lock(root)
            if not lock or lock.get("act") != "hold" or lock.get("holder") != me():
                return False
            if _push_lock(root, head, {"act": "free", "holder": me(), "what": lock.get("what", ""), "t": _iso(_now())}):
                return True
    except (Refused, RuntimeError) as e:
        print(f"! publish lock not released ({e}); its lease expires by itself")
    return False


def main(argv=None):
    a = (argv if argv is not None else sys.argv[1:]) or ["status"]
    # Dec 23 (lesson L-topicscan-help-scans): --help or an unknown option prints the usage and changes nothing
    if any(x.startswith("-") for x in a):
        print(__doc__)
        raise SystemExit(0 if any(x in ("-h", "--help") for x in a) else 2)
    ok, why = fresh()
    if a[0] == "check":
        print("checkout current with GitHub main" if ok else f"STALE: {why}")
        return 0 if ok else 1
    _, lock = read_lock()
    print("checkout current with GitHub main" if ok else f"STALE: {why}")
    other = held_by_other(lock)
    print(f"publish lock: {other}" if other else f"publish lock: free (last: {lock.get('act', 'never used')} "
          f"{lock.get('what', '')} {lock.get('t', '')})".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
