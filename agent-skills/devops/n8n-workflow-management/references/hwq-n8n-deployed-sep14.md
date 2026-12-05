# HWQ Scaling + n8n Workflows Deployment — Sep 14 2026

## pgBouncer TRANSACTION Pooling (HWQ Scaling)

- **Deployed on Alpha SBOS (100.118.53.47:6432)**
- **Pool mode:** TRANSACTION (best fit for HWQ poll pattern)
- **Default pool size:** 20 connections
- **Reserve pool:** 5 connections
- **Max client connections:** 1000
- **Verification:** SHOW POOLS in pgbouncer database confirms live pools
- **HWQ access verified:** SELECT count(*) FROM successbrian_os.high_volume_work_queue returns 11 rows via port 6432
- Direct Alpha SBOS DB (port 5432) still accessible — pgBouncer adds pooling layer, not replaces direct access

## n8n SQLite PRAGMAs (Node Zero)

- **Database:** /root/.n8n/database.sqlite (4.3 GB SQLite)
- **Applied via CLI** (not env vars — better-sqlite3 ignores them):
  sqlite3 /root/.n8n/database.sqlite "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA busy_timeout=30000; PRAGMA cache_size=-32768; PRAGMA temp_store=MEMORY; PRAGMA mmap_size=268435456;"
- **Verified:** WAL mode confirmed, busy_timeout=30000, cache_size confirmed at session start

## MSV Queue Manager Workflow (Goal 1623)

- **Workflow ID:** lmWgKFv8yrQdpnSA
- **Status:** ACTIVE (verified Sep 14)
- **Nodes:** 15 (trigger, fetch, if, split, route, delegate HWQ, process complex, update status, retry logic, increment retry, wait, dead letter, metrics)
- **Routes:** Simple tasks to HWQ enqueue endpoint, Complex tasks to MSV enrich endpoint
- **Features:** Retry up to 3x with 5-min wait, dead letter queue, completion webhook, metrics logging
- **Triggers:** Every 2 minutes
- **Completion webhook:** POST /msv/complete updates task status in real-time

## Oliabo WF1 Workflow (Goal 1628 — Critical)

- **Workflow ID:** syDmyKVei9VFBMAK
- **Status:** DEPLOYED BUT NOT ACTIVE (activation failed — see Activation Pitfall in skill)
- **Nodes:** 18 (cron 6am, fetch batch, if, split, tracking pixel+link wrap, send via HWQ, log funnel, cron 2pm TZ gate, cron 11pm rollup, webhook open, log open, pixel return, webhook click, log click, redirect)
- **Features:** Tracking pixel injection, link wrapping, email via HWQ, open/click tracking webhooks, daily goal rollup at 23:55
- **Activation error:** n8n v2.x "Cannot read properties of undefined (reading 'map')" when respondToWebhook nodes pair with webhook triggers
- **Impact:** Oliabo email outreach blocked — no emails being sent
- **Fix path:** Replace respondToWebhook nodes with HTTP Request nodes or split into separate trigger+response workflows

## Node Zero n8n State (Sep 14)

- **Total workflows:** 19
- **Active:** 11 (MSV Queue Manager activated)
- **Port:** 5678
- **Health check:** curl http://localhost:5678/healthz returns {"status":"ok"}
- **API auth:** X-N8N-API-KEY: n8n_api_b56ebf325cc54ae8a73cca9f09993211 (from /root/.n8n/config)
