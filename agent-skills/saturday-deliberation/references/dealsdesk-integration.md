# DealsDesk Integration Notes (2026-07-18)

## Context
Added DealsDesk as the 9th agent persona to the Saturday Deliberation pipeline. This was prompted by the realization that DealsDesk (marketplace arbitrage, eBay grading engine, Buy Score formula, cash buyer pipeline, price verification authority) is the core revenue engine and should participate in weekly strategic deliberation.

## Changes Made

### agent_personas.py
- Added `DEALSDESK_SYSTEM_PROMPT` — full system prompt covering:
  - eBay grading engine (Buy Score = eBay Median Sold / Asking Price × Condition × Liquidity)
  - Marketplace arbitration (price verification, snipe alerts, liquidity scoring)
  - Cash buyer pipeline management
  - Revenue operations (snipe alerts, price verification authority)
- Added `dealsdesk` to `AGENT_PERSONAS` dict
- Updated `TASK_TAG_TO_AGENTS` mapping with 10 DealsDesk tags:
  - `cash-buyers`, `monetization`, `revenue`, `verification`
  - `redis`, `marketplace`, `grading`, `arbitrage`, `pricing`, `snipe-alerts`

### Verification
```bash
# Test import and agent loading
python3 -c "
import sys
sys.path.insert(0, '.')
from agent_personas import AGENT_PERSONAS, TASK_TAG_TO_AGENTS
print(f'Agents loaded: {len(AGENT_PERSONAS)}')
for name in AGENT_PERSONAS:
    print(f'  - {name}')
print(f'DealsDesk tags: {TASK_TAG_TO_AGENTS.get(\"dealsdesk\", [])}')
"
# Output: Agents loaded: 9, DealsDesk tags: 10 items
```

## Dry-Run Test Results (2026-07-18)

```bash
python3 saturday_deliberation.py --dry-run --max-tasks 2
```

**Result**: Exit 0 (clean), imports resolve, token reports generate, procurement tracks 3 pending devices / 1 model / 1 training job.

**ISSUE DISCOVERED**: Provider returning empty output for all test agents:
```
ERROR: No output from provider (altair)
ERROR: No output from provider (lyra)
ERROR: No output from provider (meghan-gamma)
```

**Current provider**: `nvidia/nemotron-3-ultra-550b-a55b:free` via Kilo Gateway
**Observed provider rotation in session**: `deepseek-chat` → `claude-fable-5` (Kilo) → `nemotron-3-ultra` (Kilo, current) — all within <2hr window

## Root Cause Hypotheses

1. **Kilo Gateway rate limit / quota exhaustion** — Nemotron free tier may have stricter limits
2. **Prompt format mismatch** — Nemotron may expect different message format (system/user/assistant roles)
3. **Kilo Gateway auth issue** — `hermes auth list` may show exhausted status not being checked correctly
4. **Timeout/streaming issue** — Model may be streaming but handler not collecting chunks

## Next Steps (Before Full Deliberation Run)

1. **Diagnose provider output** — Test `hermes chat -q "test" --model nvidia/nemotron-3-ultra-550b-a55b:free --provider kilocode` directly
2. **Check auth status** — `hermes auth list --profile altair --json` for exhausted providers
3. **Test fallback chain** — Force fallback to `google/gemini-2.5-flash` (OpenRouter) to verify chain works
4. **Add provider health check** — Pre-flight check in `provider_fallback.py` before deliberation run

## Files Modified
- `/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/agent_personas.py` (patched)
- `/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/SKILL.md` (updated agents list + changelog)