"""One Everygen job, one chat: claim it on GitHub first, then spend (owner Nov 24: "that double spending can't happen
again, so both chats must work together").

    python -m studio.everygen_claim claim voice:<slug>:es --credits 5 --what "Viral Adam, 5 lines"
    python -m studio.everygen_claim done  voice:<slug>:es --credits 5 --balance 84
    python -m studio.everygen_claim release voice:<slug>:es --reason "owner changed the script"
    python -m studio.everygen_claim list            # open claims + the last spends, from every chat

Why: on Nov 24 the main chat and the Spanish chat made the same Viral Adam voice twice (Ibai, then Bad Bunny in the
same minute): 10 credits lost from a balance of ~94. A rule in CLAUDE.md didn't stop it, so this is mechanical:

* The shared ledger is the branch `claude/everygen-ledger` on GitHub (claims.jsonl). A claim is a commit pushed
  WITHOUT force, so if two chats claim at the same moment GitHub accepts only one push; the other re-reads the ledger,
  sees the claim and stops. Exactly one chat can hold a job.
* Before claiming a voice job it also looks for that voice on every branch (git log --all -- media/voice/<slug>/<lang>)
  and in this checkout, so a voice that already exists is never made again.
* A PreToolUse hook (.claude/settings.json, and for sessions rooted in the folder above the repo the one
  tools/install_session_hooks.py writes there) runs `hook` before every Everygen tool call and BLOCKS any tool outside
  the FREE list unless this chat holds a fresh claim (made in the last 60 minutes and not yet marked done). Each chat
  runs in its own container, so the claim file is per chat.
* Redoing a glitched line is allowed on purpose: `claim <job> --again "seg3 glitched"` (logged with the reason).
* Can't reach GitHub = no claim = no spend (fail closed).

Nov 30 (owner, "Financial efficiency improvements"): a paid claim must say what it's for (--episode, --asset,
--purpose production|experiment|research|development, --justify why not a free local tool); a project whose authorized
paid budget is 0 (config/budgets.json everygen_policy: Vice Replay) needs the owner's words in --authorization; redos
are capped per asset; --content "<exact text or prompt>" (+ --model) gives the asset a key, and the same key already
generated anywhere is refused (reuse it: `find --content ...` checks first); `done` needs the provider balance and
reconciles it against the ledger; the billing tools (buy credits, change plan) are always blocked by the hook.

Job keys: voice:<slug>:<lang> (Viral Adam lines), image:<slug>:<what>, video:<slug>:<what>, clips:<name>, or any
lowercase key with letters, digits, ':', '-', '_'. Several keys in one claim = one atomic commit (a batch).
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("EVERYGEN_CLAIM_REPO") or Path(__file__).resolve().parent.parent)
BRANCH = "claude/everygen-ledger"
REMOTE_REF = f"refs/remotes/origin/{BRANCH}"
LEDGER = "claims.jsonl"
LOCAL = ROOT / ".claude" / "everygen-claim.local.json"  # gitignored; what the hook reads
FRESH_MIN = 60          # a claim lets this chat spend for 60 minutes
TAKEOVER_H = 3          # an open claim older than this may be taken over (its chat probably died)
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9:_-]{2,120}$")
# Phase 4 (owner Nov 26: "Do not allow each project to independently assume it has 74 available credits"): one
# balance for Vice Replay, What If Arena and ClipCircuit. A paid claim needs a provider reading taken just before it
# (Everygen get_credit_balance, <= FRESH_BALANCE_MIN old, passed as --balance-now) and is refused unless
# reading - every open reservation (all projects, all chats) - SAFETY_BUFFER >= the credits it asks for.
FRESH_BALANCE_MIN = 15
SAFETY_BUFFER = 5       # unlogged/external use between the reading and the spend
PROJECTS = ("vice-replay", "what-if-arena", "clipcircuit")
KNOWN_CHATS = {  # session id tail -> name shown in messages
    "01CJRsWP9GjYTirqgQXefGyG": "main chat",
    "01CJRsWQE1kt7hsB4ZMNfXcZ": "Spanish chat",
}
# Dec 22 (audit OPS-2): deny by default. A list of paid tools missed edit_media, export_edit, design_voice, restyle_media,
# analyze_video, measure_video, cut_and_caption, preview_edit, browse_social, read_post and read_new_comments, which all
# cost credits. Now the PreToolUse matcher sends EVERY Everygen tool here (any server prefix: mcp__Everygen__,
# mcp__claude_ai_Everygen__, ...) and only FREE passes without a claim: read-only tools whose description says free / 0
# credits / never charges or that read Everygen's own catalogs and this account's records, status/wait checks and
# cancels of jobs already paid for, the balance and cost quote a claim needs, and download_video (0 credits, tested 3x
# Nov 20). Everything else, including tools Everygen adds later, needs a fresh claim. Add a tool here only after
# reading its current description; never by prefix (browse_social and read_post cost credits).
HOOK_MATCHER = "^mcp__.*[Ee]verygen__"  # .claude/settings.json and the parent folder's settings use exactly this
EVERYGEN = re.compile(HOOK_MATCHER)
FREE = frozenset({
    "get_credit_balance", "estimate_generation_cost", "download_video",
    "get_workflow", "list_workflows", "get_editing_guide", "read_doc", "search_blocks", "list_supported_models",
    "list_clone_templates", "list_content_factory_references", "get_content_factory_template", "list_video_kits",
    "get_video_kit", "list_voices", "list_characters", "list_drive_folder", "browse_library", "browse_meta_ads",
    "browse_templates", "niche_trends", "read_project_file", "read_edit", "check_edit", "view_edit_frame",
    "open_edit_preview", "show_clips",
    "get_clips_status", "get_compose_status", "get_caption_removal_status", "get_caption_render_status",
    "get_image_generation_status", "get_video_analysis_status", "get_video_generation_status", "get_edit_render",
    "wait_for_clips", "wait_for_generation", "cancel_generation",
})
PURCHASE = re.compile(HOOK_MATCHER + r"(manage_credits|cancel_subscription)$")  # always blocked: owner decides billing


def everygen_name(tool):
    """'mcp__Everygen__edit_media' -> 'edit_media'; None for a tool that isn't Everygen's."""
    m = EVERYGEN.match(tool or "")
    return tool[m.end():] if m else None


def is_paid(tool):
    """Deny by default (Dec 22, audit OPS-2): every Everygen tool outside FREE can spend credits."""
    name = everygen_name(tool)
    return name is not None and name not in FREE


PURPOSES = ("production", "experiment", "research", "development")
POLICY_FILE = Path("config") / "budgets.json"


def policy():
    """everygen_policy from config/budgets.json (this checkout, else the module's own repo). {} if none."""
    for base in (ROOT, Path(__file__).resolve().parent.parent):
        p = base / POLICY_FILE
        if p.exists():
            try:
                return json.loads(p.read_text()).get("everygen_policy") or {}
            except ValueError:
                continue
    return {}


def content_key(content, model=None):
    """Same text/prompt + same model = the same asset, whatever chat asks for it."""
    norm = re.sub(r"\s+", " ", (content or "").strip().lower())
    return hashlib.sha256(f"{(model or '').strip().lower()}|{norm}".encode()).hexdigest()[:16] if norm else None


def live_asset_hits(rows, ck):
    """Jobs holding this content key whose last word isn't release (claimed, done, or failed but charged)."""
    if not ck:
        return []
    last = state(rows)
    jobs = {r["job"] for r in rows if r.get("content_key") == ck}
    return [last[j] for j in jobs if j in last and last[j]["act"] != "release"
            and not (last[j]["act"] == "failed" and not int(last[j].get("credits") or 0))]


class Refused(Exception):
    pass


def chat_id():
    sid = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or os.environ.get("CLAUDE_CODE_SESSION_ID") or ""
    return re.sub(r"^(cse|session)_", "", sid) or socket.gethostname()


def chat_name(cid):
    return KNOWN_CHATS.get(cid, f"chat {cid}")


def now():
    return dt.datetime.now(dt.timezone.utc)


def iso(t=None):
    return (t or now()).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(ts):
    return dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def git(*args, check=True, input=None):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, input=input)
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip() or r.stdout.strip()}")
    return r


