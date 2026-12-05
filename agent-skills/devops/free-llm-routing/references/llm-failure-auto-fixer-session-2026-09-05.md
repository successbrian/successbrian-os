# LLM Failure Auto-Fixer Session - 2026-09-05

## Session Overview
Date: 2026-09-05
Trigger: DeepSeek API authentication failure (401) and balance below $3 kill-switch
Agent: Altair (LLM Failure Auto-Fixer)

## Key Findings
1. **DeepSeek Failure Confirmed**: 
   - API key `sk-276...ed97` returned 401 Authentication Fails
   - Balance endpoint showed `is_available: false` with $0.00 balance
   - This triggered the llm-failure-auto-fixer skill

2. **Auto-Fixer Script Behavior**:
   - The llm-failure-auto-fixer script was queried OpenRouter, Kilocode, Groq, Google for ALL free models
   - This resulted in 31 fallback providers being added to config.yaml
   - While functional, this bypassed the curated fallback chain maintained by free_fallback_refresh.py

3. **Curated Fallback Chain (as of 2026-09-04)**:
   Via free_fallback_refresh.py, the preferred fallback chain is:
   ```
   kilo-auto/free → 
   nvidia/nemotron-3-ultra-550b-a55b:free → 
   nvidia/nemotron-3-super-120b-a12b:free → 
   nvidia/nemotron-3.5-lightning:free → 
   poolside/laguna-s-2.1:free → 
   minimax/minimax-m3:free → 
   minimax/minimax-m2.7:free
   ```
   
   **Rationale for ordering**:
   - nemotron-3-ultra: 1M context, best reasoning
   - nemotron-3-super: 262k context, strong reasoning  
   - nemotron-3.5-lightning: NEW 1M context, 64k max
   - poolside/laguna-s-2.1: Moved UP (was position 7) to reduce minimax collisions
   - minimax/m3:free: Moved to LAST of 6-concrete chain (was position 4) due to OpenRouter 30 req/min rate limiting under fleet load
   - minimax/m2.7:free: 196k context fallback

4. **Resolution**:
   - Ran free_fallback_refresh.py to restore the curated 7-model chain
   - Updated altair config.yaml with correct fallback_providers (7 models)
   - Verified 27 other profiles already had current chain (noop)
   - Restarted cron ticker to pick up new configuration
   - Zero config-drifted jobs found fleet-wide after fix

## Lessons Learned
1. **Prefer Curated Chains**: The llm-failure-auto-fixer should leverage free_fallback_refresh.py rather than querying all available free models, as the curated chain is optimized for reliability and reduced rate limiting.

2. **Sep 2026 Chain Updates**: 
   - poolside/laguna-s-2.1 and stepfun/step-3.7-flash moved UP in priority
   - minimax/minimax-m3:free moved DOWN to prevent OpenRouter 429 errors under fleet load
   - All models served via Kilocode gateway (https://kilo.ai/api/gateway) - NO API key required

3. **Validation Importance**: Always verify fallback chain correctness via:
   - `hermes fallback list` 
   - free_fallback_refresh.py validation output
   - Actual task processing rates (not just service status)

## Related Files
- `/home/successbrian/scripts/free_fallback_refresh.py` - Canonical chain maintenance
- `/home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer.py` - Auto-fixer implementation
- `/home/successbrian/.hermes/profiles/altair/cron/output/fallback_validation_20260904_060016.json` - Pre-update validation
- `/home/successbrian/.hermes/profiles/altair/cron/output/fallback_validation_20260905_060000.json` - Post-update validation (expected)

## Verification Commands
```bash
# Check current fallback chain
hermes fallback list

# Validate YAML
python3 -c "import yaml; yaml.safe_load(open('/home/successbrian/.hermes/profiles/altair/config.yaml'))"

# Check cron ticker
ps aux | grep cron_ticker | grep -v grep

# Verify no DeepSeek in cron jobs
grep -r deepseek /home/successbrian/.hermes/profiles/*/cron/jobs.json 2>/dev/null | grep -v ".backup." || echo "No active DeepSeek references"
```