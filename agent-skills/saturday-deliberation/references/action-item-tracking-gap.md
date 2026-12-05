# Action Item Tracking Gap — Task 26 Analysis

**Date**: 2026-07-18  
**Role**: Meghan Gamma (CEO / Revenue Operations)  
**Context**: Saturday deliberation produces rich signal across 4 PostgreSQL tables but has ZERO structured extraction-to-execution pipeline for action items.

## Current State (What Exists)

### PostgreSQL Signal Sources (deliberation_store.py)
- `deliberation_disagreements` — agent disagreements with severity, resolution_status
- `deliberation_deep_research` — research topics with gold_discoveries, usefulness_score
- `deliberation_procurement` — device/model/training proposals with status (approved/rejected)
- `deliberation_tasks` — per-task deliberation results with resolution_status, resolution_notes, verification_notes

### Verification Loop (verification_loop.py)
- `ResolutionStatus` enum: pending, resolved, stagnant, superseded, deferred (NO in_progress, blocked)
- `ensure_resolution_fields()` — only ensures tracking fields exist, NO extraction
- `verify_previous_fixes()` — checks verification_notes on resolved tasks, NO action extraction
- `build_gamma_bridge()` — syncs pending P8+ tasks to Gamma, NO action item structure
- `get_stagnant_tasks(days=14)` — flags >2 week unresolved, NO escalation action

### Tasks JSON
- 26 tasks all with `resolution_status: "pending"` and NO action_items, assignee, deadline fields

## What's Missing (The Gap)

### No Action Item Extraction
- No parser for: agent opinions → action items
- No parser for: disagreements → resolution actions
- No parser for: gold discoveries → follow-up actions
- No parser for: approved procurement → execution actions

### No Ownership/Assignment Logic
- No routing: revenue/monetization → Gamma, infra/hardware/training → Lyra, arbitrage/ops → Altair
- No assignee field on any source table

### No Deadline Management
- No deadline calculation based on priority + weekly cycle
- No deadline field on any source table

### No Status Tracking
- ResolutionStatus enum incomplete: missing `in_progress`, `blocked`, `verified`
- No status field on any source table

### No Weekly Rollover
- No Saturday process to carry forward incomplete items
- No escalation of overdue items
- No archive of completed items

### No Gamma Review
- `build_gamma_bridge()` sends pending tasks, NOT review packet
- No structured packet: {needs_decision, overdue, blocked, ready_for_verification, stats}

## Recommended Implementation

### New Module: `action_item_extraction.py`

```python
@dataclass
class ActionItem:
    id: str                           # act_{timestamp}
    session_id: int                   # deliberation session
    source: str                       # disagreements | deep_research | procurement | tasks
    source_id: str                    # PK from source table
    title: str
    description: str
    priority: int                     # 1=Critical, 2=High, 3=Medium, 4=Low
    category: str                     # revenue | infra | training | ops | research | procurement
    assignee_node: str                # gamma | lyra | altair | dealsdesk
    deadline: str                     # ISO datetime
    status: str                       # proposed | assigned | in_progress | blocked | done | verified
    created_at: str
    updated_at: str
    completed_at: Optional[str]
    verified_at: Optional[str]
    verification_notes: str
    rollover_count: int = 0
```

### Core Functions

1. **`extract_action_items(session_id: int) -> List[ActionItem]`**
   - Queries 4 source tables for items needing action
   - Disagreements with resolution_status IN ('pending','stagnant')
   - Deep research with gold_discoveries AND usefulness_score >= 7
   - Procurement with status = 'approved'
   - Tasks with resolution_status IN ('pending','stagnant') AND priority >= 8
   - Returns deduplicated, normalized ActionItem list

2. **`assign_ownership(items: List[ActionItem]) -> List[ActionItem]`**
   - category → assignee_node mapping
   - revenue/monetization/affiliate/content → gamma
   - infra/hardware/training/gpu → lyra
   - arbitrage/hardware_deals/prospecting/scraper → altair
   - marketplace/grading/cash_buyers → dealsdesk

3. **`calculate_deadlines(items: List[ActionItem], session_date: date) -> List[ActionItem]`**
   - Critical (1): session_date + 2 days
   - High (2): next Saturday
   - Medium (3): next Saturday + 1 week
   - Low (4): next Saturday + 3 weeks