NET_ERR = re.compile(r"could not resolve|unable to access|connection|timed out|rpc failed|early eof|proxy|"
                     r"remote end hung up|temporarily unavailable|returned error: 5\d\d", re.I)


def net(*args):
    """A git network call with the 4 retries + backoff the repo's rules ask for; raises Refused if GitHub is out."""
    for wait in (0, 2, 4, 8, 16):
        time.sleep(wait)
        r = git(*args, check=False)
        if r.returncode == 0 or not NET_ERR.search(r.stderr):
            return r
    raise Refused(f"can't reach GitHub ({r.stderr.strip()[:160]}): NOT claimed, so don't spend. Try again in a minute.")


def fetch_ledger():
    r = net("fetch", "-q", "origin", f"+refs/heads/{BRANCH}:{REMOTE_REF}")
    if r.returncode and "couldn't find remote ref" not in r.stderr.lower():
        raise RuntimeError(r.stderr.strip())
    if r.returncode:  # branch not created yet
        git("update-ref", "-d", REMOTE_REF, check=False)
    head = git("rev-parse", "-q", "--verify", REMOTE_REF, check=False).stdout.strip()
    rows = []
    if head:
        text = git("show", f"{head}:{LEDGER}", check=False).stdout
        for line in text.splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return head, rows


