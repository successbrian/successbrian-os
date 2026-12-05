# Saturday Summit — Phase 1: Synthesis Reference

Phase 1 runs as a standalone cron job (Altair, Summit Moderator) at 8:00am Saturday, AFTER the 7:30am auto_huddle `weekly-council` and AFTER the 7:30am pre-population engine. It collects, synthesizes, and writes Hot Seat analysis to `summit.session_log` for Phase 2 (Altair, Strategy) to cross-examine. See `references/saturday-summit-phase2-strategy.md` for Phase 2 workflow.

## Database Tables

### `summit.round1_responses` (leads_db)
```
agent_name    | text
scope         | text   -- "AgentScore: N.N (Tier)..." or "NO DATA..." or self-reported "I am..."
contributions | text[] -- JSON array of contribution strings
hardest_questions | text[] -- JSON array of question strings
submitted_at  | timestamp
```

### `summit.session_log` (leads_db)
```
session_date | date
round        | int    -- 0=phase_complete, 1=synthesis, 2=hot_seat
thread       | text   -- 'synthesis', 'hot_seat:<agent>', 'phase1_complete'
decision     | text   -- full analysis text
decided_by   | text   -- 'Altair'
```

### `altair.agent_dreams` (llm_trainer)
```
agent_name | text
summary    | text
mood       | text
dream_at   | timestamptz
```

## Query Patterns

### 1. Get the latest self-reported scope per agent (excluding NO DATA)
```sql
SELECT DISTINCT ON (agent_name) agent_name, scope
FROM summit.round1_responses 
WHERE submitted_at::date = CURRENT_DATE AND scope NOT LIKE 'NO DATA%'
ORDER BY agent_name, submitted_at DESC;
```

### 2. Classify agents by score type
```sql
SELECT agent_name, 
  CASE 
    WHEN scope LIKE 'AgentScore%' THEN regexp_replace(scope, '^AgentScore: ([\\d.]+).*', '\\1')
    WHEN scope LIKE 'NO DATA%' THEN 'NO_DATA'
    WHEN scope LIKE 'I am %' OR scope LIKE 'I own %' THEN 'SELF_REPORT'
    ELSE 'OTHER'
  END as score_type
FROM summit.round1_responses ...
```

### 3. Find pure dormant agents (ALL rows are NO DATA)
```sql
SELECT agent_name
FROM summit.round1_responses 
WHERE submitted_at::date = CURRENT_DATE 
GROUP BY agent_name
HAVING bool_and(scope LIKE 'NO DATA%')
ORDER BY agent_name;
```

### 4. Cross-reference dream data for Hot Seat agents
```sql
SELECT agent_name, left(summary, 200), mood, dream_at 
FROM altair.agent_dreams 
WHERE agent_name IN ('dealsdesk', 'gotbackup', ...) 
  AND dream_at >= CURRENT_DATE - INTERVAL '7 days' 
ORDER BY agent_name, dream_at DESC;
```

### 5. Check an agent's dream history when last dream was old
```sql
-- Use when an agent's last dream was >7 days ago
SELECT agent_name, left(summary, 200), mood, dream_at 
FROM altair.agent_dreams 
WHERE agent_name = '<agent>' 
ORDER BY dream_at DESC LIMIT 5;
```

## Synthesis Workflow (90-minute timebox)

### Step 1: Query Round 1 data (8:00-8:15)
- Check for system scope row (week aggregator context)
- Check session_log for week_aggregator thread (past 2 days)
- Get all agent rows for today, classified by score type
- Note: agents may have BOTH a pre-pop AgentScore row AND a self-reported row

### Step 2: Synthesize (8:15-8:30)
Identify:
- Top 5 by AgentScore (heavy lifters)
- Bottom 5 by activity (dormant candidates)
- Revenue-generating agents (gotbackup, dealsdesk, muncheye, oliabo-*, real-estate-lead)
- Theme of the week across all agents

Write synthesis as `INSERT INTO summit.session_log (session_date, round=1, thread='synthesis', ...)`.

### Step 3: Hot Seats (8:30-9:15)
Pick 3-4 agents. Criteria:
- Highest AgentScore that needs validation
- Dormant agents — why silent?
- Revenue producers — are they optimizing?
- Agents with contradictory data (pre-pop score vs self-reported narrative)

For each Hot Seat, cross-reference:
- dream data from llm_trainer (last 7 days, and last-ever if none recent)
- contributions and hardest_questions from round1_responses
- self-reported scope vs pre-pop score

Write each Hot Seat as `INSERT INTO summit.session_log (round=2, thread='hot_seat:<agent>', ...)`.

Structure each Hot Seat:
1. Headline with key contradiction
2. AgentScore context
3. Self-report summary
4. ROOT CAUSE (if found)
5. QUESTIONS FOR PHASE 2 (numbered, actionable)

### Step 4: State file (by 9:15)
Write phase1_complete entry as `INSERT INTO summit.session_log (round=0, thread='phase1_complete', ...)`.

Include:
- Agent counts by classification (scored/self-reported/dormant)
- Top 5 scores
- Hot Seat count and agents
- Key findings (1-2 sentences on the biggest pattern)
- Handoff note for Phase 2

## Common Patterns & Pitfalls

### Two-Tier Truth Problem
The pre-pop engine scores based on dreams + KB messages + dev_tasks. Pipeline operators (DealsDesk, Oliabo fleet) may have massive activity that the scoring system never sees because their work doesn't flow through dreams/KB/tasks. Self-reported data is richer but unverified. The summit IS the reconciliation layer.

### Perverse Incentive: Dream Volume vs Dream Content
AgentScore rewards dream COUNT, not dream CONTENT. An agent writing 7 dreams all saying "everything is broken, zero output" scores higher than an agent with 1 dream reporting successful pipeline activity. Check dream summaries, not just dream counts.

### execute_code Blocked in Cron Mode
`execute_code` is blocked in cron sessions (approvals.cron_mode not set). Use targeted SQL queries with `terminal()` instead. Chain multiple focused queries rather than trying to parse 300K+ characters of output.

### SQL in Cron: Use -t -A -F
Always use `psql -t -A -F '|||'` for machine-parseable output in cron. The default aligned output is for human reading.

### Agents With Multiple Rows
An agent can have BOTH a pre-pop AgentScore row AND one or more self-reported rows submitted later. Use `DISTINCT ON (agent_name) ... ORDER BY submitted_at DESC` to get the latest. When you need the pre-pop score specifically, add `AND scope LIKE 'AgentScore%'`.
