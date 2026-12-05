# Three-Layer LLM Failure Defense Architecture (Sep 2026)

## Overview
The ecosystem uses a **three-component layered defense** against LLM provider failures (particularly DeepSeek balance depletion), not a single auto-fixer script.

---

## Layer 1: Balance Monitoring (Every 4 Hours)
**Script:** `/home/dealsdesk/scripts/deepseek_balance_monitor.py`
**Cron:** `15 */4 * * *` (runs at :15 past every 4th hour)
**Log:** `/home/dealsdesk/logs/deepseek_balance_monitor.log`

### Functions:
- Polls `GET https://api.deepseek.com/user/balance` for each distinct DeepSeek key in the fleet
- Records history to `altair.deepseek_balance_history` (Postgres)
- Thresholds: warn <$10, critical <$5, kill-switch <$3
- **Enforces fallback compliance**: Validates every profile still primarying DeepSeek has non-empty `fallback_providers` chain
- Reports `deepseek_primary` count and `fallback_violations`
- Silent exit (0) when healthy; logs WARN/CRITICAL when thresholds breached

### Key Findings (Sep 4, 2026):
- DeepSeek balance: **−$0.35** (critical, below $3 kill-switch floor)
- `deepseek_primary` dropped from 11 (Sep 2) → **0** (Sep 4 09:15 UTC)
- `fallback_violations`: **0** (all profiles compliant)
- Fleet-wide migration off DeepSeek primary **complete**

---

## Layer 2: Fallback Chain Wiring (Every 30 Minutes)
**Script:** `/home/successbrian/scripts/free_fallback_refresh.py`
**Cron:** `2,32 * * * *` (runs at :02 and :32 past every hour)
**Log:** `/home/successbrian/logs/free_fallback_refresh.log`

### Functions:
- Fetches free models from OpenRouter API + cached `fallback_models.json`
- Ranks by `PREFERRED_ORDER` (reasoning-first) and context window
- **Removes stale** `fallback_model` / `fallback_providers` blocks from all profiles
- Writes **timestamped backup** before applying changes
- **Idempotent**: no-op when profile's chain already current
- Validates YAML after writing

### Live Chain (Sep 4, 2026):
```
kilo-auto/free
  → nvidia/nemotron-3-ultra-550b-a55b:free      (1M ctx, Nvidia)
  → nvidia/nemotron-3-super-120b-a12b:free      (262K ctx, Nvidia)
  → nvidia/nemotron-3.5-lightning:free          (1M ctx, Nvidia)
  → minimax/minimax-m3:free                     (1M ctx, GMICloud)
  → minimax/minimax-m2.7:free                   (196K ctx, GMICloud)
  → poolside/laguna-s-2.1:free                  (262K ctx, Poolside)
```

### 2026-09-04 Run Results:
- 28 profiles with config.yaml assessed
- 0 updated (all 28 noop — chains already current)
- Kilocode gateway: `https://kilo.ai/api/gateway` (NOT api.kilo.ai)

---

## Layer 3: Verification (On-Demand)
**Script:** `/home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer-enhanced/scripts/verify_llm_fixer.py`

### Checks:
1. Global config.yaml: DeepSeek base_url removed ✅
2. kilocode provider present ✅
3. kilo-auto/free default ✅
4. fallback_providers section present ✅
5. Kilocode gateway reachable (369 models) ✅
6. altair gateway processes running (7) ✅

### Result: **ALL CHECKS PASSED ✅**

---

## Service Health Notes

### vera_enricher.service
- **Status**: inactive (dead) since Sep 3 17:56 CDT
- **Duration**: 4min 2s, exited code 0 (SUCCESS)
- **Log**: "Queue exhausted after 5 cycles, exiting gracefully"
- **Assessment**: **NORMAL** — designed to exit after 5 empty batches when no pending vera/vera_enrich tasks
- **Do NOT restart** unless tasks are pending and service is not running

### hermes-gateway-vera.service
- **Status**: active (running) since Sep 3 23:51 CDT
- Restarted by auto-fixer at 03:25Z Sep 4
- 265MB memory, 21 tasks

---

## Current DeepSeek State (Sep 4, 2026)
| Metric | Value |
|--------|-------|
| Balance | −$0.35 |
| Status | critical (below $3 kill-switch) |
| Profiles on DeepSeek primary | 0 |
| Fallback violations | 0 |
| Fallback chain active | All 28 profiles |

---

## Non-LLM Cron Failures (Pre-existing, Not Related)
| Job | Error | Root Cause |
|-----|-------|------------|
| altair-question-loop | `NameError: conf not defined` | Variable typo in question_loop.py:151 |
| telemetry-daily-summary | Script not found | Missing `/home/agents/workspace/telemetry_summary.py` |
| altair-intel-scraper | Script not found | Missing `/home/agents/workspace/intel-scraper.py` |

---

## Action Items
- [ ] Fix `question_loop.py` variable typo (`conf` → `conn`)
- [ ] Investigate missing `telemetry_summary.py` and `intel-scraper.py` scripts
- [ ] Monitor: DeepSeek balance needs manual top-up at platform.deepseek.com if fleet ever needs DeepSeek again

---

## Related Files
- `/home/successbrian/scripts/free_fallback_refresh.py` — Fleet config refresher
- `/home/dealsdesk/scripts/deepseek_balance_monitor.py` — Balance monitor
- `/home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer-enhanced/scripts/verify_llm_fixer.py` — Verification
- `/home/successbrian/.hermes/profiles/altair/cron/jobs.json` — Cron job definitions
- `/home/successbrian/.hermes/profiles/altair/cron/executions.db` — Cron execution history