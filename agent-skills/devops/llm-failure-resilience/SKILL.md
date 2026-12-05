---
name: llm-failure-resilience
description: "LLM provider failure resilience and cron drift repair."
version: 1.0.0
author: Altair
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM Failure Resilience

> ⛔ **OLLAMA REMOVED — SEP 10, 2026 (Brian directive).** Local ollama is out of all workflows. Do NOT keep/inject `ollama/qwen2.5:7b` as a fallback; do NOT probe port 11434 or start `ollama.service`. Fallback chain is KiloCode free models only. Text below referencing Ollama as a fallback is STALE and superseded.

Class-level umbrella for maintaining LLM fallback resilience across the SuccessBrian ecosystem. Covers failure detection, fallback chain management, cron drift repair, and post-fix verification.

## When to Use

Load when:
- LLM provider returns 401/402/429 or hard stops (negative balance, revoked key)
- Cron jobs fail with "config drifted" after global model changes
- Enrichment pipelines stall because all fallback_providers point to the same throttled backend
- Post-fix verification is needed to confirm the ecosystem is actually resilient

## Execution Flow

1. **Detect** — identify provider failures and drift patterns
2. **Inject fallbacks** — ensure local Ollama is Priority #1, then KiloCode free models
3. **Repair cron drift** — pin unpinned jobs and clear stale snapshots
4. **Restart services** — reload cron ticker so config changes take effect
5. **Verify** — run independent checks, not just the script’s self-report

## Current-state rules and fresh verification

