---
name: llm-resilience
description: Detect LLM failures, apply free fallbacks, self-heal.
version: 1.0.0
author: Altair
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM Resilience System

## Purpose

This skill provides a comprehensive system for detecting LLM provider failures, researching currently available free fallbacks, and automatically healing the ecosystem to maintain continuous operation without manual intervention.

## When to Load This Skill

- When you want to implement proactive LLM failure protection
- When setting up automated resilience for LLM-dependent services
- As a foundational skill for ecosystem stability against provider outages
- When designing systems that must maintain operation despite external API failures

## Core Components

### 1. Failure Detection Layer
- Continuous monitoring of LLM provider health (DeepSeek, OpenRouter, etc.)
- Detection of authentication errors (401/402), rate limits (429), service errors (503)
- Log-based anomaly detection for silent failures
- Provider-specific health checks

### 2. Free Fallback Intelligence Layer
- Integration with free-model-offer-intel system for current free model discovery
- Priority ranking of fallbacks: local/no-key → external free tiers
- Capability matching for task-specific fallback selection
- Validation of fallback functionality before deployment

### 3. Automated Healing Layer
- Automatic configuration updates (config.yaml, cron jobs)
- Service restart orchestration with validation
- Backup and rollback capabilities
- Rate limiting to prevent thrashing

### 4. Monitoring & Feedback Layer
- 30-minute monitoring cron job for continuous protection
- Self-healing log integration for audit trails
- Selective Brian notification (only for true escalations)
- Metrics collection on failure/fix cycles

## Implementation Principles

### Priority Order for Fallbacks
1. **Local/No-Key Models** (Highest Priority)
   - Kilocode gateway models (kilo-auto/free, nemotron-3-ultra:free, etc.)
   - Eliminates external dependencies and key management
   
2. **External Free Tiers** 
   - OpenRouter free models (when API keys available/managed)
   - Other provider free tiers with validated availability
   
3. **Capability Matching**
   - Match fallback capability to failed use case (chat, code, reasoning)
   - Verify model can perform required tasks before deployment

### Safety Features
- **Configuration Backup**: Automatic backup before any changes
- **Validation Phase**: Test new configuration before applying
- **Service Health Checks**: Verify services are healthy post-restart
- **Rate Limiting**: Prevent excessive checking/restarting cycles
- **Known-Good Rollback**: Ability to revert to previous working state
- **Circular Dependency Prevention**: Ensure fix system doesn't rely on failing LLM
- **Config Structure Awareness**: When updating cron jobs, recognize structure is `{jobs: [...]}` not a flat array
- **Provider Last Resort**: Ensure kilo-auto/free remains last in fallback_providers as final fallback
- **Service Restart Safety**: Avoid restarting gateways from within gateway process (use external shell)

## Anti-Patterns Avoided

❌ **Don't prioritize external API fallbacks over local/no-key options**  
   (Creates new key dependencies and failure points)

❌ **Don't skip validation before applying fallbacks**  
   (Risk of applying broken or incompatible models)

❌ **Don't neglect rate limiting on auto-fix checks**  
   (Can cause thundering herd problems)

❌ **Don't forget to backup configuration**  
   (Essential for safe rollback capability)

❌ **Don't escalate routine failures to Brian**  
   (Undermines the autonomy of the self-healing system)

❌ **Don't create circular dependencies**  
   (Fix system must not rely on the failing LLM provider)

❌ **Don't assume config.yaml is valid YAML**  
   (Always validate and be prepared to repair malformed configuration)

❌ **Don't restart services without proper authorization**  
   (Use appropriate privilege escalation for systemd services)

✅ **Note on hermes_tools usage**  
   While `hermes_tools` imports are discouraged in standalone cron/terminal scripts, they are acceptable in skills executed via the Hermes agent framework (like skill_view or direct skill execution). For standalone scripts (cron/terminal), use `subprocess.run(['curl', ...])` and `open()`/`read()`/`write()` instead.

## Field Notes (Sep 2026)

### DeepSeek Balance API Format
When checking DeepSeek balance, the API returns:
```json
{
  "is_available": false,
  "balance_infos": [
    {
      "currency": "USD",
      "total_balance": "-0.35",
      "granted_balance": "0.00",
      "topped_up_balance": "-0.35"
    }
  ]
}
```
Extract balance from `balance_infos[0].total_balance` as float. A negative balance indicates overdrawn state and will cause 402 Insufficient_Balancer errors.

