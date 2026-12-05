# DeepSeek Balance Check — External Prompt ID Pitfall

**Date**: Sep 19 2026

**Problem**: External task prompts and cross-agent messages may reference incorrect table names or second_brain entry IDs. Examples from this session:
- `ecosystem_central.deepseek_accounts` — does NOT exist. Correct: `llm_trainer.altair.deepseek_balance_history` (column: `checked_at`, not `updated_at`)
- second_brain entry #881 — does NOT exist (no such entry; procedure info is in `deepseek-balance-check-procedure.md`)
- Task prompt referenced `updated_at` column — actual column is `checked_at`

**Fix**: Always verify table existence via `\dt` on the target DB and verify entry existence via `public.second_brain` query before acting on external references. The fallback catalog (`~/.hermes/shared/llm_fallback_catalog.json`) is authoritative for availability status; the DB is not for `agent_fallback_providers`.