def state(rows):
    """Last word per job: {job: row} (claim / done / release)."""
    last = {}
    for r in rows:
        last[r["job"]] = r
    return last


def voice_exists(key):
    """voice:<slug>:<lang> -> where it already exists (a commit on any branch, or files here), else None."""
    parts = key.split(":")
    if parts[0] != "voice" or len(parts) < 2:
        return None
    slug, lang = parts[1], (parts[2] if len(parts) > 2 else "en")
    rel = f"media/voice/{slug}/{lang}" if lang != "en" else f"media/voice/{slug}"
    files = sorted(p.name for p in (ROOT / rel).glob("*.wav"))
    if files:
        return f"{len(files)} file(s) already in this checkout ({rel}/)"
    net("fetch", "-q", "origin")  # every branch: the other chat may have made it on its own branch
    log = git("log", "--all", "-1", "--format=%h %cr: %s", "--", rel, check=False).stdout.strip()
    return f"commit {log}" if log else None


def check_free(key, last, again, take_over, me):
    row = last.get(key)
    if not row or row["act"] == "release":
        return
    who = chat_name(row["chat"]) + ("" if row["chat"] != me else " (this chat)")
    age_h = (now() - parse(row["t"])).total_seconds() / 3600
    if row["act"] == "done" and not again:
        raise Refused(f"{key} was already DONE by {who} {age_h:.1f} h ago ({row.get('credits', '?')} credits). "
                      f"Use theirs. Only for a real redo (a glitched line): claim {key} --again \"why\".")
    if row["act"] == "claim" and row["chat"] != me:
        if take_over and age_h >= TAKEOVER_H:
            return
        raise Refused(f"{key} is CLAIMED by {who} {age_h * 60:.0f} min ago (\"{row.get('what', '')}\"). Don't spend: "
                      f"message that chat or wait for it. (--take-over works only after {TAKEOVER_H} h.)")


def push_rows(new_rows, check):
    """Append rows to the ledger atomically: build a commit on the ledger head, push without force, retry on a race."""
    for _ in range(8):
        head, rows = fetch_ledger()
        check(state(rows))
        text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows + new_rows)
        blob = git("hash-object", "-w", "--stdin", input=text).stdout.strip()
        tree = git("mktree", input=f"100644 blob {blob}\t{LEDGER}\n").stdout.strip()
        msg = f"{new_rows[0]['act']} {', '.join(r['job'] for r in new_rows)} ({chat_name(new_rows[0]['chat'])})"
        commit = git("commit-tree", tree, *(["-p", head] if head else []), "-m", msg).stdout.strip()
        r = net("push", "--porcelain", "origin", f"{commit}:refs/heads/{BRANCH}")
        if r.returncode == 0:
            git("update-ref", REMOTE_REF, commit, check=False)
            return commit
        if not re.search(r"rejected|non-fast-forward|fetch first|stale info|already exists", r.stdout + r.stderr):
            raise Refused(f"push refused ({(r.stderr or r.stdout).strip()[:200]}): NOT claimed, don't spend.")
        time.sleep(0.5)  # someone else pushed first: re-read and re-check
    raise Refused("the ledger kept changing under us: NOT claimed, try again.")


def write_local(data):
    LOCAL.parent.mkdir(parents=True, exist_ok=True)
    LOCAL.write_text(json.dumps(data, indent=1))


