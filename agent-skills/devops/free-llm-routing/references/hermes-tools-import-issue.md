# hermes_tools Import Issue — LLM Failure Auto-Fixer

**Session**: 2026-09-04 Altair LLM Failure Auto-Fixer run  
**Problem**: `llm-failure-auto-fixer` script failed with `ModuleNotFoundError: No module named 'hermes_tools'` when executed from cron context.

## Diagnosis

The `llm-failure-auto-fixer.py` script (lines 16-17) attempts to add project roots to `sys.path`:

```python
sys.path.append('/home/successbrian/.hermes')
sys.path.append('/home/successbrian/.hermes/profiles/altair')
```

However, these paths may not include the `hermes_tools` package depending on the execution context (cron job, background process, different shell). The `hermes_tools` module IS available and functional — it was used successfully throughout the same session for `web_search`, `terminal`, and `execute_code` calls.

## Resolution

When running the `llm-failure-auto-fixer` script, ensure either:

1. **Activate the Hermes agent virtual environment**:
   ```bash
   source /home/successbrian/.hermes/hermes-agent/venv/bin/activate
   ```

2. **Or set PYTHONATH to include the project root**:
   ```bash
   export PYTHONPATH=/home/successbrian/.hermes:$PYTHONPATH
   ```

3. **Or run from thealtair profile directory** (where the path appends in the script are effective):
   ```bash
   cd /home/successbrian/.hermes/profiles/altair
   python3 llm_failure_auto_fixer.py
   ```

4. **Recommended for cron jobs**: Use the standalone-safe `llm_failure_auto_fixer_simple.py` instead, which only uses `subprocess` + `urllib` — no `hermes_tools` import required. The main script (`llm_failure_auto_fixer.py`) should only be invoked from within a Hermes gateway or agent action context where `hermes_tools` is available.

## Config Drift Protection Pattern (Sep 4, 2026)

When running the auto-fixer in cron context, be aware that Hermes runtime has a **config drift protection** mechanism:

- When `config.yaml` is updated (e.g., provider switch `deepseek` → `kilocode`), cron jobs in `jobs.json` with `provider_snapshot`/`model_snapshot` fields matching the OLD config are:
  1. **Auto-migrated**: Active `provider`/`model` fields updated to match new config (`kilocode`/`kilo-auto/free`)
  2. **Blocked if unpinned**: Raises `RuntimeError: Skipped to prevent unintended spend: global inference config drifted since this job was created (provider 'deepseek' -> 'kilocode'; model 'deepseek/deepseek-v4-pro' -> 'kilo-auto/free')`. No inference call is made.

To check if a cron job is still actively using a stale provider:
- Check the **active `provider`/`model` fields** — NOT `provider_snapshot`/`model_snapshot` (which are historical)
- If `provider == "kilocode"` and `provider_snapshot == "deepseek"` → job is auto-migrated, safe
- Only flag if `provider == "deepseek"` (active field still references old provider)

This was observed in the altair profile's `cron/jobs.json` where 3 jobs had deepseek snapshots but were already migrated to `provider=kilocode, model=kilo-auto/free` and blocked by drift protection — zero unintended spend occurred.

## Verification

After resolving the import, verify the script runs to completion:

```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer/scripts/llm_failure_auto_fixer.py
```

Expected: Script detects DeepSeek failure, updates cron jobs to kilocode/kilo-auto/free fallbacks, verifies config, and logs the fix — as demonstrated in the 2026-09-04 fix report.

## Related

- Skill: `llm-failure-auto-fixer` (user-owned, requires adoption for direct patching)
- Umbrella: `free-llm-routing` — provides the free LLM router infrastructure this auto-fixer coordinates with
- Fix report: `fallback_validation_20260904_060016.json` in `~/.hermes/profiles/altair/cron/output/`