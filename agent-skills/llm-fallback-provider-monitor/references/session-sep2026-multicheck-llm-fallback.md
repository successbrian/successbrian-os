# Multi-Profile Drift Correction — Sep 2026 Session

## Context

Sep 4, 2026 session: Found and fixed fleet-wide config drift from DeepSeek→Kilocode
transition across 24 profiles. 85 drifted + 204 unpinned + 42 partial-pin cron jobs.

## What Changed

1. **pin_drifted_jobs_all_profiles()** — Added to the `llm-failure-auto-fixer` skill
   script. Iterates ALL profiles under `/home/successbrian/.hermes/profiles/*/cron/jobs.json`
   (original only scanned altair).

2. **Partial-pin detection** — Jobs with model set but provider=None are now caught:
   ```python
   elif model is not None and provider is None:
       job["provider"] = "kilocode"
   ```

3. **llm-failure-auto-fixer-monitor cron job** — Fixed provider=None → provider=kilocode.
   This job runs every 30min and monitors LLM provider health.

## DeepSeek Balance State

- altair .env key: valid (HTTP 200), balance ~$1.39 (below $3 kill-switch threshold)
- ~/.config/deepseek_key: INVALID (HTTP 401, different key)
- DeepSeek is NOT in any fallback_chains anymore — kilocode is primary everywhere

## Verification Script

```bash
python3 /home/agents/workspace/final_verification.py
# Output: 24 profiles checked, 0 deepseek, 0 minimax, 0 unpinned
```

## See Also

- `llm-resilience/references/session-sep2026-multicheck-findings.md` — full analysis
- `two-layer-cron-bug-pattern/SKILL.md` — multi-profile pinning section
- Skill script: `devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer.py`
- Phase 2 script: `devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer_multicheck.py`
