# Cross-System Bus + Heartbeat-Recovery Pattern — Session Reference (Aug 27 2026)

The class-level SKILL.md captures the patterns (knowledge_bridge as bus,
deep_research_bus, research-broadcaster, etc.). This reference captures
the **specific session** that extended those patterns into a full
cross-system loop with the heartbeat-recovery verdict Gemini returned,
plus concrete file paths, queries, and the recovery state at end of
session.

## What Was Added This Session

Three new no-agent crons that wire the question/research loop to the rest of the live ecosystem:

| Component | Path | Cron | Mode |
|-----------|------|------|------|
| Bridge → deep_research_ideas hook | `~/.hermes/scripts/fleet-research-hook.py` | every 5m | no-agent |
| Outcome → broadcast hook | `~/.hermes/scripts/research-broadcaster.py` | every 15m | no-agent |
| Question router | `~/.hermes/scripts/question_loop.py` | every 15m | no-agent |
| Intel scraper (RSS → scored → questions) | `~/.hermes/scripts/intel-scraper.py` | every 4h (240m) | no-agent |
| Cross-system broadcaster (SBOS + ALLM + n8n + sb_os) | `~/.hermes/scripts/cross-system-broadcaster.py` | every 5m | no-agent |
| Question CLI (humans/agents submit) | `~/.hermes/scripts/ask.py` | on-demand | manual |

The skill `contribute-research-idea` documents the bridge-as-queue pattern.
The skill `question-loop` documents the unified uncertainty intake. The
skill `ask-the-loop` documents the CLI wrapper.

## Tables Added Or Modified This Session

| Table | Owner | Notes |
|-------|-------|-------|
| `public.questions` (new) | postgres | confidence_signal + source_type → routed_to; heartbeat_at + claimed_by columns added for crash recovery |
| `public.intel_seen` (new) | altair | sha256 hash dedup for RSS-scraped items, scoring rule applied |
| `public.deep_research_ideas` | altair (existing) | now also accepts `qloop:<agent>` as submitted_by for question-spawned research |
| `public.tasks` | successbrian (existing) | `worker_type=NULL` for brian-routed questions (brian is a human) |
| `public.activity_log` (in `sb_os` DB) | anythingllm | cross-system broadcaster writes here on every tick |

All 8 agent DB users (altair, memory_writer, successbrian, meghan_alpha,
dealsdesk, vera, lyra, oliabo_lead, brian) have INSERT+SELECT+UPDATE on
`public.questions` + USAGE on `questions_id_seq`. Granted by postgres
once; no agent can self-grant.

## Heartbeat-Recovery Pattern (Gemini Architectural Verdict, Aug 27 2026)

The `question_loop.py` reap function was changed from 24h wallclock to
**15min heartbeat-based recovery**, and two new columns
(`heartbeat_at TIMESTAMPTZ`, `claimed_by TEXT`) were added to
`public.questions` to support it.

**Why:** the 24h reap was too late — a stuck research-idea spawned from
a question could sit in `status='researching'` for a full day, blocking
the picker. The heartbeat model lets a stuck question get re-routed
after 15min of no progress, while a healthy in-flight question that
updates its heartbeat never trips the reap.

**Implementation (live, verified):**

```sql
-- Schema change (postgres superuser required)
ALTER TABLE public.questions
ADD COLUMN IF NOT EXISTS heartbeat_at TIMESTAMPTZ DEFAULT now(),
ADD COLUMN IF NOT EXISTS claimed_by TEXT;
```

```python
# question_loop.py reap block (Gemini verdict)
cur.execute("""
    SELECT id, source_agent, question_text, routed_to, heartbeat_at
    FROM public.questions
    WHERE status = 'researching'
      AND (heartbeat_at IS NULL OR heartbeat_at < now() - interval '15 minutes');
""")
stuck = cur.fetchall()
if stuck:
    # ... push KB notification ...
    cur.execute("""
        UPDATE public.questions
        SET status = 'open', heartbeat_at = now(), claimed_by = NULL, updated_at = now()
        WHERE status = 'researching'
          AND (heartbeat_at IS NULL OR heartbeat_at < now() - interval '15 minutes');
    """)
```

**Pattern, generalized:** any long-running task queue should have a
`heartbeat_at TIMESTAMPTZ` column that gets updated while the task is
alive. A supervisor (the cron itself, or a dedicated heartbeat-watcher)
reaps tasks with stale heartbeats. This is the outbox-pattern complement
for the heartbeat side of agent reliability.

## Gemini Verdict Captures (Aug 27 2026)

Brian's Gemini round returned 5 architectural verdicts. All 5 are
captured in `public.questions` with `source_agent='gemini'`. Each routes
via the question loop (verdict #1, #3, #4 → self_research; #2, #5 →
archive because the codebase already matches the verdict). The full
verdicts are also in MEMORY.md.

| # | Verdict | Implementation status |
|---|---------|------------------------|
| 1 | NO FDW/cross-DB sync — consolidate into schemas | captured as research idea #120, scheduled for next session |
| 2 | Pair pg_notify with transactional outbox (bus.events + AFTER INSERT trigger pg_notifies row id) | research idea #121, partial — broadcaster already uses pg_notify for SBOS but no outbox table yet |
| 3 | Agent conf >0.85 unreliable — calibrate via Verified Facts / Total Claims | research idea #122, not yet implemented |
| 4 | Never write AnythingLLM DB via FDW — use POST /api/v1/workspaces/{slug}/documents | ALREADY correct — cross-system-broadcaster uses REST; verdict #20 archived |
| 5 | heartbeat_at + 15min supervisor reset for stuck tasks | IMPLEMENTED this session, verified |

