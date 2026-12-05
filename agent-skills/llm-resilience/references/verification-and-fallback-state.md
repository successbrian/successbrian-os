---
name: verification-and-fallback-state
reference_type: session-finding
scope: llm-failure-resilience
created: 2026-09-11
session_reference: Sep 11 2026 — DeepSeek fallback chain audit
---

# Fallback Chain Verification — Sep 11 2026 Live State

## Finding (48 issues, 49 profiles)

`verify_deepseek_and_finalize.py` (run 22:42 CDT) reports STATUS: FAIL:

```
ISSUES (48 total):
- 44 profiles: Priority #1 is kilocode/kilo-auto/free (expected ollama/qwen2.5:7b)
- 4 unpinned cron jobs with stale deepseek-v4-pro snapshots
```

Profiles affected include: altair, dead-mlm, dealdesk, vera, oliabo-edina, oliabo-nashville, mavity, meghan-alpha, gotbackup, trafficstreemz, real-estate-lead.

This contradicts the skill claim that all profiles have `ollama/qwen2.5:7b` as Priority #1. The gap explains why the KiloCode-only chain is vulnerable to 429 rate limits: no local escape hatch is configured.

## Regeneration Vulnerability Confirmed

The `free_fallback_refresh.py` script (30-minute cycle) regenerates profile fallback chains from `.config-backups` templates. The skill `llm-failure-auto-fixer` now documents the fix (patch `build_fallback_providers()` in the refresher). Verify persistence: run verification script, wait one refresh cycle, verify again.

## DeepSeek Live State (Sep 11)

- `deepseek_balance_monitor.py` exit 0, STATUS: OK — reports clean env/config, valid global credential present.
- `verify_deepseek_and_finalize.py` exit 1, STATUS: FAIL — 48 config/fallback issues.
- Config (`~/.hermes/profiles/altair/config.yaml`): `default: deepseek-v4-pro`, `provider: deepseek`. Fallback chain has NO ollama entry; 15+ Kilo free entries only.
- `.env`: no deepseek keys present (clean).
- `localhost:11434` (Ollama): NOT running; `ollama.service` NOT active. Local no-key fallback unavailable.
- `https://kilo.ai/api/gateway/models`: `kilo-auto/free` listed; 17+ Kilo free text models available.

## Pipeline Link Verification (NPI Nashville fix completed this session)

- `people.phones`: 16,676 canonical phones (16,674 `npi_nashville_whatsapp_migration` + 2 `npi_nashville` primary-sync + 3 added for empty-whatsapp records + others).
- `people.pipelines` linked (`oliabo_zoom`: 16,338; `oliabo_zoom_active`: 4,859; `trafficstreemz`: 16,338; total linked across related pipelines: 37,523).
- `people.people.whatsapp` column: 0 remaining for `source = 'npi_nashville'` (all 16,674 cleared).
- Pipeline status for `oliabo_nashville`: 951,540 `suspect`, 251 `closed_lost` — no `active` rows; no `phone_id IS NULL` remaining for `npi_nashville` records.

## Verification Protocol (re-use each audit cycle)

1. Run `/home/successbrian/scripts/deepseek_balance_monitor.py` → exit 0 / STATUS: OK
2. Run `/home/successbrian/scripts/verify_deepseek_and_finalize.py` → exit 0 / 0 issues
3. Check profile configs independently: `grep -r "ollama/qwen2.5:7b" ~/.hermes/profiles/*/config.yaml` → should match profile count
4. Check `free_fallback_refresh.py` regeneration: inspect `.config-backups` source template for Priority #1 entry
5. Verify pipeline links: `SELECT COUNT(*) FROM people.pipelines WHERE pipeline IN (...) AND phone_id IS NULL` → must equal 0 for `npi_nashville` sources
6. Confirm `localhost:11434` is either running (if Ollama-enabled) or intentionally disabled (post-Sep 10); do not assume either state