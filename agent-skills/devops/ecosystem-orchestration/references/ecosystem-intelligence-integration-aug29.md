# Ecosystem Intelligence Integration Patterns (Aug 29, 2026)

## Overview
This reference documents the complete ecosystem intelligence integration system built on Aug 29, 2026, connecting:
- Serendipity Mini-Dig pipeline (tangential research capture → multi-round analysis)
- SBOS Task Router (AI task queue → SBOS tasks table)
- Ecosystem Integrator (Knowledge Bridge, Agent Dreams, Question Engine → downstream)
- Librarian Cleanup (de-duplication, conflict resolution, staleness detection)
- Brian Todo Dashboard (real-time BRIAN vs AI task separation)

## Architecture Flow

```
NEW INTELLIGENCE (KB messages, dreams, questions, discoveries)
         │
         ▼
    AI Tasks? ←→ YES → ai_task_queue table
         │                              │
         │                     (sbos_task_router every 4h)
         │                              │
         │                              ▼
         │                    tasks table (SBOS)
         │                    assigned to: dealsdeck
         │                    worker_type: orchestrator
         │
    NO  ▼
    Brian Todo (calls, emails, sourcing decisions)
         │
         ▼
    brian_goals (long-term goal progress tracking)
```

## Key Integration Points

### 1. Knowledge Bridge Ingestion (`ecosystem_integrator.py`)
```python
# Reads KB messages from last hour
messages = db_execute("""
    SELECT id, source_agent, message, urgency, created_at
    FROM knowledge_bridge
    WHERE created_at > NOW() - INTERVAL '1 hour'
    ORDER BY created_at DESC LIMIT 20
""", fetch=True)

# Routes: urgent → brian_todo, routine → ai_task_queue
```

### 2. Agent Dreams Extraction (Graceful Degradation)
```python
# Handles permission-blocked agent_dreams table
try:
    dreams = db_execute("SELECT ... FROM altair.agent_dreams ...", fetch=True)
except Exception:
    try:
        dreams = db_execute("SELECT ... FROM agent_dreams ...", fetch=True)
    except:
        return 0  # Gracefully skip if blocked
```

### 3. Question Engine Synthesis
```python
# Routes unanswered questions to AI tasks
questions = db_execute("""
    SELECT id, question, target, asker
    FROM question_engine
    WHERE answered_at IS NULL AND target IN ('dealsdeck', 'meghan-alpha', 'all')
    ORDER BY created_at DESC LIMIT 20
""", fetch=True)

# Price-related questions → high-priority AI tasks
if 'price' in q_lower or 'nvme' in q_lower or 'gpu' in q_lower:
    # Create AI task for DeepSeek/Groq
```

### 4. SBOS Task Feedback Loop
```python
# Pushes pending AI tasks to SBOS tasks table
pending = db_execute("""
    SELECT id, priority, category, action, context_json, notes
    FROM ai_task_queue WHERE status = 'pending' ORDER BY priority DESC LIMIT 10
""", fetch=True)

for row in pending:
    db_execute("""
        INSERT INTO tasks (title, description, status, priority, assigned_to, 
                          worker_type, due_date, created_by, entity_id, entity_type)
        VALUES ('AI: ' + action, desc, 'pending', db_priority, 
                'dealsdeck', 'orchestrator', due_date, 'ecosystem-integrator', task_id, 'ai_task_queue')
    """)
    db_execute("UPDATE ai_task_queue SET status='routed', assigned_agent='dealsdeck' WHERE id=%s", params=[task_id])
```

### 4. SBOS Task Router (`sbos_task_router.py`)
```python
# Routes AI tasks from ai_task_queue → tasks table
# Audits brian_todo for misrouted tasks
# Syncs to brian_goals
# Records every run in agent_learnings
```

### 5. Ecosystem Integrator (`ecosystem_integrator.py`) - Every 6 Hours
```python
# 5-Stage Integration Cycle:
# 1. INGEST: Knowledge Bridge messages
# 2. EXTRACT: Agent Dreams (with permission handling)
# 3. SYNTHESIZE: Question Engine → AI tasks
# 4. FEEDBACK: SBOS tasks table
# 5. HEALING: Pipeline failure detection
```