def read_local():
    try:
        return json.loads(LOCAL.read_text())
    except (OSError, ValueError):
        return None


def cmd_claim(a):
    me, keys = chat_id(), [k.lower() for k in a.jobs]
    for k in keys:
        if not KEY_RE.match(k):
            raise Refused(f"bad job key {k!r}: use e.g. voice:<slug>:es")
    if not a.again:
        for k in keys:
            where = voice_exists(k)
            if where:
                raise Refused(f"{k}: the voice already exists ({where}). Use it. A real redo needs --again \"why\".")
    if a.project not in PROJECTS:
        raise Refused(f"--project must be one of {', '.join(PROJECTS)}")
    _, ledger_rows = fetch_ledger()
    extra = policy_check(a, keys, ledger_rows, policy())
    if a.credits > 0 and a.balance_now is None:
        raise Refused("a paid claim needs a fresh provider reading: run Everygen get_credit_balance now and pass its "
                      "remaining credits as --balance-now N (never an estimate)")
    rows = [{"t": iso(), "job": k, "act": "claim", "chat": me, "credits": a.credits, "what": a.what,
             "project": a.project, **extra, **({"balance_seen": a.balance_now} if a.balance_now is not None else {}),
             **({"again": a.again} if a.again else {})} for k in keys]

    def check(last):
        for k in keys:
            check_free(k, last, a.again, a.take_over, me)
        if a.credits > 0:
            reserved = sum(int(r.get("credits") or 0) for j, r in last.items() if r["act"] == "claim" and j not in keys)
            avail = a.balance_now - reserved - SAFETY_BUFFER
            if a.credits * len(keys) > avail:
                raise Refused(f"not enough verified credits: {a.balance_now} (provider, now) - {reserved} reserved by "
                              f"open claims (all projects) - {SAFETY_BUFFER} buffer = {avail} < {a.credits * len(keys)} "
                              "asked. Use a free method, wait for claims to close, or ask the owner (never buy credits).")
    push_rows(rows, check)
    local = read_local() or {}
    jobs = {j: v for j, v in (local.get("jobs") or {}).items()
            if (now() - parse(v)).total_seconds() < FRESH_MIN * 60}
    jobs.update({k: iso() for k in keys})
    write_local({"chat": me, "jobs": jobs})
    print(f"CLAIMED by {chat_name(me)}: {', '.join(keys)} (~{a.credits} credits). You may spend for the next "
          f"{FRESH_MIN} min. After: python -m studio.everygen_claim done {' '.join(keys)} --credits N --balance B")


def policy_check(a, keys, rows, pol):
    """Owner Nov 30: attribution, authorization, project limits, retry limits, no duplicate assets. Returns the fields
    recorded on the claim. Free claims (0 credits) only get the duplicate-asset check."""
    ck = content_key(getattr(a, "content", None), getattr(a, "model", None))
    if ck and not a.again:
        hits = [h for h in live_asset_hits(rows, ck) if h["job"] not in keys]
        if hits:
            h = hits[0]
            raise Refused(f"the same asset already exists or is being made: {h['job']} ({h['act']} by "
                          f"{chat_name(h['chat'])} at {h['t']}). Reuse it; a real redo needs --again \"why\".")
    rec = {**({"content_key": ck} if ck else {}), **({"model": a.model} if getattr(a, "model", None) else {})}
    if a.credits <= 0:
        return rec
    missing = [f"--{f}" for f in ("episode", "asset", "purpose", "justify") if not getattr(a, f, None)]
    if missing:
        raise Refused("a paid claim must say what it is for (owner Nov 30: attribute every generation, protect the "
                      f"remaining credits): add {', '.join(missing)} (purpose = {' | '.join(PURPOSES)}; justify = why a "
                      "free local tool won't do)")
    if a.purpose not in PURPOSES:
        raise Refused(f"--purpose must be one of {', '.join(PURPOSES)}")
    proj = (pol.get("projects") or {}).get(a.project, {})
    cap = proj.get("authorized_credits")
    if cap == 0 and not getattr(a, "authorization", None):
        raise Refused(f"{a.project} has no authorized paid budget ({proj.get('note', 'owner rule')}). Use a free local "
                      "method, or ask the owner and pass their words as --authorization \"<what the owner said, date>\".")
    if isinstance(cap, int) and cap > 0:
        owner_of = {r["job"]: r.get("project") for r in rows if r.get("act") == "claim"}
        since = proj.get("period_start", "")
        spent = sum(int(r.get("credits") or 0) for r in rows if r.get("act") in ("done", "failed", "external")
                    and (r.get("project") or owner_of.get(r["job"])) == a.project and r["t"] >= since)
        if spent + a.credits * len(keys) > cap:
            raise Refused(f"{a.project}'s authorized budget is {cap} credits since {since or 'the start'}; {spent} "
                          f"spent + {a.credits * len(keys)} asked would pass it. Ask the owner.")
    if a.again:
        max_redo = int(proj.get("max_redos_per_asset", pol.get("max_redos_per_asset", 1)))
        for k in keys:
            n = sum(1 for r in rows if r["job"] == k and r.get("act") == "claim" and r.get("again"))
            if n >= max_redo:
                raise Refused(f"{k} was already redone {n} time(s): the limit is {max_redo} per asset. Switch to a "
                              "free method or a different approach, or ask the owner.")
    return {**rec, "episode": a.episode, "asset": a.asset, "purpose": a.purpose, "justify": a.justify,
            **({"authorization": a.authorization} if getattr(a, "authorization", None) else {})}


