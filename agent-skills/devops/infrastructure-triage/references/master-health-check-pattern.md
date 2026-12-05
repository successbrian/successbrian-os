# Master Health Check Pattern — Schedule-Aligned Ecosystem Health Verification

**Created:** 2026-08-09 (this session)
**Problem:** Previous cron-based health checks ran every 30 min 24/7 (overkill), used Hermes cron scheduler (dependent on gateway), and had false positives from model-less cron jobs.

**Solution:** Standalone Python script run from **system crontab** (independent of Hermes), aligned with **Brian's actual schedule**, with auto-fix capabilities and accurate model-less job detection.

---

## Script: `/home/successbrian/scripts/master_health_check.py`

### Key Features

1. **System crontab, not Hermes cron** — Runs even if gateway is down
2. **Schedule-aligned** — 13 runs/week timed to when Brian logs in:
   - Mon/Tue/Thu/Fri: 6:00 AM (pre-Crew 2), 4:30 PM (post-Crew 2)
   - Wed: 6:00 AM (day off), 4:30 PM
   - Sat: 5:00 AM (pre-huddle routine)
   - Sun: 12:30 AM (before Idemia at 2:00 AM)
3. **Comprehensive checks** — 15 system areas:
   - Cron ticker process + fallback_providers config
   - DeepSeek API 402 detection (via deepseek_batch.log)
   - Model-less cron jobs (only flags jobs WITHOUT valid profile configs)
   - Lyra pipeline monitor process
   - DealsDesk systemd services (4 units)
   - A2A hub connectivity
   - Swap/memory pressure
   - Disk usage
   - Oliabo city production stalls
   - Marketplace listing velocity
   - SearXNG queue processing
   - Pipeline health (backlogs + throughput)
4. **Auto-fix known issues** — Restarts MSV enrichment workers (maigret, vera, thatsthem), handles holehe-social-finder activating state correctly
5. **Alert delivery** — Posts to `altair.knowledge_bridge` (target: meghan-alpha + all) and A2A hub
6. **Status file** — Latest health at `/home/successbrian/.openclaw/workspace/agents/altair/health_status.md`
7. **Exit codes** — 0=healthy, 1=warnings, 2=critical (for cron monitoring)

### Model-less Cron Job Detection Fix

**Old logic (false positive):** Flagged any enabled agent job with `model=null, provider=null`

**New logic (accurate):** Only flags jobs where the profile ALSO lacks a config.yaml

```python
profile = job.get("profile")
if profile:
    config_path = f"/home/successbrian/.hermes/profiles/{profile}/config.yaml"
    if os.path.exists(config_path):
        continue  # Profile has config, job will inherit model/provider
count += 1  # Only count if NO profile config exists
```

**Result:** 70 → 0 model-less jobs after creating 12 profile configs.

### Profile Configs Created (Aug 9, 2026)

All use Ollama qwen2.5:14b (tools-capable, local, no billing):

| Profile | Config Path |
|---------|-------------|
| ai-scout | `~/.hermes/profiles/ai-scout/config.yaml` |
| crypto-scout | `~/.hermes/profiles/crypto-scout/config.yaml` |
| forex-scout | `~/.hermes/profiles/forex-scout/config.yaml` |
| general-scout | `~/.hermes/profiles/general-scout/config.yaml` |
| blog-lead-scout | `~/.hermes/profiles/blog-lead-scout/config.yaml` |
| business-credit-scout | `~/.hermes/profiles/business-credit-scout/config.yaml` |
| health-scout | `~/.hermes/profiles/health-scout/config.yaml` |
| options-scout | `~/.hermes/profiles/options-scout/config.yaml` |
| blood-sugar-scout | `~/.hermes/profiles/blood-sugar-scout/config.yaml` |
| gotbackup | `~/.hermes/profiles/gotbackup/config.yaml` |
| enrichment-specialist | `~/.hermes/profiles/enrichment-specialist/config.yaml` |
| altair-cron | `~/.hermes/profiles/altair-cron/config.yaml` |

Each config:
```yaml
model:
  api_key: ""
  base_url: http://localhost:11434/v1
  default: qwen2.5:14b
  provider: ollama
  reasoning: ""
fallback_providers: ["kilocode", "deepseek"]
toolsets: ["hermes-cli"]
agent:
  max_turns: 60
  gateway_timeout: 1800
terminal:
  backend: local
```

### Schedule Crontab Entries

```
# Mon,Tue,Thu,Fri - 6:00 AM (pre-Crew 2)
0 6 * * 1,2,4,5 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1

# Mon,Tue,Thu,Fri - 4:30 PM (post-Crew 2)
30 16 * * 1,2,4,5 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1

# Wed - 6:00 AM (day off) AND 4:30 PM
0 6 * * 3 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1
30 16 * * 3 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1

# Sat - 5:00 AM (pre-huddle)
0 5 * * 6 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1

# Sun - 12:30 AM (before Idemia at 2:00 AM)
30 0 * * 0 /usr/bin/python3 /home/successbrian/scripts/master_health_check.py >> /home/successbrian/logs/master_health_check.log 2>&1
```

### Current Status (Aug 9, 02:58 CDT)

```
🏁 HEALTH CHECK COMPLETE: 3 issues, 0 fixes
   ⚠️ DeepSeek HTTP 402: 12 failures in recent batches
   ⚠️ Marketplace active listings only 10.0% (3425/34177)
   ⚠️ Vision social extraction pipeline: 0 completions in 2h
```

**Fixed since Saturday Deep-Dive (Aug 8):**
- ✅ Cron ticker fallback_providers configured
- ✅ Lyra pipeline monitor running (PID 34513)
- ✅ DealsDesk services all active
- ✅ Model-less cron jobs: 70 → 0
- ✅ Swap improved: 46GB → 11GB (5.5%)

**Still outstanding (requires Brian action or deeper fixes):**
- DeepSeek funding (external)
- Marketplace velocity (pipeline issue)
- Vision social extraction (stuck at 0/100 pending)

---

## Integration with Existing Skills

- **ecosystem-orchestration** → Pre-flight deep check pattern now includes this master health check
- **infrastructure-triage** → Auto-fix patterns for MSV workers now codified in script
- **cron-freeze-recovery** → fallback_providers fix is the canonical resolution
- **production-based-monitoring** → This script IS the production-based check (outputs, not process-alive)

---

## Verification Script

`/tmp/hermes-verify-profile-fixes.py` (ad-hoc, not permanent) validates:
1. All 12 profile configs exist and have correct Ollama settings
2. Real jobs.json shows 0 model-less jobs remaining
3. Ollama qwen2.5:14b is available
4. Master health check executes without errors

---

## Next Evolution

1. Add SearXNG engine health check (engine flags in settings.yml)
2. Add DealsDesk deal pipeline verification (deals table stages)
3. Add AnythingLLM workspace health
4. Convert auto-fixes to idempotent remediation actions logged to SBOS goals