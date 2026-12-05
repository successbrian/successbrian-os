# Paperclip Patterns Adapted for SBOS — Jul 28, 2026

Paperclip (github.com/paperclipai/paperclip, 44K stars) is an agentic company orchestrator. We studied its architecture and adapted key patterns to SBOS.

## Patterns Adapted

### 1. CheckResult → sbos_checks.py
Paperclip has a structured check system: `{name, status: pass|warn|fail, message, canRepair, repair()}`. Every check can auto-repair.

Our implementation: `sbos_checks.py` with 4 checks running every 30 min:
- SearXNG throughput (completions > 10/hr?)
- Goal coverage (critical orphans?)
- Completion loops (same task completed 3+ times?)
- Improvement ledger (any improvements recorded?)

### 2. QA Role → verify_result() + loop detection
Paperclip has a dedicated QA agent that never builds, only verifies. We implemented this as automated gates in the worker pipeline rather than a separate agent.

### 3. CEO Heartbeat → ceo_heartbeat.py
Paperclip's CEO reviews company strategy periodically. Our CEO heartbeat runs every 4 hours and checks:
- Goal debt (creating vs completing)
- Task quality (% detailed completions)
- Improvement velocity (are we getting better?)
- Intel health (inbox growth)

### 4. Board Approval → Goal Resilience escalation
Paperclip requires board approval before growing the team. Our goal resilience engine escalates to Brian when 3 different approaches fail.

### 5. Company Templates → (pending)
Paperclip has 16 pre-built team templates. We have this as goal 269 but not yet built.

## What Paperclip Has That We Don't
- Budget tracking per agent
- React UI dashboard
- Plugin ecosystem
- Cloud deployment

## What We Have That Paperclip Doesn't
- Improvement velocity scoring (0-100 FLYING)
- Metric delta tracking (before→after)
- Pipeline-specific monitoring (SearXNG, holehe, enrich)
- Intel inbox (serendipity capture)
- Goal resilience (different strategies, not just retries)
