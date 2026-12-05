# Parallel vs Sequential Deliberation Execution Patterns

## Key Finding (Jul 19, 2026 — Session 8 vs Cron Run Comparison)

### Two Execution Modes

| Aspect | **Parallel (Main Session)** | **Sequential (Cron Subprocess)** |
|--------|-----------------------------|----------------------------------|
| **Trigger** | `delegate_task()` in active Hermes chat | `hermes run --skill saturday-deliberation` via cron |
| **Agent Knowledge** | **FULL** — all ecosystem skills, live DB, filesystem, web search, hardware state | **NONE** — stateless CLI, only sees prompt text |
| **Execution Time** | ~5-7 min for 26 tasks (3-5 agents parallel) | ~20-25 min for 26 tasks (sequential) |
| **Output Quality** | **Real deliberation** — agents reason with live data, cross-reference | **Simulated deliberation** — agents roleplay without knowledge access |
| **PostgreSQL** | ✅ Direct via `deliberation_store` | ✅ Direct via `deliberation_store` |
| **Telegram** | ✅ Real-time alerts | ✅ Real-time alerts |
| **AnythingLLM** | ✅ Session docs posted | ✅ Session docs posted |

### Why This Matters

**Cron runs produce "deliberation theater"** — the output format looks right (positions, confidence, consensus) but agents are hallucinating from prompt context only. They cannot:
- Query live PostgreSQL for current pipeline counts
- Check hardware state via `nvidia-smi`/`sensors`
- Search web for current pricing
- Access AnythingLLM workspaces for fresh knowledge
- Run skills (e.g., `dealsdesk-ecosystem`, `infrastructure-planning`)

**Main session runs produce REAL deliberation** — each agent has full ecosystem access. The consensus/disagreement reflects actual reasoning with current data.

### Design Decision (Jul 19)
**Accept sequential for cron, require manual for quality.**

- **Cron (Saturdays 8am-12pm CT)**: Runs sequential via `saturday_gate.py`. Still valuable — produces structured output, persists to PostgreSQL, alerts Telegram, updates AnythingLLM. Better than nothing.
- **Manual (anytime)**: Run `python3 saturday_deliberation.py` in main Hermes session. Produces true multi-agent deliberation with live knowledge. Use for important decisions.

### Implementation

**Runner detects mode automatically:**
```python
# In saturday_deliberation.py
try:
    from hermes_tools import delegate_task
    PARALLEL_MODE = True
except ImportError:
    PARALLEL_MODE = False  # Cron subprocess

if PARALLEL_MODE:
    # Use delegate_task with full agent personas
    results = delegate_task(tasks=[...])
else:
    # Fallback: sequential hermes CLI calls (no knowledge)
    for task in tasks:
        subprocess.run(['hermes', 'run', '--skill', 'saturday-deliberation', '--', 'task', task.id])
```

### Session 8 Evidence
- **Manual run** (this session): 48 `delegate_task` calls, ~800K tokens, real consensus on 23/26 tasks
- **Cron run** (would be): 26 sequential CLI calls, ~0 tokens (stateless), simulated output

### Recommendation
For any decision requiring **live ecosystem data** (hardware state, pipeline counts, revenue metrics, scout queue depths), run manually in main session. Cron is for maintenance cadence only.

### Related
- `references/session-8-2026-w29-full-real-jul18.md` — Session 8 full record (parallel mode)
- `saturday_gate.py` — cron entry point (sequential mode)
- `saturday_deliberation.py` — main runner (detects mode)