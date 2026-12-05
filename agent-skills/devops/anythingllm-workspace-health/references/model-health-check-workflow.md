# Model Health Check Workflow

Session-specific pattern for KiloCode gateway model health monitoring.

## Model Health Check Script

Path: `/home/agents/workspace/scripts/model-health-check.py`
Output: `/home/agents/workspace/config/model-health.json`
Previous snapshot: `/home/agents/workspace/config/model-health-previous.json`

## Degradation Detection Pattern

1. Run the script → produces `model-health.json` with 15 models
2. Compare current against `model-health-previous.json`
3. Flag any model whose status changed for the worse (e.g., RATE_LIMITED → ERROR/404)
4. Report to Brian ONLY if degradation detected — otherwise [SILENT]
5. After reporting, sync `model-health-previous.json` to match current run for next comparison

## Key Findings (Sep 16, 2026)
- `thinkingmachines/inkling:free` degraded: RATE_LIMITED → ERROR (HTTP 404, confirmed gone from API)
- `kilo-auto/free` improved: BAD_RESPONSE → OK
- All other models unchanged
- 1/15 OK, 14/15 errors — normal state for this fleet

## AnythingLLM Push for Health Reports

Push to workspace `sbos-tools-services` (ID 25, created Sep 16 2026). Slug: `sbos-tools-services`.

⚠️ The `anythingllm-knowledge-base` skill documents DB path as `/home/successbrian/anything-llm/storage/anythingllm.db` — this is WRONG (0-byte trap file). The correct SQLite DB is `/home/successbrian/anything-llm/server/storage/anythingllm.db`. See SKILL.md pitfall "Scripts hardcoding the short DB path".
