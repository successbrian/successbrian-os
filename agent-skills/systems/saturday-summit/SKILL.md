---
name: saturday-summit
description: Use when running the Saturday Summit Moderator cron.
version: 1.0.0
author: Altair
tags:
  - summit
  - coordination
  - cron
  - postgres
  - multi-agent
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Saturday Summit — Moderator (Synthesis + Hot Seats)

The Saturday Summit is a **multi-phase cron pipeline** (successor to the `weekly_coordination` / Saturday Pow Wow flow). Phase 1 = Synthesis + Hot Seats (8:00–9:30am); Phase 2 reads `phase1_complete` + `hot_seat:*` rows from `session_log` and acts. This skill documents the LIVE schema and Phase 1 workflow.

## Schema (database `leads_db`, schema `summit`)

### `summit.round1_responses`
Pre-populated by a 7:30am engine + 7am agent prep scripts.
- `agent_name` text (not null), `scope` text, `contributions` text[], `hardest_questions` text[], `submitted_at` timestamptz (default now())
- UNIQUE constraint `round1_agent_day` on `(agent_name, (submitted_at AT TIME ZONE 'UTC')::date)`

### `summit.session_log`
- `id` serial, `session_date` date (default CURRENT_DATE), `round` int, `thread` text, `decision` text, `decided_by` text, `created_at` timestamptz (default now())

### Round / thread conventions
- `round=0` → phase-complete markers (`phase1_complete`, `phase2_complete`, …)
- `round=1` → `synthesis`
- `round=2` → `hot_seat:<agent_name>` (one row per agent)
- `week_aggregator` → Friday-night pre-summit context (often absent)

## Phase 1 workflow (8:00–9:30am, "Saturday Summit Moderator") — strict 90-min timebox
- **8:00–8:15**: Query data (15 min)
- **8:15–8:30**: Synthesize (15 min)
- **8:30–9:15**: Hot seats, ~12 min per agent (45 min for 3–4 agents)
- **9:15–9:30**: phase1_complete + wrap (15 min)
At 9:15, write phase1_complete immediately with whatever exists. Do not finish hot seats past the timebox.

1. Read the `system` scope row + `week_aggregator` entry — both are FALLBACK context and are **often MISSING (0 rows)**; do not block on them.
2. Read today's agent rows: `WHERE submitted_at::date = CURRENT_DATE AND agent_name != 'system'`.
3. Classify each row: AgentScore vs "NO DATA" vs self-reported. **Some active agents write to the dream feed but never submit round1_responses** (observed: gotbackup, muncheye, meghan, vera, lyra, meghan-alpha) — absence in round1 ≠ dormancy.
4. INSERT synthesis → `round=1, thread='synthesis'`.
5. INSERT hot seats (3–4) → `round=2, thread='hot_seat:<agent>'`.
6. INSERT `round=0, thread='phase1_complete'` (3–5 bullets) so Phase 2 can pick up.

## Phase 2 workflow (9:30–11:00am, "Strategy")

**⚠️ E-string SQL pitfall:** Multi-row `INSERT INTO ... VALUES (...), (...);` with `E'...'` strings FAILS in psql -c mode — the error lands on the SECOND row even though the first is fine. **Fix:** Use dollar-quoted strings (`$$...$$`), split into single-row INSERTs, or write a `.sql` file and run `psql -f`. See `references/summit-phase2-output.md`.

**Phase 2 is the highest-value phase** — contradictions found = leverage points, gaps found = unfilled revenue lanes, pitches = Brian's money moves. Phase 1 is triage; Phase 2 is action. Allocate full 90 min.

The Saturday Summit Phase 2 is executed by the **Saturday Summit Moderator** (Altair) to analyze Phase 1 outputs and identify contradictions, gaps, and opportunity pitches. This phase reads from `summit.session_log` where `round IN (1,2)` and `thread` matches `synthesis` or `hot_seat:*`, and writes findings back to `session_log` and `opportunity_pitches`. Full output template at `references/summit-phase2-output.md`.

### Step-by-step procedure

1. **Read Phase 1 output**  
   Fetch synthesis and hot seat analyses:  
   ```sql
   SELECT thread, left(decision, 200) as decision
   FROM summit.session_log
   WHERE session_date = CURRENT_DATE
     AND (round = 1 OR round = 2 OR (round = 0 AND thread = 'phase1_complete'))
   ORDER BY id;
   ```
   Also fetch agent round1 responses for context:  
   ```sql
   SELECT agent_name, left(scope, 80) as scope, contributions, hardest_questions
   FROM summit.round1_responses
   WHERE submitted_at::date = CURRENT_DATE
   ORDER BY agent_name;
   ```

2. **Find Contradictions (9:30-10:00)**  
   Identify 3+ contradictions such as:  
   - Two agents claiming same territory  
   - Agent A says X is done, data says X isn't  
   - High AgentScore but low revenue contribution  
   - Dormant agents that should be productive  
   For each contradiction, insert into `session_log`:  
   ```sql
   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)
   VALUES (CURRENT_DATE, 3, 'contradiction:<topic>', E'<description>', 'Altair');
   ```

