# Deep Research Pipeline Health Check

Checks whether the daily deep research cycle (4 digs/day per skill `daily-deep-research`) is actually running. Use when Daily Intel Comparison reports "no digs in last 24h" or when pipeline appears stalled.

## Quick Diagnostic SQL (run via terminal + psql)

```sql
-- Deep research idea queue state
SELECT status, count(*) FROM public.deep_research_ideas GROUP BY status;

-- Orphaned selected ideas (picked but not researched >3 days)
SELECT count(*) FROM public.deep_research_ideas
WHERE status='selected' AND selected_date < CURRENT_DATE - INTERVAL '3 days';

-- Stale selected ideas with no outcome
SELECT id, idea_text, submitted_date FROM public.deep_research_ideas
WHERE status='selected' AND outcome IS NULL LIMIT 10;

-- Check if pick-top cron exists (run from terminal)
-- crontab -l | grep deep-research

-- Serendipity captures (pending work)
SELECT status, count(*) FROM altair.serendipity_captures GROUP BY status;

-- Mini deep digs status
SELECT status, count(*) FROM altair.mini_deep_digs GROUP BY status;
```

## What "No Digs" Means

| Symptom | Root Cause | Fix |
|---------|------------|-----|
| 0 submitted ideas, many stuck 'selected' | Research workers not running; picks accumulated with no execution | Move orphaned selected → submitted: `UPDATE public.deep_research_ideas SET status='submitted', selected_date=NULL WHERE status='selected' AND selected_date < NOW() - INTERVAL '3 days';` Then pick-top |
| Cron missing entirely | `altair-deep-research-daily` cron was wiped (common after crontab resets) | Restore: `0 6 * * * cd /home/dealsdesk/scripts && python3 submit_research_idea.py pick-top --limit 4` |
| Cron present but no picks | No agents submitted new ideas | Check `public.deep_research_ideas WHERE status='submitted'` — if 0, agents haven't submitted since last cycle |
| Picks made but no outcomes | deep_research_worker.py / research_orchestrator.py not invoked | Check if workers are running; manually trigger on top-priority selected idea |
| All captures/digs completed, nothing pending | Pipeline drained but not refilled | Submit new research ideas via agents; check serendipity capture sources |

## Recovery Sequence

1. Run the SQL diagnostics above
2. If orphaned selected > 20: move them back to submitted (see table above)
3. Run pick-top: `cd /home/dealsdesk/scripts && python3 submit_research_idea.py pick-top --limit 4`
4. For each selected idea without outcome, trigger deep_research_worker.py or research_orchestrator.py
5. Write findings to public.second_brain with category 'pipeline_state'
6. Broadcast to public.knowledge_bridge if downtime > 48 hours