4. **`weekly_rollover(current_items: List[ActionItem], session_id: int) -> List[ActionItem]`**
   - Increment rollover_count for in_progress/blocked items
   - Escalate: rollover_count >= 2 → priority++, status=blocked, add to Gamma packet
   - Archive: status IN ('done','verified') AND completed_at < session_date - 7d
   - Return updated active items

5. **`build_gamma_review_packet(items: List[ActionItem]) -> Dict`**
   ```json
   {
     "needs_decision": [...],      // blocked, priority=1, no clear owner
     "overdue": [...],             // deadline < now
     "blocked": [...],             // status=blocked
     "ready_for_verification": [...], // status=done, needs verify
     "summary": {"total": N, "by_node": {...}, "by_priority": {...}}
   }
   ```

6. **`persist_action_items(session_id: int, items: List[ActionItem])`**
   - Upsert to `deliberation_action_items` table
   - Update `deliberation_weekly_reviews.action_items_json`

7. **`deliver_action_items(session_id: int, items: List[ActionItem], gamma_packet: Dict)`**
   - PostgreSQL: via deliberation_store
   - Telegram: Gamma alert with packet summary
   - AnythingLLM: session doc with full action item list + Gamma packet

### PostgreSQL Schema Addition

```sql
CREATE TABLE IF NOT EXISTS deliberation_action_items (
    id TEXT PRIMARY KEY,
    session_id INTEGER NOT NULL,
    source TEXT NOT NULL,           -- disagreements | deep_research | procurement | tasks
    source_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    priority INTEGER NOT NULL,      -- 1=Critical, 2=High, 3=Medium, 4=Low
    category TEXT NOT NULL,         -- revenue | infra | training | ops | research | procurement
    assignee_node TEXT NOT NULL,    -- gamma | lyra | altair | dealsdesk
    deadline TIMESTAMPTZ NOT NULL,
    status TEXT NOT NULL,           -- proposed | assigned | in_progress | blocked | done | verified
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    verified_at TIMESTAMPTZ,
    verification_notes TEXT,
    rollover_count INTEGER DEFAULT 0,
    UNIQUE (session_id, source, source_id)
);

-- Add to deliberation_weekly_reviews
ALTER TABLE deliberation_weekly_reviews ADD COLUMN IF NOT EXISTS action_items_json JSONB;
```

### Integration Point

Add to `saturday_deliberation.py` after `deliver_effectiveness_report()` (~line 648):

```python
# Action Item Extraction & Tracking (Task 26)
from action_item_extraction import (
    extract_action_items, assign_ownership, calculate_deadlines,
    weekly_rollover, build_gamma_review_packet,
    persist_action_items, deliver_action_items
)

action_items = extract_action_items(session_id)
action_items = assign_ownership(action_items)
action_items = calculate_deadlines(action_items, datetime.now().date())
action_items = weekly_rollover(action_items, session_id)
gamma_packet = build_gamma_review_packet(action_items)

if not DRY_RUN and session_id:
    persist_action_items(session_id, action_items)
    deliver_action_items(session_id, action_items, gamma_packet)
    print(f"Action items: {len(action_items)} extracted, Gamma packet delivered")
```

## Evidence from Code Exploration

- `verification_loop.py` lines 20-35: ResolutionStatus enum missing in_progress/blocked/verified
- `verification_loop.py` lines 258-286: `build_gamma_bridge()` only sends pending P8+ tasks
- `verification_loop.py` lines 295-317: `verify_previous_fixes()` only checks verification_notes
- `deliberation_store.py` lines 63-82: `deliberation_tasks` has resolution fields, NO action_items
- `deliberation_store.py` lines 88-103: `deliberation_disagreements` has resolution_status, NO action_items
- `deliberation_store.py` lines 109-129: `deliberation_deep_research` has gold_discoveries, NO action_items
- `deliberation_store.py` lines 152-165: `deliberation_procurement` has status, NO action_items
- `deep_research_cycle.py` line 61: WeeklyResearchCycle has action_items List[str] but NO extraction logic
- `tasks.json`: 26 tasks all resolution_status='pending', NO action_items/assignee/deadline

## Priority

**HIGH** — This is the final missing link in the deliberation→execution chain. Weekly Review Cadence (Task 24) produces the three execution queues; Action Item Tracking (Task 26) feeds those queues with structured, owned, deadline-driven work items. Without this, Gamma receives "pending tasks" not "actionable work."