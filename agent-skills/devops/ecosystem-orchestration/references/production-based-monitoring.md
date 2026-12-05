# Production-Based Monitoring — Brian's Rule (Aug 8, 2026)
# "Is it PRODUCING within 2 hours?" — NOT "Is it running?"

## The Shift
Health monitoring must answer ONE question: **Has this component produced measurable output in the last 2 hours?** Process-alive checks are insufficient and create blind spots where things run silently dead for days.

## What "Producing" Means Per Component

| Component | Production Metric | Dead-Output Signal |
|-----------|------------------|--------------------|
| Scraper | Records written to target table per hour | Zero rows, NULL results piling up |
| Cron job | Successful executions per cycle | "Tick error" spam, jobs advancing next_run_at without executing |
| Enrichment worker | Contacts enriched per hour | Process alive but zero DB writes in pg_stat_activity |
| Gateway | A2A messages routed, agents registered | active_agents=0, no query volume |
| Model server | Tokens served per hour | llama-server process alive but zero inference requests |
| Content pipeline | Articles published per week | 135 ideas, zero published — pipeline exists but output dead |
| Revenue stream | velocity_events emitted per day | Zero events since Jul 19 — agents alive but not reporting |

## The 2-Hour SLA Rule
Anything that hasn't produced measurable output in 2 hours triggers an alert. Not a warning — an alert. The alert goes to knowledge_bridge with `urgency='critical'`. If >4 hours without resolution, it triggers a huddle with the owning VP.

## Detection Architecture (Not Process-Centric)
1. **Output-based heartbeat:** Every component writes a heartbeat record ONLY when it produces output. No output = no heartbeat = alarm.
2. **NULL-result surveillance:** Records claimed but abandoned (date set, result NULL) are just as bad as zero output. Monitor the ratio.
3. **Wrong-table detection:** Verify the monitor is measuring from the same table the component writes to. The MSV throughput monitor measured `people.tasks` but scrapers wrote to `people.people` directly.
4. **Expected-output baseline:** Define "normal" output per component. Cron ticker: 191 jobs should complete per cycle. Zero for 2 hours = alarm regardless of process health.

## Case Study: MSV Scraper Fleet (Aug 8, 2026)
19 MSV processes ran on K11. Process-alive checks: 19/19 running. Reality: 4 producing results, 4 dead-browser (0% output 3 days), 4 misconfigured (enrichment workers mislabeled as MSV), 3 Cloudflare-blocked, 4 idle (4 days zero DB activity), 2 orphan. The throughput monitor measured `people.tasks` but Chromium scrapers bypassed the task queue via `FOR UPDATE SKIP LOCKED` directly on `people.people` — monitor always reported 0/h but marked `on_track=true`. 425K records had `msv_date` set but `msv_result IS NULL` — claimed then abandoned, never detected.

Fix: Killed 15 processes, kept 4 working Chromium scrapers. Production queries now measure `people.people.msv_date`, not `people.tasks`. Lyra owns MSV health 100%. Monitoring tables (`scraper_heartbeats`, `scraper_routing`, `pipeline_metrics`) were documented but never created — always verify the infrastructure exists, not just the plan.

## Implementation Pattern
```sql
-- Output heartbeat table (per component)
CREATE TABLE <schema>.component_heartbeats (
    component_id TEXT NOT NULL,
    output_type TEXT NOT NULL,  -- 'rows_written', 'jobs_completed', 'articles_published'
    output_count INT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Alert query (run every 15 min per component)
SELECT component_id, MAX(created_at) as last_output
FROM <schema>.component_heartbeats
WHERE created_at > NOW() - INTERVAL '2 hours'
GROUP BY component_id;
-- Any component NOT in results = no output in 2 hours = ALERT
```

## Brian's Words (Aug 8, 2026)
"I have said many times, we need our health monitoring to focus less on 'is it running', and much much more on 'is it producing within X amount of time' (usually 2 hours). More alarms that notice things are not producing."
