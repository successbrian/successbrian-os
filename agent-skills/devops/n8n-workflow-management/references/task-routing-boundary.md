# Task Routing Boundary — HWQ vs n8n

**Source:** Initiative 14 scope document (`/home/successbrian/workspace/docs/operations/initiative-14.md`)

**Rule:** "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)."

---

## Decision Test

Before building anything, ask: **"Could this be a single `task_type` row in `high_volume_work_queue`?"**

- **YES** → HWQ (Initiative 14), NOT n8n
- **NO** → n8n (Initiative 16)

---

## Classification Table

| Task | Layer | Why |
|------|-------|-----|
| `echo "test" >> /tmp/log` | HWQ (shell) | Single shell command |
| `SELECT COUNT(*) FROM people.people` | HWQ (sql) | Single SQL statement |
| `curl -s https://api.example.com/health` | HWQ (http) | Single HTTP request |
| `/opt/scripts/backup.sh` | HWQ (process) | Single script execution |
| `df -h /` | HWQ (monitor) | Single health check |
| MSV enrichment: query→enrich→write→mark | **n8n** | Multi-step, conditional, needs retry/visual |
| Oliabo daily sends: query→wrap→send→log | **n8n** | Multi-step, time-zone gating, webhook resume |
| Enrichment pipeline: MSV→Holehe→Social→Vera→Identity→Score | **n8n** | 6 stages, conditional routing, staggered timing |
| Search engine: n8n calls HTTP endpoints at :9100 | **n8n** | Orchestration layer for stateless service |
| Production reactions: --fix-msv/oliabo/revenue | **n8n** | Visual workflows for auto-fix engine |

---

## HWQ Schema

```sql
successbrian_os.high_volume_work_queue:
- id: bigint PK
- task_type: text (shell|sql|http|process|monitor)
- description: text
- status: text (pending|in_progress|done|failed)
- assigned_to: text (worker name)
- assigned_by: text
- created_at/updated_at/started_at/completed_at: timestamptz
- result: text
```

**Worker:** `gamma-worker-K11-ALPHA-31386` (active)

---

## n8n Triggers (What n8n Owns)

- Conditional branching (Switch nodes)
- Retry with exponential backoff
- Webhook endpoints (resume URLs for Wait nodes)
- Visual execution monitoring (n8n UI)
- Multi-step orchestration with state
- Cron scheduling with timezone awareness
- Error handling (Catch nodes)

---

## Integration Pattern

n8n workflows can delegate simple atomic steps to HWQ:

```sql
-- From n8n PostgreSQL node:
INSERT INTO successbrian_os.high_volume_work_queue (task_type, description)
VALUES ('http', 'curl -X POST ...');
```

HWQ worker executes, n8n polls for completion or uses webhook callback.

---

## Anti-Pattern

❌ Building an n8n workflow for: `SELECT COUNT(*) FROM table`
❌ Building an n8n workflow for: `echo "log" >> file`
❌ Building an n8n workflow for: single curl request

These are **HWQ tasks**. n8n = **complex orchestration only**.