def reconcile_row(rows, key, credits, balance):
    """After a paid job: what the balance should be from the claim's provider reading minus every spend logged since,
    vs what the provider says now. Returns the fields recorded on the done row."""
    claim = next((r for r in reversed(rows) if r["job"] == key and r["act"] == "claim"), None)
    if not claim or claim.get("balance_seen") is None:
        return {}
    since = [r for r in rows if (r.get("spent_at") or r["t"]) > claim["t"] and r["job"] != key
             and r["act"] in ("done", "failed", "external")]
    expected = int(claim["balance_seen"]) - sum(int(r.get("credits") or 0) for r in since) - credits
    return {"expected_balance": expected, "unexplained": expected - int(balance)}


def cmd_close(a, act):
    me, keys = chat_id(), [k.lower() for k in a.jobs]

    def mine(last):
        for k in keys:
            row = last.get(k)
            if not row or row["act"] != "claim":
                raise Refused(f"{k} has no open claim to mark {act}")
            if row["chat"] != me:
                raise Refused(f"{k} is claimed by {chat_name(row['chat'])}, not this chat")

    if act == "done" and a.credits > 0 and not str(a.balance).isdigit():
        raise Refused("a paid job needs the provider balance after it: read Everygen get_credit_balance and pass its "
                      "remaining credits as --balance N (owner Nov 30: reconcile after every paid operation)")
    recon = {}
    if act == "done" and a.credits > 0:
        _, ledger_rows = fetch_ledger()
        recon = reconcile_row(ledger_rows, keys[0], a.credits, int(a.balance)) if len(keys) == 1 else {}
    extra = ({"credits": a.credits, "balance": a.balance, **recon} if act == "done" else
             {"reason": a.reason, "credits": a.charged} if act == "failed" else {"reason": a.reason})
    push_rows([{"t": iso(), "job": k, "act": act, "chat": me, **extra} for k in keys], mine)
    local = read_local() or {}
    jobs = {j: v for j, v in (local.get("jobs") or {}).items() if j not in keys}
    if jobs:
        write_local({**local, "jobs": jobs})
    else:
        LOCAL.unlink(missing_ok=True)
    print(f"{act.upper()}: {', '.join(keys)}" + (f" ({a.credits} credits, balance {a.balance})" if act == "done" else ""))
    if recon:
        u = recon["unexplained"]
        print("RECONCILED: provider balance matches the ledger" if u == 0 else
              f"RECONCILE MISMATCH: the ledger expects {recon['expected_balance']}, the provider says {a.balance} "
              f"({'unlogged spend of ' + str(u) if u > 0 else str(-u) + ' more than expected'}). Find it before the next "
              "paid job (python -m studio.everygen_claim list; other projects' chats; python -m studio.credits show).")
    if act == "done":
        print("Log it in the Channel Map's Shared log and content/channels.md: "
              f"\"{dt.date.today()} · Vice Replay ({chat_name(me)}) · Everygen: {a.credits} credits for "
              f"{', '.join(keys)}. Balance after: {a.balance}.\"")
        if str(a.balance) in ("?", "", "None"):
            print("Balance not verified: read Everygen's get_credit_balance now and store it with "
                  "python -m studio.credits record --remaining <n> --purchased <n> --sub-remaining <n> (Phase 3: "
                  "never report an estimate as the balance).")
        elif str(a.balance).isdigit():  # a provider-reported number: keep it as a verified reading (studio/credits.py)
            snap = ROOT / "content" / "learn" / "credits.jsonl"
            snap.parent.mkdir(parents=True, exist_ok=True)
            with snap.open("a") as f:
                f.write(json.dumps({"t": iso(), "source": "everygen get_credit_balance", "remaining": int(a.balance),
                                    "note": f"reported with done {', '.join(keys)}"}) + "\n")


