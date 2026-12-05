# Model Health Check Pattern

Recurring infrastructure check for the KiloCode gateway model fleet. Runs via `model-health-check.py` on a cron schedule.

## Process

1. **Run** `/home/agents/workspace/scripts/model-health-check.py`
   - Tests all 15 free models via KiloCode API
   - Writes results to `/home/agents/workspace/config/model-health.json`
   - Writes summary: OK/BAD_RESPONSE/ERROR/EXCEPTION counts
2. **Compare** with previous check at `/home/agents/workspace/config/model-health-previous.json`
   - Look for STATUS CHANGES (degradations): OK → BAD_RESPONSE, OK → ERROR, ERROR → EXCEPTION
   - Also note: ERROR → BAD_RESPONSE (different failure mode, may indicate partial recovery or new issue)
3. **Push to AnythingLLM** → SBOS Tools & Services workspace (slug: `sbos-tools-services`)
   - DB path: `/home/successbrian/anything-llm/server/storage/anythingllm.db` (NOT `/home/successbrian/anything-llm/storage/anythingllm.db` which is 0 bytes)
   - Doc ID format: `model-health-{YYYYMMDD}-{HHMM}`
4. **Write to second_brain** with tags `model-health`, `degraded` (if applicable), `kilocode`, `infrastructure`
5. **Report to Brian ONLY IF degradation detected** (a model went from OK to ERROR/BAD_RESPONSE/EXCEPTION)
   - If all models are unhealthy and unchanged from last check: [SILENT]
   - If a model degraded: state what changed, current impact, next action

## Error Categories

| Status | Meaning |
|--------|---------|
| OK | Model responded normally (< 5000ms) |
| BAD_RESPONSE | Model responded but content was garbage/truncated |
| ERROR | HTTP error (404 = model removed/unavailable, 402 = paid/credits required, 403 = subscription needed) |
| EXCEPTION | Python exception (usually NoneType — API returned unexpected format) |

## Historical Reference

- Sep 17 2026: 0/15 OK. nano-omni degraded OK→BAD_RESPONSE (was last working model). All kilo-auto routers 402. Multiple 404s. Complete outage.
- Sep 16 23:15: 1/15 OK (nano-omni). 14 models already failing.