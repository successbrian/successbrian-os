# Saturday Summit — Phase 2: Strategy Reference

Phase 2 runs as a standalone cron job (Altair, Summit Moderator) at 9:30am Saturday, AFTER Phase 1 Synthesis (8:00-9:15am). It reads Phase 1's findings from `summit.session_log` and `summit.round1_responses`, then finds contradictions, silent gaps, and money-making opportunities.

## Database Tables

### `summit.session_log` (leads_db) — Read Phase 1 output
```
session_date | date
round        | int    -- 0=phase_complete, 1=synthesis, 2=hot_seat, 3=strategy
thread       | text   -- 'synthesis', 'hot_seat:<agent>', 'phase1_complete', 'contradiction:<topic>', 'gap:<topic>'
decision     | text   -- full analysis text
decided_by   | text   -- 'Altair'
```

### `summit.round1_responses` (leads_db) — Read agent self-reports
```
agent_name       | text
scope            | text   -- "AgentScore: N.N (Tier)..." or "NO DATA..." or self-reported "I am..."
contributions    | text[] -- JSON array
hardest_questions| text[] -- JSON array
submitted_at     | timestamp
```

### `summit.opportunity_pitches` (leads_db) — Write opportunity pitches
```
agent_name      | text
pitch           | text
dollar_estimate | text
effort          | text   -- 'Low', 'Medium', 'High'
verdict         | text   -- 'greenlit', 'redirected', 'spiked'
verdict_by      | text   -- 'Altair'
```

## Query Patterns

### 1. Read Phase 1's complete output
```sql
SELECT thread, left(decision, 200) as decision
FROM summit.session_log 
WHERE session_date = CURRENT_DATE 
  AND (round = 1 OR round = 2 OR (round = 0 AND thread = 'phase1_complete')) 
ORDER BY id;
```

### 2. Get fresh pre-pop data (agent self-reports)
```sql
SELECT agent_name, left(scope, 80) as scope, contributions, hardest_questions
FROM summit.round1_responses 
WHERE submitted_at::date = CURRENT_DATE 
ORDER BY agent_name;
```

**NOTE**: This returns ~84 rows and ~250K characters. The terminal output will be truncated. Read the full output from the saved file path shown in the truncation footer. Use `read_file` with offset to page through the complete data.

### 3. Verify counts after writing
```sql
SELECT 'contradictions' as category, count(*) from summit.session_log WHERE session_date = CURRENT_DATE AND round = 3 AND thread LIKE 'contradiction:%'
UNION ALL
SELECT 'gaps', count(*) from summit.session_log WHERE session_date = CURRENT_DATE AND round = 3 AND thread LIKE 'gap:%'
UNION ALL
SELECT 'pitches_total', count(*) from summit.opportunity_pitches WHERE pitched_at::date = CURRENT_DATE
UNION ALL
SELECT 'pitches_greenlit', count(*) from summit.opportunity_pitches WHERE pitched_at::date = CURRENT_DATE AND verdict = 'greenlit'
UNION ALL
SELECT 'pitches_redirected', count(*) from summit.opportunity_pitches WHERE pitched_at::date = CURRENT_DATE AND verdict = 'redirected'
UNION ALL
SELECT 'pitches_spiked', count(*) from summit.opportunity_pitches WHERE pitched_at::date = CURRENT_DATE AND verdict = 'spiked';
```

## Workflow (90-minute timebox)

### Step 1: Read Phase 1 Data (9:30-9:45)
- Query `summit.session_log` for Phase 1 synthesis, hot seats, and phase1_complete
- Query `summit.round1_responses` for all agent self-reports
- The output will be massive (~250K chars). Read it in chunks via `read_file` with offsets
- Build a mental model of: who's active, who's dormant, what patterns emerge, what Phase 1 flagged

### Step 2: Find Contradictions (9:45-10:00)
Look for 3+ of these patterns:
- **Two agents claiming same territory**: e.g., tax-liens and real-estate-lead both claim tax lien work
- **Agent says X is done, data says X isn't**: e.g., Lead Capture Specialist claims 382 leads, admits hallucination
- **High AgentScore but low/no revenue contribution**: e.g., Lead Capture 21.0 (A+) with zero output
- **Dormant agents that should be productive**: agents with infrastructure but no activity
- **Scoring system contradictions**: AgentScore vs actual output (DealsDesk 1.0 vs 35K listings)

For each contradiction:
```sql
INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by) 
VALUES (CURRENT_DATE, 3, 'contradiction:<topic>', E'<description>', 'Altair');
```

Structure each contradiction:
1. **Title**: The paradox in one line
2. **Agent A says vs Agent B/Data says**: The conflicting claims
3. **Root cause**: Why the contradiction exists (scoring system, duplicate agents, etc.)
4. **Impact**: What this contradiction costs the ecosystem

