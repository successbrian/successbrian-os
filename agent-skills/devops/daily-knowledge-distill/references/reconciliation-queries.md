# Distill Reconciliation Queries (from Aug 18 digest/queue mismatch)

Context: Aug 18 the digest flagged 6 agents for rewrite but `altair.distill_queue` only held 2 rows for CURRENT_DATE. The other 4 agents' learnings sat as `pending` rows from the previous date. This file has the queries that reconcile digest ↔ queue and backfill.

## 1. Detect digest-vs-queue mismatch

```sql
-- Today's queue rows (what prep actually inserted):
SELECT id, agent_name, needs_rewrite, rewrite_status, dream_count_24h
FROM altair.distill_queue WHERE distill_date = CURRENT_DATE ORDER BY id;

-- Any agent with pending rows on OTHER dates (the missing agents live here):
SELECT agent_name, needs_rewrite, distill_date, rewrite_status
FROM altair.distill_queue
WHERE agent_name IN ('<agent1>','<agent2>',...) AND needs_rewrite = true
ORDER BY distill_date DESC LIMIT 15;
```

The digest's "Agents queued for rewrite" list is the ground truth of what SHOULD be processed. If a digest-listed agent has no CURRENT_DATE row but has a pending row from a prior date, prep missed today's insert — backfill (below).

## 2. Backfill today's queue rows for missing agents

Multi-row INSERT. Copy `dream_summary` / `key_learnings` / `ecosystem_topics` from the agent's most recent pending row, refreshed with the last 24-26h of `agent_dreams`:

```sql
INSERT INTO altair.distill_queue
  (distill_date, agent_name, current_soul_path, soul_line_count, dream_count_24h,
   kb_sent_count_24h, kb_received_count_24h, dream_summary, key_learnings,
   ecosystem_topics, needs_rewrite, rewrite_status)
VALUES
  (CURRENT_DATE, '<agent>', '/home/successbrian/.hermes/profiles/<agent>/SOUL.md', 358, 1, 3, 6,
   '<dream_summary text>',
   ARRAY['<learning 1>','<learning 2>'],
   ARRAY['<topic 1>','<topic 2>'],
   true, 'pending'),
  -- ... one tuple per agent ...
```

Pitfall: empty text[] arrays need `ARRAY[]::text[]` (see SKILL.md Pitfalls). Verify after insert:
```sql
SELECT id, agent_name, needs_rewrite, rewrite_status, dream_count_24h
FROM altair.distill_queue WHERE distill_date = CURRENT_DATE ORDER BY id;
```

## 3. Sweep unprocessed backlog from prior days

```sql
SELECT distill_date, count(*),
       count(*) FILTER (WHERE rewrite_status='done') as done,
       count(*) FILTER (WHERE rewrite_status='skipped') as skipped
FROM altair.distill_queue GROUP BY distill_date ORDER BY distill_date DESC LIMIT 10;
```

If earlier dates have `pending` rows (e.g. Aug 17: 10 rows, 0 done), fold their high-value learnings into today's `ecosystem_knowledge` inserts — rewriting SOULs is per today's queue, but knowledge extraction can span the backlog. Don't leave a full day of learnings stranded.

## 4. Verify live heartbeat before reporting health

The digest snapshot can be stale by the time you run. Check the trajectory, not the latest flag:

```sql
SELECT id, agent_id, status, is_stale,
       to_timestamp(last_heartbeat) AT TIME ZONE 'America/Chicago' AS hb_ct,
       checked_at AT TIME ZONE 'America/Chicago' AS checked_ct
FROM altair.heartbeat_log WHERE agent_id IN ('<agent1>','<agent2>')
ORDER BY id DESC LIMIT 12;
```

Aug 18 finding: vera showed STALE in digest (23:38) but heartbeats every ~60s by 23:52 (revived 23:08 after 19.3h zombie gap). oliabo-lead stayed offline (last hb 03:47). `heartbeat_log` columns: `agent_id` (NOT `agent_name`), `last_heartbeat` is a double-precision epoch (use `to_timestamp()`), `is_stale`, `service_status` jsonb shows `systemd_status` — which can say "active" while the heartbeat is dead (zombie).

## 5. Ecosystem knowledge insert shape

```sql
INSERT INTO altair.ecosystem_knowledge
  (distill_date, source_agent, knowledge_type, domain, title, detail, keywords, linked_agents)
VALUES
  (CURRENT_DATE, '<agent>', 'cross_pollination', '<domain>',
   '<short title>', '<specific detail>',
   ARRAY['kw1','kw2'], ARRAY['<linked>','<linked>']);
```

Verify per-type counts after insert:
```sql
SELECT source_agent, knowledge_type, count(*) FROM altair.ecosystem_knowledge
WHERE distill_date = CURRENT_DATE GROUP BY source_agent, knowledge_type ORDER BY source_agent;
```
