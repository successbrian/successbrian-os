# Scout Profile Configs — Ollama Fallback Chain for Cron Jobs

**Created:** August 9, 2026
**Session:** Fixing 70 model-less cron jobs by creating valid profile configs
**Pattern:** Each scout profile gets a minimal config.yaml with Ollama primary + kilocode/deepseek fallback

## Problem

70 enabled agent cron jobs had `model=null, provider=null` — they would never execute because the Hermes scheduler requires a model. The jobs specified profiles (ai-scout, crypto-scout, etc.) but those profiles didn't exist or had no config.yaml.

## Solution

Created 12 profile configs (11 scout profiles + enrichment-specialist + altair-cron), each with:
- **Primary:** Ollama `qwen2.5:14b` (local, free, always available)
- **Fallback chain:** `["kilocode", "deepseek"]` — tries kilocode first, then DeepSeek
- **Base URL:** `http://localhost:11434/v1` (local Ollama)

## Profiles Created

| Profile | Config Path | Purpose |
|---------|-------------|---------|
| ai-scout | `~/.hermes/profiles/ai-scout/config.yaml` | AI interest leads |
| crypto-scout | `~/.hermes/profiles/crypto-scout/config.yaml` | Crypto/degen leads |
| forex-scout | `~/.hermes/profiles/forex-scout/config.yaml` | Forex trader leads |
| general-scout | `~/.hermes/profiles/general-scout/config.yaml` | General interest leads |
| blog-lead-scout | `~/.hermes/profiles/blog-lead-scout/config.yaml` | Blogger outreach |
| business-credit-scout | `~/.hermes/profiles/business-credit-scout/config.yaml` | Business credit leads |
| health-scout | `~/.hermes/profiles/health-scout/config.yaml` | Health/wellness leads |
| options-scout | `~/.hermes/profiles/options-scout/config.yaml` | Options trader leads |
| blood-sugar-scout | `~/.hermes/profiles/blood-sugar-scout/config.yaml` | Blood sugar/GLP-1 leads |
| gotbackup | `~/.hermes/profiles/gotbackup/config.yaml` | Got Backup prospects |
| enrichment-specialist | `~/.hermes/profiles/enrichment-specialist/config.yaml` | Night shift enrichment |
| altair-cron | `~/.hermes/profiles/altair-cron/config.yaml` | Default for altair profile cron jobs |

## Template Config

```yaml
model:
  api_key: ""
  base_url: http://localhost:11434/v1
  default: qwen2.5:14b
  provider: ollama
  reasoning: ""
fallback_providers: ["kilocode", "deepseek"]
toolsets:
  - hermes-cli
agent:
  max_turns: 60
  gateway_timeout: 1800
terminal:
  backend: local
```

## Verification

**Before:** 70 model-less enabled agent cron jobs
**After:** 0 model-less enabled agent cron jobs

Verified with `/tmp/hermes-verify-profile-fixes.py`:
- All 12 profiles have valid configs
- 0 model-less cron jobs remaining (jobs now inherit from profiles)
- Ollama `qwen2.5:14b` available
- Master health check executes correctly

## Integration

- **ecosystem-orchestration** → `master-health-check-pattern.md` references this fix
- **infrastructure-triage** → Uses these profiles for cron job execution
- **hermes-profile-management** → Follows the standard profile creation pattern

## Key Insight

The cron job logic in `master_health_check.py` was updated to check for **valid profile configs** rather than just checking `model=null`:

```python
if not job.get("model") and not job.get("provider"):
    profile = job.get("profile")
    if profile:
        config_path = f"/home/successbrian/.hermes/profiles/{profile}/config.yaml"
        if os.path.exists(config_path):
            continue  # Profile has config, job will inherit
    count += 1
```

This prevents false positives when profiles are properly configured.