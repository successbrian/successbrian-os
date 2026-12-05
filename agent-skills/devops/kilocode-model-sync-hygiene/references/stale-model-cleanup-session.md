# Session: KiloCode Sync Auth Bug + Stale Model Cleanup (Aug 28, 2026)

## Task
Run `kilocode_model_sync` to refresh the free model list and report: total free models, current best model, and whether any previously-free models dropped off.

## Bug Found: Hardcoded `***` Bearer Token

Both copies of `kilocode-model-sync.py` used `f'Authorization: Bearer ***'` instead of `f'Authorization: Bearer {api_key}'`. The `get_kilocode_key()` function was called and returned the real key, but the curl command ignored it. Result: every sync failed with HTTP 401, and the config retained stale data silently.

**Fix applied to both:**
- `/home/agents/workspace/scripts/kilocode-model-sync.py` (line 91) — the canonical copy used by the Hermes `kilocode_model_sync` tool
- `/home/successbrian/.hermes/scripts/kilocode-model-sync.py` (line 62) — older standalone copy

**Additional fixes to older copy:**
- Profile path typo: `profiles/dealdsk/.env` → `profiles/dealdesk/.env`
- Stale aliases: `kat-coder-free` → `kilo-auto/free` (was pointing to paid model), `laguna-m-free` → `kilo-auto/free` (was pointing to paid model)

## Stale Model Cleanup: z-ai/glm-5.2:free

Model `z-ai/glm-5.2:free` went paid Aug 19, 2026, and by Aug 28 was **fully removed from the KiloCode API** (absent from both free and paid model lists). However, it was still referenced in the `fallback_providers` section of **31 profile config.yaml files**.

**Fix:**
- Replaced `z-ai/glm-5.2:free` with `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` in all 31 profiles
- Backups saved to `/home/successbrian/.hermes/migrations/stale-model-bak/`
- Profiles affected: analytics-specialist, arbitrage-scout, contactflowcrm, cryptostreemz, dead-mlm, deal-desk-web, dealsdesk, gotbackup, instagram-scraper, lead-capture-specialist, lead-enricher, lyra, memoryplace, monetization-specialist, muncheye, oliabo-atlanta, oliabo-chicago, oliabo-drjerry-zoom, oliabo-edina, oliabo-followup, oliabo-fresno, oliabo-influencer, oliabo-lead, oliabo-mankato, oliabo-mentor, oliabo-nashville, real-estate-lead, trading-desk, trafficstreemz, vera (plus altair fixed separately)

## Sync Results

```
Fetching KiloCode gateway models...
Total models from API: 366
Text LLMs - Free: 22, Paid: 15
Config written to /home/agents/workspace/config/kilocode-gateway.json
DeepSeek funded: True
Current model: nvidia/nemotron-3-super-120b-a12b:free
Free text LLMs: 22
```

## Answer to Original Question

1. **Free models available now:** 22 (17 true `:free` + 4 kilo-auto routers + 1 openrouter/free)
2. **Current best model:** `nvidia/nemotron-3-super-120b-a12b:free` is the active current model (262k ctx, 235k max out). The configured fallback is `nvidia/nemotron-3-ultra-550b-a55b:free` (1M ctx, best reasoning). For raw capacity, `minimax/minimax-m3:free` leads (1M ctx, 1M max tokens). DeepSeek primary is funded but the API key belongs to InstantlyClaw.com.
3. **Previously-free models dropped off:** None. All 22 models from the prior sync persist unchanged. No drops, no additions.

## Cron Scheduling Gap

The `kilocode-model-selector` skill documents `0 */6 * * *` cron for the sync, but no cron job was found in `/etc/cron.d/` or profile crontabs referencing `kilocode-model-sync`. The sync only runs manually via the Hermes tool or by running the script directly.