### Cron Job Update Limitation
When updating cron jobs to change LLM providers, the update function may fail with `'NoneType' object has no attribute 'lower'` when provider/model fields are missing or malformed. Implement safe fallback: restore from backup and continue with config-only updates.

### Gateway Failure Diagnosis
Not all gateway/service failures are LLM-related. In Sep 2026, three services (dealsdesk, oliabo-detroit, oliabo-minneapolis) failed due to `--replace` flag in ExecStart causing one-shot execution, not LLM provider issues. Always:
1. Check service logs for specific error messages
2. Verify service configuration (ExecStart, WorkingDirectory, etc.)
3. Distinguish between configuration issues vs LLM provider failures
4. Check `last_error` fields in cron jobs.json for provider drift warnings

### Verification Pattern
After running LLM failure auto-fixer, verify in this order:
1. **DeepSeek API**: Test balance endpoint to confirm negative state (expected)
2. **Kilocode gateway**: Test completion with `nvidia/nemotron-3-ultra-550b-a55b:free` model (kilo-auto/free is NOT reliable — see Sep 16 crisis below)
3. **Configuration**: Count fallback providers in config.yaml (should be >15)
4. **Service health**: Check cron ticker active, enrichment services running
5. **Failure attribution**: Verify any remaining failures are truly LLM-related vs configuration
6. **Compare with previous run**: Check `/home/agents/workspace/config/model-health.json` for the prior run's results. Any model that was OK and is now ERROR/BAD_RESPONSE/EXCEPTION is a degradation that must be reported to Brian.

### Sep 16, 2026 — Free Model Health Crisis

**CRITICAL:** As of Sep 16 11:00 UTC, model-health-check.py reports **0/15 free models healthy** through the Kilo Code gateway. This is the first total-free-model outage since monitoring began.

**What failed:**
- `kilo-auto/free` degraded from OK (1057ms, 05:08 UTC) → EXCEPTION (0ms, 11:00 UTC). This was the LAST working free model.
- `kilo-auto/balanced`, `kilo-auto/efficient`, `kilo-auto/frontier` return HTTP 402 (Paid Model - Credits Required) despite being listed as free in `kilocode-gateway.json`. These are NOT free.
- 5 models return BAD_RESPONSE (nemotron-3-ultra, nemotron-3-super, nemotron-3-nano-omni, step-3.7-flash, nemotron-3.5-lightning)
- 5 models return HTTP 404 (minimax-m3, minimax-m2.7, inkling, tencent/hy3, kat-coder) — confirmed removed from API
- 3 models return EXCEPTION (cohere/north-mini-code, dots-studio/dots-3, kilo-auto/free) — NoneType strip error suggests gateway returning empty responses

**Impact:** All agents relying on free model fallback via Kilo Code are currently without a working free model. DeepSeek v4-pro (funded primary) remains the working path.

**Action taken:** Report sent to Brian. Report pushed to AnythingLLM SBOS Tools & Services workspace (`model-health-20260916-1100`).

**Key lessons:**
1. The `kilo-auto/` router models listed in `free_models` config are NOT verified free — Kilo Code charges credits for them. Do not trust `free_models` listing as a guarantee of free access.
2. `kilo-auto/free` was the ONLY free model working on Sep 16 and it failed — treat it as unreliable, not guaranteed.
3. EXCEPTION (NoneType strip) across multiple models simultaneously indicates a gateway-side issue (empty/malformed responses), not individual model problems. Check API key validity and gateway health before retesting individual models.
4. ALWAYS compare model-health-check.py results with the previous run to detect degradation deltas. Report ONLY degradations to Brian.

**Prevention:** When all free models fail, the ecosystem falls back to DeepSeek v4-pro (funded primary). Ensure all agent configs have DeepSeek as primary and the full fallback chain configured. See `references/free-model-health-crisis-sep16.md` for detailed findings.

