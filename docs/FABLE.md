# Fable consultant (owner Dec 2, "URGENT — RESOURCE CONSERVATION AND FABLE ASSISTANCE")

Session: "Fable — Advanced Research, Engineering and Problem Solving", session_01CJRsWRuw8o7NKExFkqbLTQ, model
claude-fable-5-2, created idle (no prompt) by the main chat on Dec 2. Fable usage counts against the SAME weekly
allowance as every other model: it is used only when it saves repeated attempts elsewhere.

**Status Dec 7: ARCHIVED (owner sidebar cleanup).** Dec 2-7 it received 0 tasks (content/learn/fable-tasks.jsonl has none, no claude/fable-* branch); its only turn was a Dec 5 log-only message that loaded ~119K tokens of context for nothing. To assign a real FABLE task: `unarchive_session session_01CJRsWRuw8o7NKExFkqbLTQ` first, then the steps below. Never send it log-only or FYI messages.

**When:** only a genuine blocker after ordinary debugging (logs, a failing test, a minimal repro): complex engineering
failures, root causes cheaper models couldn't find, architecture/security/reliability decisions, hard optimization,
animation choreography (What If Arena, assigned only by its own chat). Never: monitoring, research, captions,
scheduling, reports, holiday content, SEO, reserves, routine fixes.

**How (no new platform):**
1. The main chat (or the What If Arena chat for its repo) appends a line to content/learn/fable-tasks.jsonl:
   {"id":"FABLE-<n>","at","from","problem","files":[...],"current","failures","tried","requirements","deliverable",
    "acceptance","budget":"one pass; read only the listed files","status":"assigned"}
   then sends ONE send_message to the Fable session: "FABLE-<n>: read content/learn/fable-tasks.jsonl (git pull)".
2. Fable reads only the listed files, works on branch claude/fable-<n>, pushes that branch only, appends a result line
   {"id","status":"done|blocked","finding","patch_branch","tests_run"} and replies by send_message to the sender.
3. The main chat reviews, applies through the normal gates (studio.release), and records whether it helped
   ("useful": yes/no) in the same file. Fable never deploys, publishes, uploads, schedules or spends.
Conflicts: a task's files are owned by the assignee until its result line; nobody edits them meanwhile.
