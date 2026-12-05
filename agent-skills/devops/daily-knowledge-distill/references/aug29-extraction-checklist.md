# Aug 29 Knowledge Extraction Checklist

Quick reference for extracting ecosystem knowledge from distill_queue rows.

## 1. Read the prep digest
`/home/agents/workspace/distill-digest/$(date +%F).md` — confirms which agents need rewriting.

## 2. Query the queue (text[] safe)
```sql
SELECT agent_name, dream_summary, key_learnings, ecosystem_topics
FROM altair.distill_queue
WHERE distill_date = CURRENT_DATE AND needs_rewrite = true;
```
Do NOT wrap key_learnings/ecosystem_topics in jsonb_pretty().

## 3. For each agent, ask:
- Is there a NEW technique (technique_won)?
- Is there a failure we should NOT repeat (technique_lost)?
- Is there a data quality issue (data_quality_fix)?
- Is there a config change (config_optimization)?
- Does this discovery apply to OTHER agents? (cross_pollination)
- Is there market intel (market_intel)?
- Is there an agent health lesson (agent_lesson)?

## 4. Insert pattern (inline psql -c OK for simple strings):
```sql
INSERT INTO altair.ecosystem_knowledge
  (source_agent, knowledge_type, domain, title, detail, keywords, linked_agents)
VALUES
  ('vera', 'technique_won', 'validation', 'concise title',
   'specific detail with: X emails/24h, Y% reduction',
   ARRAY['keyword1','keyword2'], ARRAY['linked1','linked2']);
```

## 5. Verification (batch in one psql -c):
```sql
SELECT count(*) FROM altair.ecosystem_knowledge WHERE distill_date = CURRENT_DATE;
SELECT rewrite_status, count(*) FROM altair.distill_queue WHERE distill_date = CURRENT_DATE AND needs_rewrite = true GROUP BY rewrite_status;
```

## Aug 29 knowledge entries created (reference):
1. vera — technique_won — Name-match gate prevents email poisoning
2. vera — data_quality_fix — Junk purge playbook
3. vera — pipeline_pattern — Holehe 0/hr STALE detection
4. oliabo-lead — config_optimization — SMTP isolation pattern
5. oliabo-lead — config_optimization — DeepSeek kill switch + fallback
6. oliabo-lead — pipeline_pattern — Fleet monitoring lead intake timestamp
7. dead-mlm — agent_lesson — Sipology→Oliabo thesis DEAD after 65 days
8. gotbackup — technique_lost — 15+ zero-revenue days conversion dead
9. monetization-specialist — integration — Recurring revenue radar + lead magnet
10. dealsdesk — data_quality_fix — Flip engine tier-vocab drift fixed
11. dealsdesk — technique_lost — jawa.gg market_value POISONED
12. oliabo-lead — config_optimization — Pipeline status taxonomy: geo-tags vs stages