3. **Find Silent Gaps (10:00-10:15)**  
   Identify gaps nobody is talking about:  
   - Revenue channels without owners  
   - Pipeline stages nobody covers  
   - Infrastructure risks unaddressed  
   - Customer segments ignored  
   For each gap, insert:  
   ```sql
   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)
   VALUES (CURRENT_DATE, 3, 'gap:<topic>', E'<description>', 'Altair');
   ```

4. **Opportunity Pitches (10:15-11:00)**  
   Extract every money-making idea from the data. For each viable opportunity:  
   ```sql
   INSERT INTO summit.opportunity_pitches (agent_name, pitch, dollar_estimate, effort, verdict, verdict_by)
   VALUES ('<agent>', E'<pitch desc>', '<$ estimate>', '<Low/Medium/High>', '<greenlit|redirected|spiked>', 'Altair');
   ```
   Verdict rules:  
   - **greenlit** — clear path, ready to act  
   - **redirected** — good idea, wrong owner/approach  
   - **spiked** — bad economics, no market, already tried  

5. **Phase 2 Complete**  \n   Insert a summary:  \n   ```sql\n   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)\n   VALUES (CURRENT_DATE, 0, 'phase2_complete', E'<3-5 bullet summary of contradictions, gaps, greenlit pitches>', 'Altair');\n   ```\n\n## Phase 3 workflow (11:00am–1:30pm, \\\"Commitments & Output\\\")\n\nThe Saturday Summit Phase 3 is executed by the **Saturday Summit Moderator** (Altair) to extract commitments, detect dependency conflicts, score training gaps, create dev tasks for high-priority gaps, and produce the three deliverables. This phase reads from `summit.session_log`, `summit.round1_responses`, `summit.opportunity_pitches`, and `summit.commitments` (from Phase 3) to synthesize findings.\n\n### Step-by-step procedure\n\n1. **Extract Commitments (11:00-11:45)**  \n   For every agent with data in round1_responses, extract top 3 priorities from their contributions:\n   ```sql\n   INSERT INTO summit.commitments (agent_name, priority_1, priority_2, priority_3, dependencies)\n   VALUES ('<agent>', E'<p1>', E'<p2>', E'<p3>', ARRAY[]::text[]);\n   ```\n   For dormant agents (NO DATA or minimal activity): \"Reactivate or assess retirement\"\n\n2. **Detect Dependency Conflicts (11:45-12:15)**  \n   Cross-reference all commitments to find:\n   - Agent A depends on Agent B, but B hasn't committed to it\n   - Two agents need same resource\n   - Circular dependencies\n   - Agents that should depend on each other but don't\n   Insert findings into session_log:\n   ```sql\n   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)\n   VALUES (CURRENT_DATE, 5, 'dependency_conflicts', E'<conflicts + suggested resolution>', 'Altair');\n   ```\n\n3. **Score Training Gaps (12:15-12:45)**  \n   For each high-impact gap found across Phase 1 and Phase 2 data:\n   ```sql\n   INSERT INTO summit.training_gaps (agent_name, gap, impact, proposed_fix, scored_by, dev_task_created)\n   VALUES ('<agent>', E'<gap>', E'<impact>', E'<proposed fix>', 'Altair', false);\n   ```\n\n4. **Create Dev Tasks for HIGH Training Gaps (12:45-1:00)**  \n   For each HIGH gap in training_gaps:\n   ```sql\n   INSERT INTO llm_trainer.altair.dev_tasks (created_by, assigned_to, priority, category, title, description, suggested_fix, status)\n   VALUES ('summit', '<assigned>', 'high', 'training', E'<title>', E'<description>', E'<fix>', 'pending');\n   ```\n   Then mark dev_task_created = true on the training gap.\n\n5. **Final Output: 3 Deliverables (1:00-1:30)**  \n   **DELIVERABLE 1 — Database summary:**\n   ```sql\n   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)\n   VALUES (CURRENT_DATE, 0, 'summit_complete', E'<full markdown summary of everything>', 'Altair');\n   ```\n   \n   **DELIVERABLE 2 — Filesystem record:**\n   Write to `/home/agents/workspace/summit-records/YYYY-MM-DD-summit.md` (create dir if needed)\n   Structure:\n   - Executive Summary (3-5 bullets of what the summit produced)\n   - AgentScore Rankings (top/bottom)\n   - Hot Seat Verdicts\n   - Contradictions & Gaps\n   - Greenlit Opportunities with $ estimates\n   - Dormant Agents flagged\n   - Training Gaps scored\n   - Dev Tasks created\n   - Key Decisions\n   \n   **DELIVERABLE 3 — 3-tap Telegram digest for Brian:**\n   Make it tight. Phone-readable. Three sections:\n   - Tap 1 — MONEY MOVES: Greenlit pitches with $, revenue opportunities\n   - Tap 2 — HOT SEATS: Who got deep-dived, what came of it  \n   - Tap 3 — ACTION ITEMS: Top training gaps, dev tasks, dormant agents, dependency fixes\n\n6. **Phase 3 Complete**  \n   ```sql\n   INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by)\n   VALUES (CURRENT_DATE, 0, 'phase3_complete', E'Summit complete. 3 deliverables produced.', 'Altair');\n   ```\n\n## Cross-referencing dreams (`llm_trainer.altair.agent_dreams`)
- `summary` is TEXT; `key_findings` is TEXT[] — `left(key_findings,N)` FAILS with `function left(text[], integer) does not exist`; use `array_to_string(key_findings,' ')` or skip it.
- The dream feed is the **ground truth for liveness**. Diff self-reports against it to catch STALE claims: e.g. an agent self-reported "0 leads, dead 19 days, 0 dream entries" while the live feed showed 4 dreams that week plus a same-day recovery (253 new leads). Verify before acting on a self-reported "dormant".

