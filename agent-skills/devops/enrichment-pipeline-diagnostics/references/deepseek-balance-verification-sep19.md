# DeepSeek Balance Verification — Sep 19 2026

**Date**: 2026-09-19 ~09:19 CDT
**Method**: Per references/deepseek-balance-check-procedure.md
**Result**: Procedure CONFIRMED WORKING end-to-end

## Checks Performed

| Check | Result | Notes |
|-------|--------|-------|
| SSH to Alpha (100.118.53.47) | OK | Connected successfully |
| llm_trainer.altair.deepseek_balance_history | Last live: Sep 8 (error/401), Last balance: Sep 5 = -0.35 USD (critical) | 11+ days stale; table/columns: checked_at, total_balance, status, api_key_prefix |
| llm_fallback_catalog.json | primary=kilocode/kilo-auto/free, deepseek.available=false, 12 models | Authoritative — confirmed in ~/.hermes/shared/ |
| Profile scan (44 profiles) | ALL model.default=kilo-auto/free or hermes | Zero profiles have deepseek-v4-pro as model.default |
| deepseek_balance_monitor.py | ALL HEALTHY | No DeepSeek API keys across fleet |
| agent_fallback_providers | 9 agents show deepseek priority-1 | STALE DB — expected per standing order chain; catalog is authoritative |

## Key Facts

- DeepSeek key masked (sk-276...ed97, 21 chars) — NOT valid live key
- API returns 401 Authentication Fails
- Fleet running exclusively on free KiloCode models
- No profile has DeepSeek as primary
- Altair config has deepseek-v4-pro in fallback chain only (not default)

## Procedure Notes

- User prompt referenced ecosystem_central.deepseek_accounts with updated_at — WRONG. Correct: llm_trainer.altair.deepseek_balance_history with checked_at column
- execute_code BLOCKED in cron mode — all DB operations must use terminal()
- Multi-line SQL through terminal() gets bash misparse — use single-line SQL or Python heredoc
