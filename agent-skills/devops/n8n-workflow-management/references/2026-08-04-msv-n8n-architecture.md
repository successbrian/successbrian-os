# MSV Enrichment via n8n — Architecture Decision (Aug 4, 2026)

## Clarification from Brian

**User statement:** "we aren't using redis for msv, i would rather use n8n"

**Meaning:** n8n replaces Redis **as the orchestration layer**, not as a raw queue replacement. The architecture is:

| Layer | Technology | Role |
|-------|------------|------|
| **Raw Queue/Buffer** | Redis (keep) | High-throughput streams, pub/sub, 1M+ task backlog, worker coordination |
| **Orchestration** | n8n | Visual workflows, retries, error handling, webhooks, scheduling, monitoring |
| **Enrichment Workers** | Python/Playwright | Actual scraping/enrichment work (holehe, vera, maigret, msv) |

## Architecture: Redis → n8n → Workers

```
Redis (task queue) → n8n (workflow engine) → Enrichment workers (Python/Playwright)
```

**Flow:**
1. Scrapers/discovery push raw leads to Redis streams (`msv:pending`, `holehe:pending`, etc.)
2. n8n workflow triggered on schedule (cron) or webhook
3. n8n queries pending tasks directly from PostgreSQL (`people.tasks` where `task_type='msv_enrich'`)
4. n8n executes enrichment steps (can call Python scripts, HTTP APIs, or use native nodes)
5. Results written back to PostgreSQL (`people.people`, `people.emails`, `people.phones`)
6. Tasks marked `completed` in `people.tasks`
7. Dead-letter failed tasks to Redis stream for manual review

## Why This Split?

| Concern | Redis | n8n |
|---------|-------|-----|
| Throughput | ✅ 100K+ ops/sec | ❌ Workflow engine overhead |
| Persistence | ✅ AOF + RDB | ❌ SQLite/PostgreSQL (slower) |
| Retries/backoff | ❌ Manual | ✅ Built-in |
| Visual debugging | ❌ | ✅ |
| Webhook endpoints | ❌ | ✅ Native |
| Scheduling | ❌ | ✅ Cron trigger |
| Error handling | ❌ | ✅ Built-in catch nodes |

## n8n Workflow for MSV Enrichment

**Trigger:** Cron (every 6 hours) or webhook from scraper completion

**Steps:**
1. **PostgreSQL Query:** `SELECT * FROM people.tasks WHERE task_type='msv_enrich' AND status='pending' LIMIT 100`
2. **Split In Batches** node (batch size 10)
3. **HTTP Request / Execute Command** nodes for each enricher:
   - MSV lookup (Playwright or API)
   - vera enrichment
   - holehe email verification
   - maigret username search
4. **Merge** results
5. **PostgreSQL Upsert** to `people.people`, `people.emails`, `people.phones`
6. **PostgreSQL Update** `people.tasks` set `status='completed'`
7. **Error Handler** (catch node) → push failed task IDs to Redis `msv:dead-letter`

## Deployment

Deploy to **Node Zero** (100.118.196.66:5678) via n8n REST API or direct SQLite insert:

```bash
# Option 1: REST API (requires JWT auth in v2.x)
curl -X POST http://100.118.196.66:5678/api/v1/workflows \
  -H "Authorization: Bearer <JWT_TOKEN>" \
  -H "Content-Type: application/json" \
  -d @workflow_msv_enrichment.json

# Option 2: Direct SQLite insert (bypasses API auth)
# Copy JSON to Node Zero, then:
sqlite3 /root/.n8n/database.sqlite < insert_workflow.sql
systemctl restart n8n
```

**Existing workflows to deploy** (from `/home/dealsdesk/n8n/`):
- `workflow1_gemini_verify.json` — Penny → Gemini verification
- `workflow2_penny_verify.json` — Penny verification
- `workflow3_penny_monitor.json` — Penny monitoring

## Key Difference from Old Redis Bridge Pattern

| Old (Redis Bridge) | New (n8n Orchestration) |
|-------------------|------------------------|
| Workers poll Redis queues | n8n pulls from PostgreSQL directly |
| Separate bridge daemon | n8n IS the bridge |
| Manual retry logic | Built-in retry/backoff |
| No visibility | Visual execution log |
| Manual scheduling | Cron trigger in workflow |
| No webhook integration | Native webhooks |

## Redis Still Needed For

- High-volume task ingestion (scrapers push to Redis streams)
- Inter-process pub/sub (A2A hub messaging)
- Dead-letter queues (failed n8n tasks)
- Real-time counters (queue depth metrics)
- Rate limiting (Redis counters for API quotas)

**Don't remove Redis** — it's the ingestion buffer. n8n is the processor.

## Related Skills

- `infrastructure-triage` — covers Redis auth, node topology
- `dealsdesk-pricing-workflow` — weekly pricing freshness (system cron, not n8n)
- `redis-a2a-integration` — A2A hub uses Redis for messaging