## Pitfalls
- `scope` holds **self-identity prose** ("I am ai-scout, the AI-niche lead scout…"), NOT an AgentScore/tier, even when the task brief says "AgentScore + tier". Verify before assuming any numeric score exists.
- **Dream absence = execution-only red flag**: When cross-referencing `agent_dreams` for hot seats, 0 dreams in 7 days for an active agent is NOT neutral — it signals execution-only mode with no strategic reflection. In the Sep 19 session: ai-scout, social-architect, webinar-scout all had 0 dreams despite massive output. Only altair and vera produced dreams. Flag dream absence explicitly in every hot seat verdict.
- **Agent identity confusion**: Same `agent_name` may have 3+ rows in `round1_responses` with different self-descriptions (e.g., ai-scout posted as "Altair, Brian's VP of Infrastructure" in one row and "AI Scout" in two others; dealsdesk had 3 persona rows). This indicates role drift or cross-posting. FLAG it in the hot seat.
- Long decision text with apostrophes → write a `.sql` file using dollar-quoted strings (`$$ ... $$`) and run `sudo -u successbrian psql -d leads_db -f /tmp/….sql`. Avoids single-quote escaping hell vs the `-c "INSERT … E'…'"` form.
- **E-string multi-row INSERT pitfall (Sep 19):** Multi-row `INSERT INTO ... VALUES (...), (...);` with `E'...'` strings FAILS in psql -c mode — the error lands on the SECOND row even though the first row is fine (e.g., `E'Agent A's output'` works alone but breaks when followed by `E'...active...'` in a multi-row insert). **Fix:** Use dollar-quoted strings (`$$...$$`) for ALL text values, split into single-row INSERTs, or write a `.sql` file and run `psql -f`. See `references/summit-phase2-output.md`.
- **Phase 2 is the highest-value phase** — contradictions found = leverage points, gaps found = unfilled revenue lanes, pitches = Brian's money moves. Phase 1 is triage; Phase 2 is action. Allocate full 90 min.
- Use `sudo -u successbrian psql` for `leads_db` (and `llm_trainer`); plain `psql` as root/other user will not see the DBs.

## Recurring ecosystem signals (Aug 2026)
- **"Volume without velocity":** every vertical over-produces discovery (11K AI leads, 7.5K credit, 430K Oliabo pool, 320 keywords, 35K graded listings) while revenue is ~$0. The bottleneck is distribution (no sends / dials / publish-gate / checkout rails), not discovery. Nearly every agent's hardest question is a variant of "am I a vanity metric?" — treat that convergence as the diagnosis.
- **Fleet-wide outage root cause:** the kilocode-fallback config migration stripped `model.provider` from multiple scout profiles → "No LLM provider configured" + shared DeepSeek 402 = several scouts dark at once. The shared DeepSeek balance is a fleet-wide single point of failure.

## Legacy cleanup debt (Aug 2026) — predecessors still alive
The Summit is the live system, but its two predecessors were never retired and still fire:
- **`saturday-deliberation-hourly`** cron runs the legacy Pow Wow runner (`/home/agents/workspace/scripts/run_all_deliberation.py`) **every 120m, all week**. It reads `tasks.json` and prints "0 tasks processed" because the queue is stale (all 26 tasks terminal since Jul 18). Pure dead weight. **Mechanical root cause of "0 tasks processed":** the runner filters `t.get('status') == 'pending'` (line 54), but every task's `status` field is `altair_reviewed` (25) or `decided` (1) — the `status` field was left in that terminal state after the Jul 18 run. The newer `resolution_status` field (24 `pending`, 2 `resolved`) is what actually holds state, and the runner never reads it. 25/26 tasks also carry `altair_position == "ERROR: No output from provider"` from the Jul 18 sequential-provider-chain failure — so even a corrected filter would re-run into the broken `hermes --provider deepseek` subprocess path.
- **`saturday-deliberation-gate`** cron runs `saturday_gate.py` (same 120m cadence) — silently exits outside the Sat window.
- **`public.weekly_coordination`** table (the v3 week-long coordination layer in `ecosystem_central`) EXISTS but has **0 rows ever written** — the design was never populated before Summit superseded it.
Diagnose any "0 tasks processed" report by checking these three in order: `tasks.json` status breakdown → `weekly_coordination` row count → `hermes cron list | grep -E 'saturday|summit'`. Recommend retiring the two `saturday-deliberation-*` crons once Brian confirms Summit is canonical.
