# Decision Orchestration — Full Integration Design (Aug 19, 2026)

Brian's directive: AnythingLLM knowledge must be considered for EVERY discussion and decision — huddles, pow-wows, agents, all systems. Constantly learning.

## The Problem
- `altair.brian_decisions` = 0 rows ever (critical decisions never reach Brian)
- Agents decide autonomously without consistency check vs Brian's documented wishes
- No learning loop: decisions don't feed back to knowledge base
- No awareness of day-to-day environment changes

## Architecture — 6 Components

### 1. AnythingLLM as Source of Truth (PRIME DIRECTIVE) — DONE
Rule in: memory, `ecosystem-orchestration`, `agent-architecture`, `model-fleet-locked`, `lyra-auto-healing`, uploaded into AnythingLLM itself.

### 2. Decision Gate — BUILT (`decision_gate.py`)
Retrieve Brian's docs → 550B judges → AGREE/DISAGREE/UNKNOWN → route.
See `references/decision-gate.md`

### 3. Brian Escalation Path — BUILT (write side)
`escalate()` writes DISAGREE to `altair.brian_decisions` (verified).
**GAP:** read-side surfacer so Brian actually sees pending decisions.

### 4. Learning Loop — BUILT (`learn_loop.py`, cron every 30m)
Scans PostgreSQL learning sources → pushes to AnythingLLM → logs in `knowledge_sync_log`.
See `references/learn-loop.md`

### 5. Day-to-Day Environment Delta — DESIGNED
Daily scan of changes (provider status, market shifts, new docs, ecosystem state deltas) → feeds gate + triggers research.

### 6. Research Trigger — DESIGNED
When gate returns UNKNOWN or detects gap → targeted research → write findings to AnythingLLM.

## Known Limitations / Next Fixes
1. **Vector search broken** — numpy/lancedb corrupted; gate falls back to keyword retrieval
2. **Dual-DB split** — running AnythingLLM (35K docs) vs old path (69K docs)
3. **Brian surfacer** — read `brian_decisions` → notify Brian
4. **Spreader** — jam analysis + free windows → concrete job moves

## Build Order
1. Fix numpy/lancedb (unlock semantic retrieval)
2. Fix dual-DB split (one authoritative AnythingLLM)
3. Build Brian surfacer
4. Build spreader (schedule_orchestrator + calendar_capture free windows)
5. Build environment delta scanner
6. Wire gate into huddles/pow-wows as mandatory step