- Treat provider state as live data. Sonic (qwen-a3b, local) is the base model and the ONLY primary (Brian's rulings 2026-12-04/05: Sonic-only, no fallbacks, DeepSeek cloud removed). Check Sonic health on every run.
- (Retired 2026-12-05: free_fallback_refresh.py chain-writing — there are no fallback lists under Sonic-only.)
- Probe Sonic with retries and require non-empty content because local models can be slow on cold start.
- Historical cron snapshots are not drift by themselves. Scan active provider/model drift, explicit `config drifted` errors, and unpinned stale jobs, and always report `total_checked`.
- After edits, create a focused verifier with `tempfile.NamedTemporaryFile(prefix='hermes-verify-', dir='/tmp', delete=False)`, compile the changed scripts, exercise live probes and the fallback builder, inspect deployed configs, scan cron jobs, run monitor scripts, and clean the file in `finally`. Report this as **ad-hoc verification**, not a canonical suite result.
- See `references/verification-and-provider-state.md` for the Sep 10, 2026 run details and reusable verification checklist.

## Fallback Chain (canonical)

The canonical shape is:

```
Sonic (qwen-a3b, local llama-server) — the base model; no fallback chain exists.
```

(Retired 2026-12-05: the free_fallback_refresh chain machinery belonged to the multi-provider fallback era. Under Sonic-only there is no chain to generate.)

## Config Drift Repair

### Bug warning
`llm_failure_auto_fixer.py` may crash with `'NoneType' object is not subscriptable` during cron drift fixing. Do not trust its self-report of "0 drifted jobs" without independent verification.

### Manual repair procedure
1. Open `~/.hermes/profiles/altair/cron/jobs.json`
2. Find jobs where:
   - `model` is `null` AND `provider` is `null`
   - `provider_snapshot` or `model_snapshot` references `deepseek` or `minimax`
3. Patch the job:
   - `"model": "kilo-auto/free"`
   - `"provider": "kilocode"`
   - `"provider_snapshot": null`
   - `"model_snapshot": null`
4. Restart: `systemctl --user restart hermes-cron-ticker.service`
5. Re-run the auto-fixer to confirm clean state

### Independent verification
Run `scripts/verify_cron_drift.py` (see below) to scan all jobs for drift patterns. The script’s self-report is not authoritative.

## Verification Protocol

Run these checks after every cycle:

- Check Sonic health (local endpoint) — it is the only primary.
- `curl -s -X POST http://localhost:11434/v1/chat/completions` with `qwen2.5:7b` → must return non-empty content.
- `curl -s https://kilo.ai/api/gateway/models` → must list `kilo-auto/free`.
- Inspect every profile config: primary route is Sonic; no fallback entries; no DeepSeek references (the cloud lane is removed).
- Inspect `.env` files for empty or placeholder credentials; allow a valid global/profile key.
- `systemctl --user is-active hermes-cron-ticker.service` → must be active.
- Run `scripts/verify_cron_drift.py` or the auto-fixer drift scan and report `total_checked`, active drift, and unpinned stale jobs.
- (Removed: `deepseek_balance_monitor.py` / `verify_deepseek_and_finalize.py` checks — DeepSeek lane retired 2026-12-05.)
- After code edits, run a fresh ad-hoc verifier under `/tmp` with the `hermes-verify-` prefix and clean it up; label the result ad-hoc verification.

## Known Exceptions

- Historical Sep 7 notes below are superseded by live checks. The Sep 10 scan found 44 profile configs, a valid DeepSeek primary route, Ollama Priority #1 fallback, and 597 cron jobs with 0 drift.
- `alpha-bridge` and `deal_desk` may lack `config.yaml` or `fallback_providers` in older snapshots. Treat only the current live scan as authoritative.
- In this session (Sep 7, 2026), the `llm_failure_auto_fixer.py` executed successfully with **0 drifted jobs** and **0 config-drift issues** across all 39 profiles. The cron ticker is active and healthy.
- **Verification protocol fully passes** — all 7 checks green:
  - `curl -s http://localhost:11434/v1/chat/completions` with qwen2.5:7b → returns content ✓
  - `curl -s https://kilo.ai/api/gateway/models` → lists kilo-auto/free ✓
  - `grep -ri deepseek ~/.hermes/profiles/*/config.yaml` → returns nothing ✓
  - `grep -ri deepseek ~/.hermes/profiles/*/.env` → returns nothing ✓
  - `systemctl --user is-active hermes-cron-ticker.service` → active ✓
  - Monitor scripts pass: `deepseek_balance_monitor.py` → STATUS: OK, `verify_deepseek_and_finalize.py` → STATUS: PASS ✓
- **Ecosystem resilience verified** — Fallback chain (Ollama → KiloCode free models) works as expected; local Ollama provides escape hatch against external provider rate limits (e.g., KiloCode 429 errors).
- **Key insight**: Always verify claimed deployments with the actual verification script; skill/memory claims can diverge from reality. This session confirmed the ecosystem is resilient with 0 drifted jobs, contradicting earlier documented exceptions.

## Session Learnings (Sep 10, 2026)

- Live DeepSeek auth/balance passed at approximately $41.6; a valid global credential was retained and DeepSeek remained primary.
- The canonical refresher found 17 Kilo free text models and wrote a 13-entry chain with Ollama `qwen2.5:7b` first.
- Fresh ad-hoc verification passed: all four changed scripts compiled, live probes passed, 44 configs matched the expected routing state, 597 cron jobs had 0 drift, both monitor scripts passed, and the auto-fixer verification protocol was all true.
- The verifier was created under `/tmp` with the `hermes-verify-` prefix and deleted after execution; report this as ad-hoc verification, not a canonical suite result.

## Session Learnings (Sep 7, 2026) — HISTORICAL; superseded by Sep 10 live state

- **KiloCode gateway model availability changes**: The minimax/minimax-m3:free and minimax/minimax-m2.7:free models were removed from the KiloCode gateway, causing verification failures. The fallback chain must be regularly updated to reflect currently available free models.
- **Configuration drift and manual fixes required**: Found configuration drift requiring intervention: one unpinned cron job (altair/Daily AI Agency Prospect Report) with stale minimax snapshot, two config.yaml files with outdated minimax model defaults, and the auto-fixer script's TARGET_FALLBACK_CHAIN referencing unavailable minimax models. Applied manual fixes: cron job pinned, config defaults updated to kilo-auto/free, and auto-fixer script updated with current free models and increased restart timeout.
- **Verification protocol confirms resilience post-fix**: After manual fixes, all 7 checks pass: Ollama responsive, KiloCode gateway lists kilo-auto/free, no DeepSeek references in configs or env, cron ticker active, and monitor scripts report OK/PASS.
- **Ollama provides resilient escape hatch**: `ollama/qwen2.5:7b` at `http://localhost:11434/v1` serves as Priority #1 fallback across all profiles, immune to external provider rate limits (e.g., KiloCode 429 errors) and requiring no API key.
- **Two-layer cron bug pattern NOT applicable**: Cron ticker is active and jobs are clean — the "scheduler dead OR job logic wrong" pattern does not affect the current ecosystem state.
- **Ecosystem resilience verified**: Fallback chain works (Ollama → KiloCode free models). 39/39 profiles compliant, 0 drift, 0 failures.
- **Already-resilient pattern (Sep 7, 2026, 19:32 UTC)**: The llm_failure_auto_fixer.py ran with pre-check showing 0 issues across .env (0 DeepSeek keys), config (0 DeepSeek references), fallback_providers (Ollama Priority #1 present), and cron (ticker active). Post-check identical: Ollama=OK, KiloCode=OK (9 free models), CronTicker=OK. 0 profiles updated, 0 .env cleaned, 0 cron jobs pinned. STATUS: SUCCESS. This "already resilient" outcome — where the auto-fixer correctly reports SUCCESS without applying any configuration changes — is now a recognized pattern. Future runs that start with a clean bill of health will follow this zero-modification path. This contrasts with documented cases where the fixer identifies drift, unpinned jobs, or stale snapshots requiring intervention.

### Manual repair procedure (if needed)

1. Open `~/.hermes/profiles/altair/cron/jobs.json`
2. Find jobs where:
   - `model` is `null` AND `provider` is `null`
   - `provider_snapshot` or `model_snapshot` references `deepseek` or `minimax`
3. Patch the job:
   - `"model": "kilo-auto/free"`
   - `"provider": "kilocode"`
   - `"provider_snapshot": null`
   - `"model_snapshot": null`
4. Restart: `systemctl --user restart hermes-cron-ticker.service`
5. Re-run the auto-fixer to confirm clean state

### Independent verification

Run `scripts/verify_cron_drift.py` (see support files) to scan all jobs for drift patterns. The script's self-report is not authoritative — always cross-check with the verification protocol above.

## Support Files

- `scripts/verify_cron_drift.py` — scans `jobs.json` for unpinned jobs with stale deepseek/minimax snapshots
- `references/sep2026-cron-drift-fix.md` — session-specific detail on the `'NoneType'` bug and manual repair
- `references/verification-and-provider-state.md` — Sep 10, 2026 live provider state and fresh ad-hoc verification checklist
- `references/sep7-2026-1919-llm-auto-fixer-run.md` — documentation of the Sep 7 19:19 CDT run confirming ecosystem resilience with zero intervention required

## Related Skills

free-llm-routing, free-model-offer-intel, model-routing, self-healing, fix-registry