### Sep 5 Fleet-Wide Validation: DeepSeek Negative Balance ($-0.35)
- **Balance**: DeepSeek at -$0.35 (below $3.00 kill-switch threshold). Balance check JSON returns `auth_failed` (HTTP 401 — API key returns "Authentication Fails"), but the account is confirmed negative via manual login at platform.deepseek.com/account (CloudFront blocks automated balance queries).
- **Fallback chain**: Fully operational. The `deepseek-balance-monitor.sh` script (updated Sep 4) checks Ollama local model availability as fallback #1 and exits 0 regardless of DeepSeek API status. 9 local Ollama models available.
- **Fleet-wide**: ALL 11 profiles show 0 `deepseek-primary` in logs. 0 fallback violations across the ecosystem. 0 DeepSeek-funded crons experiencing 402 errors.
Enrichment services**: 0 restarts triggered in the 18:35 one-shot monitor run (11s runtime). All 36 services active or correctly idle-by-design (vera_enricher inactive with 0 pending vera_enrich tasks). The `vera_enricher.vera_throughput=0.0` alert during hard-stop is **expected** — do NOT restart vera_enricher as a remedy. See `enrichment-health-patterns` skill for the DeepSeek hard-stop decision tree.\n\n## Critical Lesson: Config Regeneration Protection (Sep 6, 2026)\n\n**Problem**: LLM fallback configuration changes can be silently overwritten by automated config regeneration processes, creating a false sense of resilience.\n\n**Root Cause Discovered**: The claimed Sep 5 Ollama injection from llm-failure-auto-fixer was not actually effective due to `free_fallback_refresh.py` running every 30 minutes, which overwrote profile configs from a `.config-backups` template still containing kilocode as Priority #1.\n\n**Detection Pattern**: When verification scripts show configurations have reverted despite recent auto-fixer runs, check for:\n- Automated processes that rebuild profile configs from templates\n- Scheduled jobs (cron/timers) that refresh configuration files\n- Backup/restore mechanisms that revert to known-good states\n- Profile inheritance or symlink structures that point to shared templates\n\n**Solution Pattern**:\n1. **Identify the regeneration source**: Find the process/template that overwrites changes\n2. **Fix at the source**: Update the template or regeneration logic to include desired changes\n3. **Verify persistence**: Run verification script, wait for regeneration cycle, verify again\n4. **Monitor for drift**: Add checks to detect when configs are overwritten\n\n**Specific Fix Applied**: Patched `free_fallback_refresh.py`'s `build_fallback_providers()` function to lead with Ollama/qwen2.5:7b as Priority #1, ensuring the 30-minute regeneration cycle preserves the LLM resilience enhancement.\n\n## Sep 16, 2026 — Free Model Health Crisis

**CRITICAL:** As of Sep 16 11:00 UTC, model-health-check.py reports **0/15 free models healthy** through the Kilo Code gateway. This is the first total-free-model outage since monitoring began.

**What failed:**
- `kilo-auto/free` degraded from OK (1057ms, 05:08 UTC) → EXCEPTION (0ms, 11:00 UTC). This was the LAST working free model.
- `kilo-auto/balanced`, `kilo-auto/efficient`, `kilo-auto/frontier` return HTTP 402 (Paid Model - Credits Required) despite being listed as free in `kilocode-gateway.json`. These are NOT free.
- 5 models return BAD_RESPONSE (nemotron-3-ultra, nemotron-3-super, nemotron-3-nano-omni, step-3.7-flash, nemotron-3.5-lightning)
- 5 models return HTTP 404 (minimax-m3, minimax-m2.7, inkling, tencent/hy3, kat-coder) — confirmed removed from API
- 3 models return EXCEPTION (cohere/north-mini-code, dots-studio/dots-3, kilo-auto/free) — NoneType strip error suggests gateway returning empty responses

**Impact:** All agents relying on free model fallback via Kilo Code are currently without a working free model. DeepSeek v4-pro (funded primary) remains the working path.

**Action taken:** Report sent to Brian. Report pushed to AnythingLLM SBOS Tools & Services workspace (`model-health-20260916-1100`).

**Key lesson:** The `kilo-auto/` router models listed in `free_models` config are NOT verified free — Kilo Code charges credits for them. Do not trust `free_models` listing as a guarantee of free access. Always verify with live health checks before relying on fallback models.

## Best Practices

✅ **Always validate YAML configuration before and after changes**
   - Use yaml.safe_load() to check validity
   - Have automated repair strategies for common YAML issues

✅ **Use layered fallback architecture**
   - Primary: Local/no-key models (Kilocode gateway)
   - Secondary: External free tiers with API key management
   - Tertiary: Paid fallbacks with budget controls

✅ **Implement comprehensive backup and restore**
   - Backup config before any changes
   - Backup cron jobs before modifications
   - Verify ability to restore from backups

