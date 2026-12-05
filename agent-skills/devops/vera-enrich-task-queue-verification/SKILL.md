---
name: vera-enrich-task-queue-verification
description: "Verify vera_enrich task queue: idle vs stuck."
version: 1.0.0
tags: [enrichment, vera, task-queue, verification]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Vera Enrich Task Queue Verification

## Purpose
Provides a reliable method to check the pending vera_enrich task count in the correct table (`people_unified.people.tasks`) to determine whether the vera_enricher service is idle by design (no pending tasks) or stuck despite pending work.

## Correct Table
The vera_enrich tasks are stored in:
```
people_unified.people.tasks
```
**Not** in the outdated `people.tasks` table.

## Verification Query
```sql
SELECT COUNT(*) 
FROM people_unified.people.tasks 
WHERE task_type = 'vera_enrich' 
  AND status = 'pending';
```

## Interpretation
- **0 pending tasks**: vera_enricher is correctly inactive (idle by design). Do not restart.
- **>0 pending tasks**: If vera_enricher.service is inactive, it is stuck and should be restarted via the enrichment-service-monitor skill or manually.

## Historical Context
- Earlier versions of the enrichment-service-monitor skill incorrectly queried `people.tasks`.
- A bug involving `task_type IN ('vera_enrich', 'vera')` prevented use of the `idx_vera_enrich_claim_opt` partial index, causing timeouts under load.
- Fixed by removing the `'vera'` task_type and ensuring the query targets the correct table.

## Integration
- Used by the enrichment-service-monitor skill's task processing check (after Sep 6 2026 fix).
- Can be run manually via `psql` or integrated into custom monitoring scripts.

## Business Enrichment Context (Sep 2026)
**Vera does not currently enrich businesses.** Organization enrichment is handled separately:

| Component | Task Table | Task Type | Workers | Method |
|-----------|------------|-----------|---------|--------|
| Vera (people) | `people.tasks` | `vera_enrich` | `vera_enricher.service` (idle) | SearXNG + Groq Qwen 3.6 LLM extraction |
| Org Enrichment | `people.org_tasks` | `org_enrich` | 3× `wildcard-worker@5,6,7` | BBB.org scrape → Playwright Google fallback |
| Vera News Intelligence | `people.tasks` + `people.org_tasks` | `vera_enrich` + `vera_org_enrich` | 3× `wildcard-worker@5,6,7` + news pipeline | Overnight news → Groq Qwen entity extraction → DB insert → enrichment queue |

**Org Enrichment Pipeline (Sep 2026, verified working):**
- Tasks seeded from `people.organizations` where `status='lead'`, missing phone/email, has city+state
- Wildcard workers (3 instances: 5,6,7) claim `org_enrich` AND `vera_org_enrich` tasks via `people.org_tasks` with SKIP LOCKED
- **Two parallel handlers on same workers:**
  - `org_enrich` (BBB): BBB.org search via curl → parse JSON state → extract phone/website; fallback: Playwright Google
  - `vera_org_enrich` (SearXNG+Groq): 4 SearXNG queries per org → fetch top 2 pages each → Groq Qwen 3.6 structured extraction (phone, email, website, description, employee_count, hiring_signals, social_profiles, confidence)
- **Critical fix**: `claim_org_task()` claims BOTH `org_enrich` AND `vera_org_enrich` (was only `org_enrich`)
- **Critical fix**: `extract_contacts_org()` phone regex uses `m.group(0)` not `m.group(1)`
- Seeding: `seed_org_tasks()` seeds both types independently; checks existing pending per type
- Results written to `people.organizations` (primary_phone, primary_email, website, extra_data) + `people.org_emails`
- Verified: 11 `vera_org_enrich` tasks completed in ~5 min after fixes deployed
- Reset stale `org_enrich` tasks: `UPDATE people.org_tasks SET status='done' WHERE status='in_progress' AND task_type='org_enrich' AND created_at < NOW() - INTERVAL '30 days';` then re-seed with `python3 wildcard_worker.py --seed-only`

