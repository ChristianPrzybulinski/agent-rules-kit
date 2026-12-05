---
description: Start a session; load only for this session mode.
kind: detail
---

# Start a session

- Resolve the project profile first (`project-profile.md`): `project` and `stacks`; reuse a still-valid resolution as that reference specifies and runs the kit tools by the names its § 3 gives.
- When the outcome sentence (`AGENTS.md` § Session) cannot be written, ask before proceeding.
- When `AGENTS.md` § Work loop calls for a plan, propose planning mode before editing; once a plan is approved, execute it without reopening it.
- Before the first edit in a worktree or folder that a state or handoff file describes, read that file's top line `Writer: <session id> since <YYYY-MM-DD HH:MM>`. A line naming another session that is still running means stop and ask the user; never write beside it. Otherwise add the line before the first edit and remove it at close or handoff.
- Keep follow-ups, and each decision or correction with its reason when it settles, in the issue, PR or handoff record, not conversational memory.
- Owner-review autonomy (`AGENTS.md` § Boundaries): write the record before the act, where the owner will look: a PR comment for an act on a PR (label, merge, `Files` widening), the session's STATE file for a host, config or session act, and one `OWNER-TODO.md` line for what the owner must check or undo. The record names the act, the reason, the evidence (head SHA, command and result) and the way back. Before an act that cannot be undone (a deletion, a history rewrite, an applied migration), keep a way back first: a dated backup, a tag or a branch. At batch end or close, list every such act in one "decisions to review" section; a wrong act becomes a fix or revert PR, never a silent undo.
- Exhausted-session signals: rereading already-read files, compressed context, an outcome already delivered, new unrelated requests, or roughly two hours of work. Suggest the handoff mode and a new session; continue only if the user chooses to.
- A second human joins the backlog: apply the condition → action rules in `two-humans.md`.
- Match the agent tier: suggest a smaller tier for a mechanical one- or two-file task with no decision or investigation; keep the current tier for architecture, investigation or risk.
- Close explicitly: run the review mode for the evidence summary and optional kit proposal; when work is pending or transferring to another agent, point to the issue or PR that records its state, and run the handoff mode only when none does.
