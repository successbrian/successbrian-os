---
name: anythingllm-conflict-audit
description: Audit AnythingLLM for stale info, queue conflicts for Brian.
version: 1.1.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM Conflict Audit

## Purpose
Regularly audit AnythingLLM knowledge base for stale or incorrect information that contradicts the current ecosystem reality. Identify conflicts and queue them for Brian's review via the ecosystem_central.public.questions table.

## When to Use
Run this audit periodically (e.g., weekly) or when significant ecosystem changes occur (hardware, agent count, architecture updates) to ensure AnythingLLM remains accurate.

## Procedure

### 1. Verify Current Ecosystem Reality
- **A2A Hub**: Confirm agent count and health.
  ```bash
  curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'
  ```
- **PostgreSQL**: Verify critical databases and tables exist (leads_db, knowledge_bridge, ecosystem_central.public.questions).
- **Profiles**: Count existing Hermes profiles (`ls ~/.hermes/profiles/`).
- **Hardware**: Confirm current standards (e.g., R730 floor, mini PC fleet, no DDR3 for 24/7 ops).

### 2. Search for Stale Patterns in AnythingLLM
Search the AnythingLLM workspace (focus on `collector/hotdir/workspace-files` and `storage/documents/custom-documents`) for patterns indicating outdated information:
- `R720` or `DDR3 server` (indicates pre-mini-PC-fleet thinking)
- `gamma-pipeline` or `mechanical dream` (obsolete components)
- `A2A only` (ignores knowledge_bridge)
- `no PostgreSQL` (contradicts current PostgreSQL-centric architecture)
- Retired agent names in old distill/dream files (e.g., `blog-specialist`, `dead-mlm`, `enrichment-specialist`, `gundry-followers`, `lead-enricher`, `seo-specialist`, `monetization-specialist`, `lead-capture-specialist`, `muncheye`, `daily-distill`, `daily-distill-prep`, `deal-desk-web`, `vera-enricher`, `vera-enricher-soul`)
- Stale gateway/fleet counts (e.g., `9/9 gateways UP`, `8/8 gateways UP`, `all 8 city scouts` when architecture has changed)
- Specific false claims (e.g., \"leads_db database DOES NOT EXIST\", \"enrichment-specialist\" as active agent)

For targeted audits (e.g., post-hardware-change or post-architecture-update), use specific pattern sets as directed. Example from 2026-09-03 audit:
  ```bash
  grep -rl \"R720|DDR3 server|gamma-pipeline|mechanical dream|A2A only|no PostgreSQL\" /home/successbrian/anything-llm/collector/hotdir/workspace-files/ --include=\"*.md\" 2>/dev/null | head -10
  ```

Use `grep -rl` with appropriate patterns, excluding `.processed` directories for primary audit.

### 3. Evaluate Each Flagged File
For each file matching a pattern:
- Read the file to understand the context.
- Compare the claim against the verified current reality.
- Determine if the information is:
  - **Stale**: Should be updated to reflect current state.
  - **Historical**: Accurate for past state but marked as such.
  - **Incorrect**: Never was correct (requires correction or removal).

### 4. Queue Conflicts for Brian
For each stale or incorrect finding, insert a question into `ecosystem_central.public.questions`:
```sql
INSERT INTO ecosystem_central.public.questions
    (question_text, source_agent, source_type, confidence_signal, routed_to, status, priority, context, created_at, updated_at, heartbeat_at)
VALUES
    ('AnythingLLM file [filename] says [old info]. Our system now [new reality]. Should I update or delete?',
     'altair', 'agent_uncertainty', 0.8, 'unrouted', 'open',
     CASE 'medium' WHEN 'low' THEN 30 WHEN 'medium' THEN 50 WHEN 'high' THEN 70 ELSE 50 END,
     to_jsonb('{"category": "maintenance", "priority_level": "medium", "target_agent": "brian", "context_note": "Conflict resolution"}'::text),
     now(), now(), now());
```
**⚠️ Schema Note (verified Sep 2026):** `ecosystem_central.public.questions` columns: `id, question_text, source_agent, source_type, confidence_signal, routed_to, status (default 'open'), priority (int 0-100), context (jsonb), answered_at, created_at, updated_at, heartbeat_at`. The `source_type` CHECK constraint accepts only: `agent_uncertainty`, `audience`, `pressing_issue`, `ecosystem_curiosity`, `brian`, `gemini`, `task_blocker`. Always use `'agent_uncertainty'` for audit-detected conflicts. Verify with `SELECT conname, consrc FROM pg_constraint WHERE conrelid = 'public.questions'::regclass AND contype = 'c';` before first insert in a session.

### 5. Deduplicate Before Inserting

Before inserting new questions, ALWAYS check what's already queued:

```sql
SELECT id, question_text FROM ecosystem_central.public.questions
WHERE question_text ILIKE '%pattern%' ORDER BY id;
```

**Do NOT insert duplicates.** If conflicts are already queued, note their status (open/answered) and report counts. This session (Sep 19) found ALL 22 architecture conflicts already queued — 11 still open. No new questions were needed.

Also cross-check for non-keyword gaps:

```sql
SELECT id, question_text FROM ecosystem_central.public.questions
WHERE question_text ILIKE '%ECOSYSTEM_ARCHITECTURE%' AND status='open';
```

The 6-pattern grep misses some stale claims (e.g., deprecated hardware roadmaps like AMD 7002P, retired training strategies like QLoQA retraining). The questions table catches what grep misses.

### 7. Document the Audit
- Write a dream entry via `psql` into `public.agent_dreams` (agent='altair', category='audit'):
  ```
  AnythingLLM conflict audit: X conflicts scanned, Y already queued, Z open.
  ```
- Write a second-brain entry (topic='AnythingLLM Conflict Audit', tags={anythingllm,conflict-audit,architecture})
- Post 2 entries to `public.knowledge_bridge` (target='all'): (1) findings, (2) protocol update
- Run SBOS intake: `python3 /home/agents/workspace/scripts/altair_intake.py all ...` (MUST use `python3` prefix — shell script execution fails)

## Escalation Rule

If >50% of flagged conflicts remain OPEN for >7 days → escalate to Brian as systemic triage failure. Report: count of open items, average age, and list of the oldest 3.

## Persistent Conflicts

Some files have unresolvable stale references despite multiple queued questions. The worst offenders as of Sep 19, 2026:
- `daily-distill-2026-08-17.md` — R720xD references flagged since Sep 1, STILL OPEN across 4 questions (#478, #487, #508, #527). File still exists.
- `ECOSYSTEM_ARCHITECTURE.md` — 3+ months stale (last updated Jun 15), 6+ open questions about agent count, Redis, DDR3 hardware. Unchanged despite daily identification.

Flag persistence in dream but don't delete files yourself — Brian decides on cleanup.

### 6. Follow Up
After Brian reviews the queued questions, take action on confirmed conflicts (update files, archive, or remove) and update the corresponding question_engine entries with answers.

## Pitfalls

- **Always verify table schemas before INSERTs** — Before writing to `public.second_brain` or `public.knowledge_bridge`, run `\d public.second_brain` and `\d public.knowledge_bridge` in psql. Column names differ from intuition: `second_brain.topic` (not `title`), `second_brain.verification` (not `verified`), `knowledge_bridge.source` (not `sender`), `knowledge_bridge.message` (not `content`). Wrong columns cause silent or erroring INSERTs. (Verified Sep 19, 2026.)
- **Overlooking .processed files**: Prioritize workspace-files; .processed contains historical audit records and duplicates.
- **Missing context**: Always verify claims against multiple sources (A2A, PostgreSQL, profile count) before queuing.
- **Incorrect priority**: Match priority to impact (e.g., agent count = medium, stale sync stub = low).
- **Failing to distinguish stale from historical**: Some outdated info is still valuable as a historical record; mark accordingly instead of updating.
- **Self-referential false positives**: `altair-dreams/` holds your own prior audit notes that quote stale patterns (e.g. \"gamma-pipeline\", \"housekeeper\", \"R720\"). A grep hit there is your own note, not a real conflict — exclude `altair-dreams/` from the scan, or if you do scan it, recognize that audit dream files are meta-documents ABOUT conflicts, not conflicts themselves.
- **\"Agents processed: N\" ≠ total fleet size**: The daily-distill header counts how many agents the distill actually rewrote, not how many exist. Do NOT flag it as a stale agent count; verify the real total against `agents/list` (currently 19 active).
- **False \"X DOES NOT EXIST\" claims**: Daily distills preserve bug-report phrasing (e.g. gotbackup's \"leads_db database DOES NOT EXIST\") that was a transient query bug at the time, not a durable fact. `leads_db` EXISTS — re-verify the DB directly before queuing, and treat \"DOES NOT EXIST\" hits as stale-but-fixable.
- **`source_type` must match check constraint enum**: The `questions.source_type` column has CHECK constraint accepting only: `agent_uncertainty`, `audience`, `pressing_issue`, `ecosystem_curiosity`, `brian`, `gemini`, `task_blocker`. Plain English descriptions like 'test', 'conflict', or 'maintenance' will fail with `check constraint \"questions_source_type_check\"` violation. Always use `'agent_uncertainty'` for audit-detected conflicts. Verify with `SELECT conname, consrc FROM pg_constraint WHERE conrelid = 'public.questions'::regclass AND contype = 'c';` before first insert in a session.
- **Direct psql works even when remote DB host is unreachable from cron**: When `100.118.53.47` hostnames fail (DNS or network from cron), `PGPASSWORD=memory_writer psql -h 127.0.0.1 -U memory_writer -d ecosystem_central` works — the local Postgres listener on 127.0.0.1 accepts connections even when 100.118.x.x hostnames don't resolve. Verify both before declaring the DB dead.
- **Accurate \"DOES NOT EXIST\" ≠ conflict**: A note that says \"X TABLE DOES NOT EXIST\" can be CORRECT (e.g. `real_estate_ga_verified` genuinely absent from all 20 DBs — verified 2026-09-02). Re-verify against the live DB before flagging; an accurate absence note is a pipeline GAP (queue as category=infrastructure), not a stale-info conflict.
- **Daily-distill files are a prime source of stale agent names**: Old `daily-distill-*.md` files enumerate every agent by name. When agents are retired or renamed, these files become rosters of non-existent agents. Always grep daily-distill files for retired agent names (blog-specialist, dead-mlm, enrichment-specialist, gundry-followers, lead-enricher, seo-specialist, monetization-specialist, lead-capture-specialist, muncheye, daily-distill, daily-distill-prep, deal-desk-web, vera-enricher, vera-enricher-soul) and flag any matches.
- **Stale gateway counts**: Old ecosystem-knowledge and daily-distill files often claim exact gateway counts like \"9/9 gateways UP\" or \"8/8 gateways UP\" for specific agents. When the underlying architecture changes (e.g., oliabo-lead's scout gateway structure), these counts become stale even if the file is otherwise accurate. Verify current gateway topology before queuing.
- **`action_items.issue_id` is varchar with an FK to `altair.issues.issue_id`, NOT `questions.id`**: inserting a `questions` id (e.g. '472') into `action_items.issue_id` violates `action_items_issue_id_fkey`. Use `NULL` for issue_id (most rows do) and reference the question id inside the `action` text instead. `questions` and `altair.issues` are separate id spaces.
- **`psql -t` does NOT suppress the \"INSERT 0 1\" command tag**: `-t`/`--tuples-only` drops column headers + the \"(N rows)\" footer but leaves the command status line. Capturing `RETURNING id` via `$(psql -tAc \"...\")` leaks the trailing \"INSERT 0 1\" into the shell var. Add `-q` (e.g. `-qtAc`) or use `\gset`/a temp `.sql` file. This leaked a stray \"INSERT 0 1\" into an outbox message on 2026-09-02.

## Verification
- Confirm new questions appear in `ecosystem_central.public.questions`.
- Check that the dream file was created.
- Verify SBOS action item was inserted.
- Ensure A2A message was sent (check logs or send a test message).

## References
- See `references/anythingllm-conflict-audit-procedure.md` for detailed command examples and output samples.
- See `templates/conflict-question-template.sql` for a reusable question insertion template.
- See `references/anythingllm-conflict-audit-2026-08-30.md` for details of the Aug 30, 2026 audit session.
- See `references/anythingllm-conflict-audit-2026-08-31-update.md` for details of the Aug 31, 2026 schema migration and fix.
- See `references/anythingllm-conflict-audit-2026-09-01.md` for the Sep 1, 2026 audit (new-pattern scan + verified write paths + dollar-quoting note).
- See `references/anythingllm-conflict-audit-2026-09-07.md` for the Sep 7, 2026 audit (retired agent names + stale gateway counts).
See `references/empty-scan-handling.md` for what to do when a grep scan returns 0 files but prior conflicts remain open (Sep 18, 2026 pattern).
See `references/anythingllm-conflict-audit-2026-09-19.md` for details of the Sep 19, 2026 audit (deduplication findings, keyword grep gaps, schema verification pitfalls).