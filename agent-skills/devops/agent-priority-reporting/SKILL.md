---
name: agent-priority-reporting
description: Report to Brian one issue at a time, 80%+ creates SBOS task.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Agent Priority Reporting

## Pattern (autonomy mandate, Brian 2026-09-12)

This SUPERSEDES the older 80% threshold. Brian's explicit autonomy mandate:

- **90%+ confidence** → **DO IT immediately.** Do not ask. Execute the fix/change/build now, then report what you did.
- **<90% confidence** → Do NOT do it. Record it as an SBOS task with `notes` containing the literal flag `'not 90% sure'`, then RESEARCH it during heartbeats to push confidence above 90%. Once above 90%, execute autonomously and mark the task done.
- **50-79%** → Research more or compile Gemini Pro questions for Brian.
- **<50%** → Flag uncertainty, propose next step.

The heartbeat research loop (encoded in HEARTBEAT.md section 0): every heartbeat, query for
`notes ILIKE '%not 90% sure%'` open tasks, spend a few minutes researching each, promote
above-90% items to "do now" and leave the rest flagged with a new finding appended.

**Distinguish "not 90% sure" from "blocked/waiting":** a `not 90% sure` task is researchable —
it needs evidence, not permission. Keep researching it autonomously. Do not leave it pending
and idle; each heartbeat should either advance it or add a finding.

## Brian's Rules

- ONE issue at a time (rejects batched reports)
- Always state confidence level
- "do it" → execute immediately without re-asking
- "one at a time" → queue remaining items
- Rejects volume as success — completeness matters
- **"be more autonomous" → execute already-approved and reversible/internal work without asking; never infer permission for explicit opt-in actions**
- **Explicit opt-in boundary:** do not set up, enable, or start email outreach unless Brian explicitly says "start email outreach." Verification, readiness checks, and dry-runs are allowed; deployment and sends are not.
- **"stop" or "do not do X" → stop immediately and do not repeat the action**
- If a mandated preflight command or path is missing, report it immediately, search only for a current valid replacement, and never silently skip the preflight

## SBOS Task Creation

```sql
INSERT INTO successbrian_os.tasks (title, description, goal_id, project_id, priority, status, assigned_to, assigned_by)
VALUES ('Short title', 'Detail + confidence', 1, 1, 'high', 'pending', 'altair', 'altair');
```

## Action Item Creation

```sql
INSERT INTO public.action_items (description, domain, priority, worker_type, status)
VALUES ('What needs doing', 'domain', 'high', 'altair', 'pending');
```

## Report Format

"I'm [XX]% sure about [finding]. [Evidence]. [Action taken or proposed next step]."

## Pitfalls

- **DO NOT dump raw SQL/query output to Brian** — summarize concisely. If a query returns >1000 chars of data, extract the KEY findings and present those. Brian wants "what changed, what's broken, what needs his decision" — not full table dumps. Write the full data to the DB (second_brain, etc.); Brian's screen gets a short summary. (Sep 19 session: 59,679 chars of second_brain SQL output produced instead of a concise report — this is the pattern to avoid.)
- **SSH to Alpha (100.118.53.47) requires explicit timeout** — without `-o ConnectTimeout=10` or a short foreground timeout, SSH will hang indefinitely. Always set ConnectTimeout on SSH calls to Alpha in cron/foreground contexts.
- **Report one issue at a time** — batch reporting violates Brian's autonomy mandate.
- **Stale DB warning** — `agent_fallback_providers` table does NOT auto-sync with profile configs (DeepSeek deprovisioning left 9 agents showing DS priority-1). Catalog (`~/.hermes/shared/llm_fallback_catalog.json`) is authoritative; the DB is not.
- **deepseek_balance_monitor.py false positive** — reports "Valid DeepSeek credential present" if `.env` contains ANY non-empty DEEPSEEK_API_KEY including masked keys like `sk-276...ed97`. Cross-check with catalog `deepseek.available` before trusting.