### 6. Librarian Cleanup (`lib/librarian.py`) - Every 2 Hours
```python
# 6-Stage Cleanup Cycle:
# 1. DE-DUP: Remove duplicate tasks
# 2. CONFLICTS: Resolve Brian/AI queue conflicts
# 3. RECONCILE: Mark completed AI tasks
# 4. STALENESS: Flag overdue/stale tasks
# 5. BACKUP: Verify pipeline freshness
# 6. CLEANUP: Archive old learnings
```

## Task Classification Rules

| Category | Destination | Examples |
|----------|-------------|----------|
| `seller_outreach`, `build_revenue` | brian_todo (human-only) | Calls, emails, negotiations |
| `data_fix`, `web_enrichment`, `platform_setup`, `system_improvement`, `intel_brokerage` | ai_task_queue (AI-autonomous) | Scraping, DB updates, web research |
| `hardware`, `commodity` | DealsDesk tasks | GPU sourcing, mining claims |
| `geo_campaign` | Oliabo Lead tasks | Regional lead campaigns |

## Verification Queries

```sql
-- Verify task separation maintained
SELECT DISTINCT category FROM brian_todo WHERE status='pending';
-- Should ONLY contain: seller_outreach, build_revenue

SELECT DISTINCT category FROM ai_task_queue WHERE status!='completed';
-- Should EXCLUDE: seller_outreach, build_revenue

-- Verify SBOS routing working
SELECT COUNT(*) FROM tasks WHERE status='pending' AND created_by IN ('ai-task-router','ecosystem-integrator');
-- Should be > 0 when AI tasks exist

-- Verify learning loop active
SELECT COUNT(*) FROM agent_learnings WHERE created_at > CURRENT_DATE;
-- Should be > 50 daily
```

## Cron Schedule

| Job | Schedule | Script |
|-----|----------|--------|
| `sbos-task-router` | Every 4h (0 */4 * * *) | `python3 sbos_task_router.py` |
| `ecosystem-integrator` | Every 6h (0 */6 * * *) | `python3 ecosystem_integrator.py` |
| `librarian` | Every 2h (0 */2 * * *) | `python3 lib/librarian.py` |
| `daily-learning-report` | 6am CT | `python3 daily_learning_report.py` |
| `daily-knowledge-distill` | 9:30pm CT | `python3 daily_knowledge_distill.py` |

## Key Learnings (Aug 29, 2026)

1. **Permission Handling**: `agent_dreams` table is permission-blocked for `successbrian` - use try/except with fallback to `agent_dreams` (without schema) and graceful skip.

2. **GROUP BY JSON Fix**: Use subquery pattern for calculated columns:
   ```sql
   SELECT seller_type, COUNT(*) FROM (
       SELECT COALESCE(CASE WHEN seller_notes::jsonb ? 'seller_type' THEN seller_notes::jsonb->>'seller_type' ELSE 'unknown' END, 'unknown') as seller_type
       FROM ebay_sellers
   ) t GROUP BY seller_type ORDER BY count DESC;
   ```

3. **datetime.utcnow() Deprecation**: Use `datetime.datetime.now(timezone.utc)` instead.

4. **SBOS Tasks Table**: Uses `public.tasks` with columns: `title, description, status, priority, assigned_to, worker_type, due_date, created_by, entity_id, entity_type, updated_at`. No `notes`, `tags`, `payload`, `category`, `source` columns.

4. **Worker Type Mapping**: Agent names → worker types: `dealsdeck`→`dealsdeck`, `oliabo`→`oliabo-lead`, `altair`→`altair`.

5. **Learning Loop**: Every integration run records to `agent_learnings` with source tags: `sbos_task_router`, `ecosystem_integrator`, `librarian`.

## Related Files

- `/home/dealsdesk/scripts/sbos_task_router.py` — Main router
- `/home/dealsdesk/scripts/ecosystem_integrator.py` — Full integration cycle
- `/home/dealsdesk/scripts/lib/librarian.py` — Cleanup agent
- `/home/dealsdesk/scripts/daily_learning_report.py` — Daily report
- `/home/dealsdesk/scripts/brian_todo_dashboard.py` — Dashboard