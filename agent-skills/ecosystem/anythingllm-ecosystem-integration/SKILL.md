---
name: anythingllm-ecosystem-integration
description: Three-way AnythingLLM/PostgreSQL/Self-Learning integration with decision gate governance.
author: Altair
version: 1.2.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AnythingLLM ↔ PostgreSQL ↔ Self-Learning Integration

Three-way integration connecting AnythingLLM workspaces with PostgreSQL ecosystem schema and self-learning loop, featuring a governance decision gate aligned with Brian's documented wishes.

## Decision Gate (Governance)
Consult AnythingLLM as Brian's documented wishes before ANY decision: a consistency gate (AGREE/DISAGREE/UNKNOWN) that escalates DISAGREE verdicts to `altair.brian_decisions`.
Script: `/home/agents/workspace/scripts/decision_gate.py`
Design: `references/decision-gate-pattern.md`

## Trigger
- Daily cron for self-learning (recommended 02:00 CT)
- On-demand question answering from ecosystem DB
- After reconciliation runs (publish summaries)
- When project outcomes complete (lessons learned)

## Three-Way Architecture

### 1. AnythingLLM → PostgreSQL (Query Engine)
**Purpose**: Answer questions using ecosystem DB as RAG context
**Script**: `/home/agents/workspace/scripts/anythingllm_integration.py`
**Class**: `EcosystemQueryEngine`
**9 Allowed Queries**: budget_status, project_status, overdue_projects, overdue_tasks, budget_health, revenue_pipeline, hardware_assets, recent_tasks, intel_targets

### 2. PostgreSQL → AnythingLLM (Knowledge Publisher)
**Purpose**: Write insights, summaries, lessons to AnytingLLM workspaces
**Class**: `KnowledgePublisher`
**Methods**: create_document, publish_daily_summary, publish_lesson_learned, publish_pattern

### 3. Self-Learning Loop
**Purpose**: Observe outcomes → Extract patterns → Store in AnythingLLM → Use for decisions
**Class**: `SelfLearningEngine`
**Analyses**: project outcomes (cost/timeline variance), budget patterns, task completion patterns

## Self-Learning Analyses
1. **Project Outcomes** — Cost/timeline variance on completed projects → lessons learned
2. **Budget Patterns** — Monthly spend rates >80% → pattern alerts
3. **Task Patterns** — Completion rates <50% by type/category → pattern alerts

## Primary Write Method: Direct SQLite (no API key needed)

AnythingLLM uses SQLite. Direct DB insert + file copy is the reliable write path.

**DB**: `/home/successbrian/anything-llm/storage/anythingllm.db`
**Storage dir**: `/home/successbrian/anything-llm/storage/documents/custom-documents/`
**Workspace table**: `workspaces` (columns: id, name, slug)
**Document table**: `workspace_documents` (columns: docId, filename, docpath, workspaceId, metadata, pinned, watched)

Script: `scripts/anythingllm-push-doc.py`
```bash
python3 scripts/anythingllm-push-doc.py /tmp/doc.json workspace-slug
```

Doc JSON format:
```json
{
  "id": "unique-doc-id-v1",
  "title": "Document Title",
  "docAuthor": "Agent Name",
  "description": "Brief description",
  "docSource": "source",
  "chunkSource": "category",
  "published": true,
  "wordCount": 500,
  "pageContent": "Full text..."
}
```

## Configuration
```bash
ANYTHINGLLM_URL=http://localhost:3000          # PORT 3000 — not 3001
ANYTHINGLLM_API_KEY=<set in env>              # Not required for SQLite write
WORKSPACE_SLUG=ecosystem-brain
DB_HOST=/var/run/postgresql
DB_USER=successbrian
DB_NAME=altair
```

## Service Info
- Running: K11 Alpha, `anythingllm.service`, active since Aug 30 03:00 CDT
- PID: `ps aux | grep anything-llm`
- Embedding: qwen2.5:7b via local Ollama (not external API)
- Restart: `sudo systemctl restart anythingllm`

## Cron (Recommended)
```bash
0 2 * * * python3 /home/agents/workspace/scripts/anythingllm_integration.py learn >> /home/agents/workspace/logs/self_learning.log 2>&1
```

## Dependencies
- `daily-reconciliation` — Reconciliation data feeds self-learning
- `ecosystem-schema-migration` — Unified schema with all tables
- `ecosystem-orchestration` — Higher-level orchestration

## Reference Documents
- `references/anythingllm_integration_script.md` — Integration script API reference
- `references/workspace-income-stream-mapping.md` — AnythingLLM workspaces mapped to 4 money_flow streams
- `references/decision-gate.md` / `references/decision-gate-pattern.md` — Governance decision gate
- `references/learning-loop.md` — Self-learning loop design
- `references/anythingllm-systemd-port-conflict.md` — Diagnosing/fixing duplicate systemd units and EADDRINUSE on port 3000

## Common Pitfalls
1. **API key missing** — Writes fail gracefully; SQLite method bypasses this
2. **Port wrong** — AnythingLLM is on port 3000, NOT 3001
3. **Duplicate systemd unit causing EADDRINUSE** — Two units (`anythingllm.service` + `anythingllm-server.service`) may both try to bind port 3000. Check with `systemctl list-unit-files | grep anythingllm`. If both exist, the legacy `anythingllm-server.service` is the duplicate — stop/disable it. The canonical unit is `anythingllm.service`.
4. **Collector dependency pointing to wrong unit** — `anythingllm-collector.service` may have `Wants=anythingllm-server.service` (legacy). Update to `Wants=anythingllm.service` so it attaches to the canonical server, then `systemctl daemon-reload && systemctl restart anythingllm-collector`.
5. **JSONB source_urls** — Mixed array/object types require type checking
6. **Content migration** — launch_date is text, may be empty
7. **Tasks without project_id** — Must allow NULL project_id in tasks table
8. **YouTube transcripts disabled** — Capture available metadata anyway; create intelligence document manually. See `references/youtube-video-intelligence-process.md`
9. **API auth required for programmatic access** — The `/api/v1/*` endpoints on port 3000 require `ANYTHINGLLM_API_KEY` in the `Authorization: Bearer <key>` header. Health endpoint `/api/v1/health` redirects to web UI (HTML), not JSON. Without API key, all API calls return 403 "No valid API key found". For health checks from cron/agents, either configure API key in env or use the SQLite direct-write method (which bypasses API entirely). (Discovered Sep 17 2026 during ecosystem health check cron.)
