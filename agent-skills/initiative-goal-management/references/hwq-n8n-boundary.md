# HWQ/n8n Task Routing Boundary (from Initiative 14)

**Established:** 2026-09-14
**Source:** initiative-14.md scope document — "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)"

---

## The Boundary Rule

| Layer | Initiative | Handles | Task Types | Worker/Infra |
|-------|------------|---------|------------|--------------|
| **HWQ** | 14 (Operations) | **Simple atomic tasks** | `shell`, `sql`, `http`, `process`, `monitor` | `gamma-worker-K11-ALPHA-31386`, `successbrian_os.high_volume_work_queue` |
| **n8n** | 16 (N8N Automations) | **Complex multi-step workflows** | Conditional routing, retries, webhooks, visual monitoring, multi-stage pipelines | Node Zero bare-metal n8n (100.118.196.66:5678) |

---

## Classification Decision Tree

```
Is it a single atomic operation with no conditional logic?
    │
    ├─ YES → HWQ (Init 14)
    │       Examples:
    │       - SELECT COUNT(*) FROM people.people
    │       - curl -s https://api.example.com/health
    │       - df -h / | grep -v tmpfs
    │       - /opt/scripts/backup.sh
    │       - echo "test" >> /tmp/log
    │
    └─ NO (has any of: branching, retry, webhook, multi-stage, visual debug needed) → n8n (Init 16)
            Examples:
            - MSV → Holehe → Social → Vera → Identity → Scoring
            - Oliabo WF1: time-zone gated sends + tracking pixel + link wrap
            - Rural Freeze Prep: dispatch → wait (webhook resume) → check claim
            - Production tracker auto-reactions with conditional branching
```

---

## Anti-Patterns (Enforced in SOUL.md Red Lines)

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
-- In n8n PostgreSQL node:
INSERT INTO successbrian_os.high_volume_work_queue (task_type, description)
VALUES ('sql', 'SELECT COUNT(*) FROM people.people WHERE created_at > NOW() - INTERVAL ''1 hour''');
```

**HWQ reports completion** → n8n can poll or use webhook callback (future enhancement).

---

## Graph Representation

```
Operations (Init 14) ──feeds──► N8N Automations (Init 16)
      │                              │
      │ HWQ (simple tasks)           │ n8n (complex workflows)
      ▼                              ▼
gamma-worker                   Node Zero n8n
```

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