def cmd_external(a):
    """Phase 5 (Nov 26): What If Arena spent 10 credits outside this ledger; logging it keeps one shared truth."""
    if a.project not in PROJECTS:
        raise Refused(f"--project must be one of {', '.join(PROJECTS)}")
    rows = [{"t": iso(), "job": k.lower(), "act": "external", "chat": chat_id(), "credits": a.credits,
             "project": a.project, "reason": a.reason, "balance": a.balance,
             **({"spent_at": a.spent_at} if getattr(a, "spent_at", None) else {})} for k in a.jobs]
    push_rows(rows, lambda last: None)
    print(f"EXTERNAL spend logged: {a.credits} credits by {a.project} ({a.reason}); balance after {a.balance}")


def cmd_find(a):
    """Check before authorizing a generation: does this exact asset (or this voice) exist already?"""
    _, rows = fetch_ledger()
    ck = content_key(a.content, a.model)
    hits = live_asset_hits(rows, ck)
    for h in hits:
        print(f"EXISTS: {h['job']} ({h['act']} by {chat_name(h['chat'])} at {h['t']}): reuse it")
    for k in a.jobs or []:
        where = voice_exists(k.lower())
        if where:
            print(f"EXISTS: {k}: {where}")
    if not hits and not any(voice_exists(k.lower()) for k in (a.jobs or [])):
        print("not found: no claim/done row has this content key" + (" and no voice files exist" if a.jobs else ""))
    return 0


def cmd_list(_a):
    _, rows = fetch_ledger()
    last = state(rows)
    open_ = [r for r in last.values() if r["act"] == "claim"]
    print(f"Open claims ({len(open_)}):" if open_ else "Open claims: none")
    for r in open_:
        print(f"  {r['job']}  {chat_name(r['chat'])}  since {r['t']}  ~{r.get('credits', '?')} cr  {r.get('what', '')}")
    print("Last 10 done:")
    for r in [r for r in rows if r["act"] == "done"][-10:]:
        print(f"  {r['t']}  {r['job']}  {chat_name(r['chat'])}  {r.get('credits', '?')} cr  balance {r.get('balance', '?')}")


def cmd_hook(_a):
    """PreToolUse hook: exit 0 = allow, exit 2 = block (stderr goes back to the model)."""
    try:
        return _hook()
    except Exception as e:  # noqa: BLE001 - Dec 22 (audit OPS-2): a crash exits 1, which Claude Code does NOT block on
        sys.stderr.write(f"BLOCKED: the Everygen claim check failed ({type(e).__name__}: {e}); no claim = no spend.\n")
        return 2


