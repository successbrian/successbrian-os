# HWQ vs n8n Task Routing Boundary

**Established:** 2026-09-14 (from initiative-14.md scope document)
**Source:** Brian's directive: "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)"

---

## The Rule

| Layer | Handles | Task Types | Infrastructure |
|-------|---------|------------|----------------|
| **HWQ** (Initiative 14 / Operations) | **Simple atomic tasks** | `shell`, `sql`, `http`, `process`, `monitor` | `successbrian_os.high_volume_work_queue`, `gamma-worker-K11-ALPHA-31386` |
| **n8n** (Initiative 16 / N8N Automations) | **Complex multi-step workflows** | Conditional routing, retries with backoff, webhook endpoints, visual monitoring, multi-stage pipelines | Node Zero (srv1485029, 100.118.196.66:5678), bare-metal systemd + SQLite |

---

## Classification Guide

### → HWQ (Simple Atomic Tasks)
- Single shell command: `echo`, `ls`, `df -h`, scripts
- Single SQL statement: `SELECT COUNT(*)`, `INSERT`, `UPDATE`
- Single HTTP request: `curl -s https://api.example.com/health`
- Single process execution: `/opt/scripts/backup.sh`
- Single monitor action: health checks, metric collection
- **Pattern:** One operation, no conditional logic, no retry orchestration, no webhook resume

### → n8n (Complex Workflows)
- Multi-stage pipelines: MSV → Holehe → Social → Vera → Identity → Scoring
- Conditional branching: if/else routing based on data
- Retry with exponential backoff: failed steps retry automatically
- Webhook endpoints: resume URLs, Twilio inbound, form submissions
- Visual execution monitoring: need to see node-by-node execution
- Time-zone gated sends: 6am-2pm local with tracking pixel injection
- Multi-step orchestration with state: job records, execution IDs, resume URLs
- **Pattern:** Multiple operations, conditional logic, retry orchestration, webhook resume, visual debugging needed

---

## Anti-Patterns (Enforced)

| ❌ Don't | ✅ Do |
|----------|------|
| Put simple shell/sql/http tasks in n8n | They belong in `high_volume_work_queue` (Init 14) |
| Use n8n for single atomic operations | Use HWQ — lower overhead, simpler |
| Build retry logic in shell scripts | Use n8n's built-in retry/backoff |
| Poll for completion in cron | Use n8n webhook resume URLs |

---

## Integration Pattern

**n8n delegates simple tasks to HWQ:**
```sql
-- In n8n PostgreSQL node or HTTP Request node:
INSERT INTO successbrian_os.high_volume_work_queue (task_type, description)
VALUES ('sql', 'SELECT COUNT(*) FROM people.people WHERE created_at > NOW() - INTERVAL ''1 hour''');
```

**HWQ reports completion** → n8n can poll or use webhook callback (future enhancement).

---

## Current Worker

| Worker | Address | Capability |
|--------|---------|------------|
| `gamma-worker-K11-ALPHA-31386` | K11-ALPHA (Alpha SBOS) | Processes HWQ tasks: shell, sql, http, process, monitor |

---

## Related Initiatives

| Initiative | ID | Purpose |
|------------|----|---------|
| Operations (includes HWQ) | 14 | Core enrichment domain + HWQ infrastructure |
| N8N Automations | 16 | Temporary orchestration layer for complex special-circumstance workflows |

---

## Verification Queries

```sql
-- Check HWQ queue status
SELECT status, COUNT(*) FROM successbrian_os.high_volume_work_queue GROUP BY status;

-- Check n8n workflows on Node Zero
ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT name, isArchived, active FROM workflow_entity;"'

-- Verify boundary: no simple tasks in n8n
-- (manual review of workflow_entity nodes for shell/sql/http single-step workflows)
```