**Vera News Intelligence Pipeline (Sep 2026, created this session):**
- Cron: `vera_news_intelligence_3am` at `0 3 * * *` (runs daily at 3am)
- Script: `/home/successbrian/scripts/vera_news_intelligence.py`
- Reads `public.daily_brief_news` for overnight articles (since 1am run)
- Uses Groq Qwen to extract people names and company names from news categories (crypto, ai, vibe_coding, stock_investing, open_source_ai)
- Inserts new people into `people.people` with `source='news_discovery'`, enriches `extra_data` with `news_context` and `news_source_url`
- Inserts new companies into `people.organizations` with `entity_type='business'`
- Queues new people for `people.tasks` with `task_type='vera_enrich'` — Vera enricher picks these up
- Queues new companies for `people.org_tasks` with `task_type='vera_org_enrich'` — wildcard workers process via SearXNG+Groq approach
- Posts summary to `altair.knowledge_bridge` with entity counts, sources, discovery assessment, and recommendations
- **Blocker**: GROQ_API_KEY must be set in `/vibecoder/.env` (currently missing - extracts 0 entities without it)
- **Dependencies**: Groq API (qwen/qwen3.6-27b, 30 RPM), SearXNG (http://100.118.196.66:8888), PostgreSQL (people_unified + ecosystem_central)

**To Add Vera-style Enrichment for Businesses:**
- Add a `vera_org_enrich` handler to `wildcard_worker.py` (or new `vera_org_enricher.py`)
- Use Vera's SearXNG + Groq Qwen extraction approach on organization data (name, city, state, website, industry)
- Target same `org_enrich` task type so existing 3 workers process it
- Extract: phone, email, website, social, description, employee count, revenue signals
- Write to `people.organizations` + `people.org_emails`

## Troubleshooting Vera Enrichment Idleness (Sep 2026)
If vera_enricher.service is inactive (dead) and the vera_enrich task queue shows zero pending tasks, verify whether the system should be generating new vera_enrich tasks.

1. Check maigret_enrich completed persons in the last 24h:
   ```sql
   SELECT COUNT(DISTINCT person_id) 
   FROM people_unified.people.tasks 
   WHERE task_type = 'maigret_enrich' 
     AND status = 'completed' 
     AND completed_at > NOW() - INTERVAL '24 hours';
   ```
2. Check msv_enrich completed persons in the last 24h:
   ```sql
   SELECT COUNT(DISTINCT person_id) 
   FROM people_unified.people.tasks 
   WHERE task_type = 'msv_enrich' 
     AND status = 'completed' 
     AND completed_at > NOW() - INTERVAL '24 hours';
   ```
3. Check vera_task_generator logs for intersection count:
   ```bash
   tail -20 /home/successbrian/logs/vera_task_generator.log
   ```
   Look for lines like "Intersection (persons with BOTH): X".

If both maigret_enrich and msv_enrich completed persons are >0 but intersection is 0, the vera_task_generator is not creating vera_enrich tasks because no person has completed both enrichments. Investigate why maigret_enrich completed persons may be zero (e.g., maigret-enricher service issues, missing seed data, or task generation bottlenecks).

If maigret_enrich completed persons is zero, check the maigret-enricher service status and its logs for errors or lack of pending tasks.

If msv_enrich completed persons is zero, check msv enrichment pipeline health.

After resolving the upstream issue, vera_enrich tasks should be generated and the vera_enricher service will process them.

### Alternative Approach: Targeting msv_enrich completions with zero contacts (Sep 2026)

In some cases, the intersection-based approach may not yield sufficient vera_enrich tasks due to low maigret_enrich completion rates. An alternative strategy is to directly target persons who have completed msv_enrich but still lack contact information.

1. **Check for msv_enrich completions with zero contacts**:
   ```sql
   WITH msv_done AS (
     SELECT DISTINCT person_id 
     FROM people_unified.people.tasks 
     WHERE task_type = 'msv_enrich' 
       AND status IN ('completed', 'done') 
       AND completed_at > NOW() - INTERVAL '24 hours'
   )
   SELECT count(*) 
   FROM msv_done md
   LEFT JOIN people_unified.people.emails e ON e.person_id = md.person_id
   LEFT JOIN people_unified.people.phones p ON p.person_id = md.person_id
   LEFT JOIN people_unified.people pp ON pp.id = md.person_id
   WHERE e.person_id IS NULL 
     AND p.person_id IS NULL
     AND pp.vera_result IS NULL;
   ```
   This counts msv_enrich completions from the last 24h that have zero email/phone contacts and no terminal vera_result.

2. **If count > 0, update vera_task_generator logic**:
   - Modify `/home/successbrian/scripts/vera_task_generator.py` to use the zero-contacts query above instead of the intersection approach
   - Key changes:
     * Remove requirement for maigret_enrich completion
     * Target msv_enrich completions with zero emails/phones
     * Filter out persons with terminal vera_result
   - Ensure script is executable: `chmod +x /home/successbrian/scripts/vera_task_generator.py`

3. **Run the updated task generator**:
   ```bash
   python3 /home/successbrian/scripts/vera_task_generator.py
   ```
   Verify new pending vera_enrich tasks are created.

4. **Post-fix verification**:
   - Start vera_enricher.service if not active: `sudo systemctl start vera_enricher.service`
   - Monitor logs for processing activity: `journalctl -u vera_enricher.service -f`
   - Check pending vera_enrich count decreases over time: `psql -h /var/run/postgresql -d people_unified -U successbrian -t -c "SELECT count(*) FROM people_unified.people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';"`
   - Verify new emails are being inserted: `psql -h /var/run/postgresql -d people_unified -U successbrian -t -c "SELECT count(*) FROM people_unified.people.emails WHERE created_at > NOW() - INTERVAL '10 minutes';"`


## Reference Files

**Reference Files**
- `references/vera_enrich_task_table.md` — detailed session notes and verification steps
- `references/business_enrichment_architecture.md` — org enrichment architecture detail (Sep 8 2026)
- `references/vera_news_intelligence_architecture.md` — Vera News Intelligence pipeline architecture (Sep 8 2026, new)

## References
- See `references/vera_enrich_task_table.md` for detailed session notes and verification steps.
- See `references/business_enrichment_architecture.md` for org enrichment architecture detail (Sep 8 2026).
- See `references/vera_news_intelligence_architecture.md` for Vera News Intelligence pipeline architecture (Sep 8 2026, new).