def _hook():
    try:
        data = json.load(sys.stdin)
        tool = data.get("tool_name", "") if isinstance(data, dict) else ""
    except ValueError:
        tool = ""
    if tool and PURCHASE.match(tool):
        sys.stderr.write(f"BLOCKED: {tool} buys credits or changes the plan/billing. The owner decides that (Nov 30: "
                         "\"Do not purchase additional credits or upgrade subscriptions without authorization\"). "
                         "Tell the owner what you'd need and why instead.\n")
        return 2
    if tool and not is_paid(tool):
        return 0
    local, me = read_local(), chat_id()
    fresh = []
    if local and local.get("chat") == me:
        fresh = [j for j, t in (local.get("jobs") or {}).items() if (now() - parse(t)).total_seconds() < FRESH_MIN * 60]
    if fresh:
        return 0
    sys.stderr.write(
        f"BLOCKED: {tool or 'this Everygen call'} can spend shared credits (only the checked-free tools in "
        "studio/everygen_claim.py FREE run without a claim) and this chat holds no claim. All chats share one "
        "Everygen balance, and on Nov 24 two chats made the same voice twice. First run:\n"
        "  (read Everygen get_credit_balance first)\n"
        "  python -m studio.everygen_claim claim voice:<slug>:es --credits <n> --what \"<what>\" --balance-now <remaining>"
        " [--project what-if-arena|clipcircuit]\n"
        "If it says CLAIMED BY another chat or ALREADY DONE: don't spend, use theirs or message that chat. "
        "After spending: python -m studio.everygen_claim done <job> --credits <n> --balance <b>.\n")
    return 2


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("claim")
    c.add_argument("jobs", nargs="+")
    c.add_argument("--credits", type=int, required=True, help="estimated credits")
    c.add_argument("--what", required=True)
    c.add_argument("--again", default="", help="reason for a real redo of a job that is already done")
    c.add_argument("--take-over", action="store_true", help=f"take an open claim older than {TAKEOVER_H} h")
    c.add_argument("--balance-now", type=int, help="remaining credits Everygen's get_credit_balance just returned")
    c.add_argument("--project", default="vice-replay", help="vice-replay | what-if-arena | clipcircuit")
    c.add_argument("--episode", help="the video/post/series this asset is for (slug or title)")
    c.add_argument("--asset", help="what is made, e.g. 'Spanish voice seg1-5', 'thumbnail background'")
    c.add_argument("--purpose", help=" | ".join(PURPOSES))
    c.add_argument("--justify", help="why paid instead of a free local tool")
    c.add_argument("--authorization", help="the owner's words + date, when the project has no authorized paid budget")
    c.add_argument("--content", help="exact narration text or prompt: identical assets are refused (reuse them)")
    c.add_argument("--model", help="voice/model name, part of the asset key")
    d = sub.add_parser("done")
    d.add_argument("jobs", nargs="+")
    d.add_argument("--credits", type=int, required=True)
    d.add_argument("--balance", default="?")
    r = sub.add_parser("release")
    r.add_argument("jobs", nargs="+")
    r.add_argument("--reason", required=True)
    x = sub.add_parser("external", help="record a spend made outside this ledger (another project's chat), so the "
                                        "shared balance reconciles: external <job> --credits N --project P --reason ..")
    x.add_argument("jobs", nargs="+")
    x.add_argument("--credits", type=int, required=True)
    x.add_argument("--project", required=True)
    x.add_argument("--reason", required=True)
    x.add_argument("--balance", default="?")
    x.add_argument("--spent-at", dest="spent_at", help="when the credits actually left the account (UTC ISO, e.g. "
                   "2026-11-27T00:03:00Z); required for an older spend, or it is subtracted twice")
    f = sub.add_parser("failed", help="the provider call failed; --charged = credits it still took (0 if none)")
    f.add_argument("jobs", nargs="+")
    f.add_argument("--reason", required=True)
    f.add_argument("--charged", type=int, required=True)
    fd = sub.add_parser("find", help="before authorizing: does this asset already exist? find [voice:<slug>:<lang>] "
                                     "--content \"<text or prompt>\" [--model m]")
    fd.add_argument("jobs", nargs="*")
    fd.add_argument("--content", default="")
    fd.add_argument("--model", default="")
    sub.add_parser("list")
    sub.add_parser("hook")
    a = ap.parse_args(argv)
    if a.cmd in ("claim", "done", "failed", "external"):
        try:  # owner Nov 30: spending runs on the versioned decisions (works from a bare checkout too)
            sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
            from studio import decisions
            decisions.loaded()
        except Exception:  # noqa: BLE001 - a missing module never blocks closing a claim
            pass
    try:
        if a.cmd == "hook":
            return cmd_hook(a)
        {"claim": cmd_claim, "list": cmd_list, "find": cmd_find,
         "done": lambda x: cmd_close(x, "done"), "release": lambda x: cmd_close(x, "release"),
         "failed": lambda x: cmd_close(x, "failed"), "external": cmd_external}[a.cmd](a)
    except Refused as e:
        print(f"NOT CLAIMED: {e}" if a.cmd == "claim" else f"REFUSED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