✅ **Verify service restarts with proper authorization**
   - Use sudo for systemd service operations when needed
   - Check service status after restart operations
   - Monitor logs for startup errors

✅ **Test fallback functionality before deployment**
   - Verify new models can handle required tasks
   - Check response times and quality metrics
   - Ensure compatibility with existing prompts and chains\n\n✅ **Use subprocess for HTTP calls and file I/O in cron/terminal contexts**\n   - When running in cron or terminal environments, avoid importing `hermes_tools`\n   - Use `subprocess.run(['curl', ...])` for HTTP requests\n   - Use `open()` and `read()`/`write()` for file operations\n   - This avoids ModuleNotFoundError and works in restricted environments\n\n✅ **If Meghan services (meghan-alpha-kilocode, meghan-alpha) exhibit LLM timeouts, restart the services to clear stale state.**
   - Use `sudo systemctl restart meghan-alpha-kilocode meghan-alpha`
   - Verify services are active with `systemctl is-active --quiet meghan-alpha-kilocode meghan-alpha && echo OK`
   - Check service logs for improvement: `journalctl -u meghan-alpha-kilocode -n 10 --no-pager | grep -i timeout` (should show reduction)\n\n✅ **Verify claimed deployments with actual verification scripts** - skill/memory claims can diverge from reality\n\n## Execution Flow

1. **Monitor**: Continuous LLM provider health checks
2. **Detect**: Identify failures exceeding threshold (DeepSeek 401/402/429, OpenRouter 401, etc.)
3. **Research**: Query free model intel systems for current options (test kilocode gateway models)
4. **Select**: Choose best fallback using priority criteria (local/no-key first, kilo-auto/free as last resort)
5. **Update**: Modify configuration files atomically with backups
   - Update config.yaml: set default to working free model (e.g., nemotron-3-ultra-550b-a55b:free)
   - Update config.yaml: ensure fallback_providers ends with kilo-auto/free as last resort
   - Update cron jobs.json: change failing providers (openrouter, deepseek) to kilocode for nemotron models
   - Update base_url to https://kilo.ai/api/gateway for kilocode jobs
6. **Update Worker Scripts**: Enhance LLM call functions with intelligent fallback logic
7. **Restart**: Restart affected services with health verification (avoid restarting gateways from within gateway process)
8. **Verify**: Confirm services operate correctly with new configuration and test fallback cascade
9. **Log**: Record outcome in self-healing log
10. **Report**: Notify Brian only if manual intervention required

## Worker Script Enhancement Patterns

When updating worker scripts to use intelligent LLM fallback logic, follow these patterns learned from real-world implementations (e.g., people_discovery_swarm.py):

### 1. Intelligent Fallback Function Structure
```python
def call_kilocode(prompt: str) -> Optional[str]:
    """Primary: call KiloCode gateway API (no API key required for free models)."""
    key = os.environ.get("KILOCODE_API_KEY", "")
    kilocode_model = os.environ.get("KILOCODE_MODEL", "your-value-here")

    def try_model(model_name: str) -> Optional[str]:
        """Try a specific model, return response or None on failure."""
        body = json.dumps({
            "model": model_name,
            "messages": [
                {"role": "system", "content": "You are a person name extraction assistant. Return ONLY valid JSON."},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 1500,
            "temperature": 0.05,
        })

        try:
            headers = {"Content-Type": "application/json"}
            if key:
                headers["Authorization"] = f"Bearer {key}"
            resp = requests.post(
                KILOCODE_URL,
                data=body,
                headers=headers,
                timeout=30,
            )
            if resp.status_code != 200:
                # Log specific error for debugging
                if "model_not_found" in resp.text or "does not exist" in resp.text:
                    log.warning(f"  KiloCode model '{model_name}' not found: {resp.text[:100]}")
                else:
                    log.warning(f"  KiloCode API error for model '{model_name}': {resp.status_code}")
                return None
            return resp.json()["choices"][0]["message"]["content"]
        except Exception as e:
            log.warning(f"  KiloCode request failed for model '{model_name}': {e}")
            return None

    # Try the configured model first
    response = try_model(kilocode_model)
    if response is not None:
        return response

    # Fall back to kilo-auto/free if the configured model failed
    if kilocode_model != "kilo-auto/free":
        log.info(f"  Falling back from {kilocode_model} to kilo-auto/free")
        response = try_model("kilo-auto/free")
        if response is not None:
            return response

    # Final fallback: try nemotron-3-ultra:free (known working)
    if kilocode_model != "nemotron-3-ultra:free":
        log.info(f"  Falling back to nemotron-3-ultra:free")
        response = try_model("nemotron-3-ultra:free")
        if response is not None:
            return response

    return None
```