### Step 3: Find Silent Gaps (10:00-10:15)
Look for what NOBODY is talking about:
- **Revenue channels without owners**: DealsDesk pipeline → nobody owns sales
- **Pipeline stages nobody covers**: Enrichment → outreach bridge broken 69 days
- **Infrastructure risks unaddressed**: No cross-agent heartbeat monitoring
- **Customer segments ignored**: Content written but never distributed
- **Approval bottlenecks**: Warm intros sitting unapproved for 34 days
- **Single points of failure**: SearXNG dead = entire scouting ecosystem dark
- **Database schema gaps**: Agents built before their tables exist
- **Ghost agent accumulation**: 53% dormant, no retirement criteria
- **Time-critical deadlines ignored**: Auction in 24 days, zero preparation

For each gap:
```sql
INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by) 
VALUES (CURRENT_DATE, 3, 'gap:<topic>', E'<description>', 'Altair');
```

Structure each gap:
1. **Title**: What's missing
2. **Evidence**: Specific data from Phase 1 that proves the gap
3. **Impact**: What's being lost (money, time, reliability)
4. **Why silent**: Why no agent flagged this in their self-report

### Step 4: Opportunity Pitches (10:15-10:45)
Extract every money-making idea from the data. For each:
```sql
INSERT INTO summit.opportunity_pitches (agent_name, pitch, dollar_estimate, effort, verdict, verdict_by) 
VALUES ('<agent>', E'<pitch>', '<$ estimate>', '<Low/Medium/High>', '<verdict>', 'Altair');
```

**Verdict rules:**
- **greenlit** — Clear path, ready to act, no blockers. Can be executed today.
- **redirected** — Good idea, wrong owner/approach/needs prerequisite work. Still valid but not ready.
- **spiked** — Bad economics, no market, already tried and failed, infrastructure impossible. Kill it.

**Categories to mine:**
- Direct revenue (send warm intros, list on eBay, prepare auction bid)
- Arbitrage/timing plays (GPU pre-buy before memory subsidy cuts hit)
- Pipeline unlocks (fix enrichment bridge, rotate saturated scout cities)
- Infrastructure ROI (heartbeat monitoring — prevents revenue loss)
- Content monetization (build distribution layer for 14,940 words of content)
- Agent consolidation (retire ghosts to free resources)

**Pitch structure:**
1. **One-line summary** of what to build/do
2. **Evidence**: Specific data supporting the opportunity
3. **Dollar estimate**: Near-term and projected
4. **Effort**: Low (<1 day), Medium (1-3 days), High (1+ week)
5. **First step**: The single action that starts the money flowing

### Step 5: Phase 2 Complete (10:45-11:00)
Write summary to session_log:
```sql
INSERT INTO summit.session_log (session_date, round, thread, decision, decided_by) 
VALUES (CURRENT_DATE, 0, 'phase2_complete', E'<3-5 bullet summary>', 'Altair');
```

Include counts: contradictions found, gaps found, greenlit/redirected/spiked breakdown.

## Common Patterns & Pitfalls

### The Two-Tier Truth Is the Central Pattern
Phase 1 always surfaces the pre-pop vs self-report disconnect. Phase 2's job is to use this tension productively — the contradictions between the two systems ARE the strategy insights. An agent scoring C on AgentScore but reporting massive output isn't "wrong" — they're revealing that the scoring system is blind to real work.

### AgentScore Rewards Dreams, Not Dollars
The pre-pop engine scores dreams + KB messages + dev_tasks. The highest-throughput agents (DealsDesk, Vera, Oliabo fleet) have low AgentScores because their work happens through cron scripts and batch jobs that the engine can't see. Don't treat low AgentScore as low contribution — use the self-report data.

### Don't Redo Phase 1's Work
Phase 1 already classified agents, ran Hot Seats, and identified patterns. Phase 2's job is to find what Phase 1 MISSED — the contradictions between claims, the gaps nobody noticed, and the money-making opportunities hiding in plain sight.

### Read the Full Output
The `round1_responses` query returns ~250K characters. Terminal output will be truncated. Always read the full output from the saved file (shown in truncation footer) using `read_file` with offsets. Missing agent data = missing opportunities.

### Batch Your INSERTs
Use multi-row INSERTs (VALUES (...), (...), (...)) or heredoc SQL blocks. Don't insert one row at a time — the session is timeboxed to 90 minutes.

### Verify Your Counts
Always run the verification query after writing to confirm: contradictions, gaps, and pitch counts match what you intended.

## Handoff to Phase 3

Phase 2 writes to both `summit.session_log` and `summit.opportunity_pitches`. Phase 3 (Resource Allocation) reads these tables for greenlit pitches that need resources assigned.
