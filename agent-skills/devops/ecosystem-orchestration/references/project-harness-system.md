# Project Harness + Mountain North Research Engine — Running Systems

**Aug 30, 2026.** Active cron-driven orchestration scripts.

## Project Harness (`project_harness/harness.py`)

**Schedule:** 8am, 12pm, 4pm, 9pm CT (cron job `93836cc9e44d`)

**Responsibilities:**
1. Gate checking — refresh all `money_flow_gates` via `source_query`
2. Project management — scan all planning-stage projects, identify stalled ones
3. Gate enforcement — block advancement of gate-blocked projects (LOW priority monitoring task)
4. Escalation — create advancement tasks for stale non-blocked projects
5. Phase management — create phase sub-projects for streams whose gates are passing
6. Reporting — push JSON status to AnythingLLM workspace 14 + append to `plans/HARNESS_STATUS.md`

**Gate enforcement logic:**
- If `blocked_gates` not empty → create LOW-priority "gate-blocked" task (7-day dedup)
- If stale threshold exceeded → escalate with HIGH/medium urgency (72h dedup)
- SBOS health gate checked first — if unhealthy, ALL projects show as blocked

**Key outputs:**
- Tasks inserted into `ecosystem_central.public.tasks` (worker_type=`scout`)
- JSON docs written to `/home/successbrian/anything-llm/storage/documents/custom-documents/project-harness-*.json`
- SQLite INSERT into AnythingLLM workspace 14 `workspace_documents` table
- Markdown append to `/home/agents/workspace/plans/HARNESS_STATUS.md`

**Dependencies:** `psycopg2`, `sqlite3`, `subprocess` (for systemctl health check)

---

### ⚠️ Aug 31 BUGS — Status Update (Sep 02, 2026)

| Bug | Description | Status |
|-----|-------------|--------|
| #1 | Stalled detection join condition (wrong table join) | Unverified — run `get_stalled_projects()` SQL to confirm |
| #2 | Escalation blocked by gate-blocked elif chain | **FIXED** — escalation fires independently; confirmed 25 escalation tasks created Sep 02 |
| #3 | Gate-blocked projects get only LOW-priority docs tasks | Still true — no urgency mechanism for long-blocked projects |
| #4 | Phase creation requires ALL gates passed | Still true — streams with partial gate progress never create phases |
| #5 | 13 revenue gates all at 0% — structural gate-health problem | Still true — harness monitors but cannot drive gate progress |
### 🔧 RECOMMENDED FIXES (Priority Order)

| Priority | Fix | Status |
|----------|-----|--------|
| **P0** | Fix stalled detection join condition | Unverified — verify with corrected SQL |
| **P0** | Decouple escalation from gate-blocked logic | **FIXED** (Sep 02) — escalation fires independently |
| **P1** | Add "stuck in gate-blocked" escalation (age > threshold while blocked) | Still needed |
| **P1** | Add gate-progress ownership: assign gate-advancement tasks to relevant VPs | Not started |
| **P2** | Make phase creation work with PARTIAL gate progress (create prep phases) | Not started |
| **P2** | Add "revenue gate health" summary to report — flag 0% money gates explicitly | Not started |

---

### Ground-Truth Verification Queries (Run Before Trusting Harness Output)

```bash
# Real stalled projects (corrected join)
psql -U successbrian -d ecosystem_central -c "
SELECT p.id, p.title, p.priority, p.created_at,
       MAX(t.created_at) as last_task
FROM public.projects p
LEFT JOIN public.goals g ON g.id = p.goal_id
LEFT JOIN public.tasks t ON (t.entity_type = 'project' AND t.entity_id = p.id)
                        OR (t.entity_type = 'goal' AND t.entity_id = g.id)
WHERE p.status = 'planning'
GROUP BY p.id, p.title, p.priority, p.created_at
HAVING MAX(t.created_at) IS NULL
    OR MAX(t.created_at) < NOW() - INTERVAL '7 days'
ORDER BY p.priority DESC, p.created_at;"

# Gate-blocked projects by age
psql -U successbrian -d ecosystem_central -c "
SELECT p.id, p.title, p.priority, p.created_at,
       NOW() - p.created_at as age,
       -- would need to compute blocked_gates from stream_gates
FROM public.projects p
JOIN public.goals g ON g.id = p.goal_id
WHERE p.status = 'planning'
  AND p.created_at < NOW() - INTERVAL '14 days'
ORDER BY p.created_at;"
```