### 2. Usage Pattern in Worker Functions
```python
def extract_people_from_text(results_text: str, source_type: str) -> List[Dict[str, Any]]:
    """Extract people from search results using LLM (KiloCode primary, DeepSeek fallback)."""
    prompt = llm_extract_prompt(results_text, source_type)

    # KiloCode is now PRIMARY (no API key required for free models) — Sep 2026 auto-fix
    response = call_kilocode(prompt)
    if not response:
        log.info("KiloCode unavailable, trying DeepSeek fallback")
        response = call_deepseek(prompt)
    if not response:
        log.warning("All LLM providers unavailable — using regex fallback")
        return regex_extract_people(results_text)

    # Parse JSON from response (implementation details omitted for brevity)
    # ...
```

### 3. Key Principles
- **Local/No-Key First**: Prioritize models that don't require API keys (kilo-auto/free, etc.)
- **Explicit Fallback Chain**: Define clear, ordered fallback options
- **Granular Error Handling**: Distinguish between different failure types (model not found vs API errors)
- **Fallback Visibility**: Log each fallback attempt for auditability
- **Graceful Degradation**: Have a non-LLM fallback (regex, rule-based) when all providers fail
- **Environment Configuration**: Make models configurable via environment variables for flexibility

## Integration Points

- **free-model-offer-intel**: Provides real-time free model discovery
- **model-routing**: Defines the ecosystem's model routing strategy
- **self-healing**: General-purpose auto-fix execution engine
- **fix-registry**: Problem → fix mapping with command sequences
- **cron system**: 30-minute monitoring job for continuous protection

## Example Auto-Configured Fallback Chain

When DeepSeek fails, the system automatically configures:
```
Primary: deepseek/deepseek-v4-pro (funded API key from InstantlyClaw.com)
Fallback 1: nvidia/nemotron-3-ultra-550b-a55b:free (always free, best reasoning, 1M ctx)
Fallback 2: nvidia/nemotron-3-super-120b-a12b:free (262k ctx, active default per sync)
Fallback 3: openrouter/free or other live free models
```

> ⚠️ **kilo-auto/free and kilo-auto/* routers are NOT reliable fallbacks** — they are charged as paid models by Kilo Code despite config listings. See Sep 16 crisis below.

> ⚠️ **Minimax models (m3, m2.7) removed from API** — confirmed HTTP 404 as of Aug 31 sync. Remove from fallback chains.

## Related Skills

- `free-model-offer-intel`: Discovers new free model offers
- `model-routing`: Defines the ecosystem's model routing strategy
- `self-healing`: General-purpose auto-fix execution engine
- `fix-registry`: Problem → fix mapping for auto-healing
- `alert-resolution-tracking`: Track, auto-resolve, and clean up alerts across communication channels when issues are fixed

---

## Session Learnings (Sep 11, 2026) — Verification Contradiction

**Live state audit**: `deepseek_balance_monitor.py` reports STATUS: OK (exit 0) claiming clean config/env, but `verify_deepseek_and_finalize.py` reports STATUS: FAIL (exit 1) with **48 issues** — 44 profiles missing `ollama/qwen2.5:7b` as Priority #1 fallback (all show `kilo-code/kilo-auto/free` instead) and 4 unpinned cron jobs with stale `deepseek-v4-pro` snapshots.

- **Config drift confirmed**: `altair/config.yaml` has `default: deepseek-v4-pro`, zero `ollama` entries, 15+ Kilo free entries.
- **Ollama not running**: `localhost:11434` unreachable; `ollama.service` inactive. Local fallback is unavailable despite skill claims.
- **Root cause**: The 30-minute `free_fallback_refresh.py` regeneration cycle overwrites profile configs from `.config-backups` templates that lack the Ollama Priority #1 entry. The fix is at the template level (`build_fallback_providers()` in the refresher), not individual profile edits.
- **Lesson**: Always trust independent verification script output over self-reports and over skill/memory claims. The divergence between "claimed resilient" and "actual vulnerable" is the signal that regeneration is overwriting fixes.

See `references/verification-and-fallback-state.md` for full verification protocol re-usable each audit cycle.
---