## Cross-System Broadcaster — End-to-End

`cross-system-broadcaster.py` writes research outcomes and brian-routed
questions to four live systems. **Verified at end of session:**

| System | Mechanism | Verified by |
|--------|-----------|-------------|
| SBOS urgent listener | `pg_notify('urgent_action_channel', json_payload)` from a fresh autocommit connection | 2 fires recorded in `sb_os.public.activity_log` |
| AnythingLLM | POST `/api/v1/workspaces/ecosystem-brain/documents` with bearer token | 0 (API key not set, gated off by design) |
| n8n webhook | POST to `http://localhost:5678/webhook/<name>` | workflow JSON ready at `/home/successbrian/workspace/n8n/altair-intel-webhook.json`, must be imported manually in n8n UI |
| `sb_os.activity_log` | INSERT with `action`/`target_type`/`target_id`/`metadata` (NOT `action_type` — the real column is `action`) | 3+ rows per broadcaster tick |

**Idempotency:** the broadcaster checks `knowledge_bridge` for prior
fire records (`source_agent='altair-cross-system-broadcaster'` matching
the action) before re-firing. Re-runs in the same 15min window produce
zero net side effects. The KB tag acts as a "done" marker — same
idempotent-actor pattern as fleet-research-hook and
research-broadcaster.

**Live counts at end of session:** 5 sbos activity_log rows, 2 KB
fire records, 0 ALLM (no key), 0 n8n (workflow not yet imported).

## Idempotent-Actor Pattern (recurring design)

Three different no-agent scripts in this session all use the same
idempotency pattern. Worth documenting because the pattern repeats:

```python
# 1. Compute a deterministic action_id from inputs (hash)
action_id = hashlib.sha256(f"{source_id}|{message}".encode()).hexdigest()[:16]

# 2. Before acting, check if it's been done
cur.execute("""
    SELECT 1 FROM knowledge_bridge
    WHERE source_agent = %s
      AND message LIKE %s  -- contains the action_id tag
    LIMIT 1;
""", (THIS_AGENT, f"%{action_id}%"))
if cur.fetchone():
    return  # already done, skip

# 3. Act
do_the_thing()

# 4. Mark done by writing the action_id back to the same table
cur.execute("""
    INSERT INTO knowledge_bridge (target_agent, source_agent, message)
    VALUES ('all', THIS_AGENT, f"[action_id={action_id}] did X");
""")
```

Three implementations:
- `fleet-research-hook.py` — checks `message LIKE '%[consumed -> research-idea-id=%'` per bridge row before processing
- `research-broadcaster.py` — appends `[BROADCAST id=YYYYMMDD]` tag to `deep_research_ideas.outcome` after pushing to KB
- `cross-system-broadcaster.py` — checks KB for prior fire records before firing SBOS/ALLM/n8n

The pattern is: **idempotency lives in the data, not in the script**.
Re-running the cron is always safe because the data itself records
what's been done.

## Pitfalls Fixed In This Session (added to existing lists)

1. **Shell `$N` in SQL.** Bash heredoc eats `$N` in INSERTs. Use
   `psql -f /tmp/file.sql` with single-quoted heredoc, or Python with
   `%s` parameter binding. The fleet-research-hook.py rewrite from bash
   to Python fixed this.

2. **Source-type vs routed_to confusion.** `source_type='brian'` does
   NOT mean "route to brian" — it means "this is the type of question
   that goes to brian." Routing logic is in the loop. The question_loop
   must check `source_type` AFTER the explicit `routed_to` override,
   and force-route on `source_type IN ('brian', 'gemini')` before
   falling back to confidence.

3. **`worker_type='brian_decision'` does NOT exist** in
   `public.delegation_worker_types`. The brian-routed task must use
   `worker_type=NULL`. Tasks have a FK to
   `delegation_worker_types(worker_type)`, and a non-NULL value not in
   that table fails the FK constraint. This burned a question_loop run
   on Aug 27.

4. **`sb_os.activity_log` column is `action` not `action_type`.** The
   real schema has `agent_id` (FK to `agents`), `action`, `target_type`,
   `target_id`, `metadata` (JSONB), `created_at`. Also `target_id` is
   NOT NULL — must provide `target_type='system'`,
   `target_id='00000000-0000-0000-0000-000000000000'` when there's no
   real target. The cross-system-broadcaster first run failed on this.

5. **CLI `hermes cron` not `hermes cronjob`.** The assistant tool is
   `cronjob` but the CLI is `hermes cron`. Same data, different
   commands. `hermes cron list` is TUI-formatted, not JSON — grep the
   12-line block after the name to parse programmatically.

6. **`information_schema.table_privileges` misses role-granted
   privileges.** The reliable display is `psql -tAc "\dp <table>"`. A
   verification script that uses information_schema can show "missing
   grants" that are actually present.

7. **Cron `script=` path must be relative to `~/.hermes/scripts/`.** The
   `hermes cron` tool refuses absolute paths. Copy or symlink the
   workspace script into `~/.hermes/scripts/` first. The cron doesn't
   run the workspace copy — only the hermes copy. Drift between the
   two is a real failure mode.

## Related Skills To Load Together

- `contribute-research-idea` — for agents submitting via the bridge
- `question-loop` — for agents routing by confidence_signal + source_type
- `ask-the-loop` — for the CLI wrapper (humans and agents)
- `intelligence-scouting` — for the RSS scraper pattern (intel-scraper is a concrete instance)
- `ecosystem-orchestration` — for general fleet coordination
- `n8n-workflow-management` — for the n8n workflow import side
- `anythingllm-ecosystem-integration` — for the ALLM REST write side