---

### Current State Snapshot (Sep 02 08:23 Run)

| Metric | Value |
|--------|-------|
| Total planning projects | 34 |
| Critical priority | 8 (oldest: 24 days, threshold: 3d) |
| High priority | 16 (oldest: 24 days, threshold: 7d) |
| Medium priority | 10 (oldest: 51 days, threshold: 14d) |
| Stalled reported (7d no tasks) | 0 — genuinely not stalled |
| Escalation tasks created (pre-run) | 25 (16 HIGH, 9 MEDIUM) |
| Escalation tasks created (cron run) | 0 — correct dedup suppression |
| Gates passed | 2/15 (sbos_health, trafficstreemz_campaigns) |
| Revenue gates at 0% | 13/15 |

**Sep 02 Key Findings:**
- Escalation logic IS working — 25 escalated tasks created in pre-run across HIGH and MEDIUM priorities
- Dedup suppression is correct behavior: pre-run (08:00) created tasks, cron run (08:23) suppressed duplicates (72h escalation dedup, 168h gate-blocked dedup)
- 0 stalled projects — projects have task activity within 7 days
- The real problem: 34 planning projects keep getting escalation tasks but never advance — age is a symptom, the root blocker is 13 revenue gates all at 0%
- Most aged project: "Kill Node Zero SSH tunnel post-migration" at **51 days** (threshold: 14d)

## Mountain North Research Engine (`mountain_north/research_engine.py`)

**Schedule:** 6:15am, 10:15am, 2:15pm, 10:15pm CT (cron job `58bda4faba01`)

**Responsibilities:**
1. Check gate status for `mountain_north_rural_dispatch` stream
2. Monitor Mountain North projects (1748, 1749, 1750) — status, task counts, age
3. Generate new angle ideas (4 queries: MT/ID/WY plumber shortage, rural service trends, Le-Vel opportunity, rural economic trends)
4. Create research tasks in ecosystem_central for worker agents
5. Push status docs to AnythingLLM workspace 14
6. Append to `RURAL-SERVICE-NETWORK.md` plan doc

**Key outputs:**
- Research tasks (worker_type=`scout`) for new angle investigation
- JSON status docs to AnythingLLM workspace 14
- Markdown status section appended to `/home/agents/workspace/RURAL-SERVICE-NETWORK.md`

**Note:** Uses `requests` for web queries (not `hermes_tools`). Queries `ecosystem_central` directly.

## Both Scripts Share

- Same DB: `ecosystem_central` via psycopg2
- Same AnythingLLM push pattern: write JSON to `custom-documents/`, INSERT into `workspace_documents`
- Same dedup strategy: check `tasks` table for recent similar tasks before inserting
- SafeEncoder for datetime JSON serialization

## AnythingLLM Push Pattern (Python + SQLite)

```python
import sqlite3, json, os
from datetime import datetime

doc_id = f"report-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
filepath = f"/home/successbrian/anything-llm/storage/documents/custom-documents/{doc_id}.json"
os.makedirs(os.path.dirname(filepath), exist_ok=True)
with open(filepath, 'w') as f:
    json.dump(report, f, indent=2, cls=SafeEncoder)

conn = sqlite3.connect("/home/successbrian/anything-llm/storage/anythingllm.db")
cur = conn.cursor()
cur.execute("SELECT MAX(id) FROM workspace_documents")
max_id = (cur.fetchone()[0] or 0) + 1
now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
cur.execute("""
    INSERT INTO workspace_documents (id, workspaceId, docId, filename, docpath, createdAt, lastUpdatedAt)
    VALUES (?, 14, ?, ?, ?, ?, ?)
""", (max_id, doc_id, f"{doc_id}.json", filepath, now, now))
conn.commit()
conn.close()
```

**docId must be unique** — use `%H%M%S` (seconds) not just `%H%M` (minutes) or rapid re-runs collide with `UNIQUE constraint failed`.
