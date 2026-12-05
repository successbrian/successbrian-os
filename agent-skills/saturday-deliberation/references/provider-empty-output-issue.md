# Provider Empty Output Issue (2026-07-18)

## Symptom
During dry-run of Saturday Deliberation v2.0.0, all test agents returned:
```
ERROR: No output from provider (altair)
ERROR: No output from provider (lyra)
ERROR: No output from provider (meghan-gamma)
```

## Environment
- **Model**: `nvidia/nemotron-3-ultra-550b-a55b:free`
- **Provider**: Kilo Gateway (KiloCode)
- **Profile**: `altair`
- **Runner**: In-process `saturday_deliberation.py` (not CLI subprocess)

## Observed Provider Rotation (Single Session)
1. `deepseek-chat` (DeepSeek) — original
2. `claude-fable-5` (Anthropic via Kilo) — intermediate
3. `nvidia/nemotron-3-ultra-550b-a55b:free` (Kilo) — current, failing

All switches occurred within ~2 hours.

## Diagnostic Steps Needed

### 1. Direct Model Test
```bash
hermes chat -q "Say hello" --model nvidia/nemotron-3-ultra-550b-a55b:free --provider kilocode --profile altair
```

### 2. Check Auth Status
```bash
hermes auth list --profile altair --json
# Look for: "exhausted": true, "balance": 0, or error states
```

### 3. Test Fallback Chain
```bash
# Force OpenRouter Gemini fallback
hermes chat -q "test" --model google/gemini-2.5-flash --provider openrouter --profile altair
```

### 4. Check Kilo Gateway Logs
```bash
# If gateway running, check logs for error patterns
grep -i "nemotron\|kilo\|rate.limit\|quota" ~/.hermes/logs/gateway.log | tail -20
```

## Potential Causes

| Cause | Evidence | Fix |
|-------|----------|-----|
| Kilo free tier quota exhausted | Rapid provider switching suggests quota pressure | Wait for reset / add backup API keys to Kilo pool |
| Prompt format mismatch | Nemotron may expect different role format | Adjust `provider_fallback.py` message construction for Nemotron |
| Streaming handler bug | In-process runner may not collect streamed chunks | Check `saturday_deliberation.py` LLM call logic |
| Auth token expired | Kilo OAuth token may need refresh | `hermes auth add kilocode` or re-auth |

## Code Locations to Check
- `provider_fallback.py` → `get_next_available_provider()` and `call_provider()`
- `saturday_deliberation.py` → `_call_agent()` method (LLM invocation)
- `agent_personas.py` → prompt construction (message format)

## Workaround for Saturday Window
If unresolved before 12pm CT:
1. Force provider to `google/gemini-2.5-flash` via `HERMES_PROVIDER=openrouter` env var
2. Run deliberation sequentially (not parallel) to reduce concurrent quota pressure
3. Reduce `--max-tasks` to process critical tasks only

## Recovery Pattern: Backup File Restoration (Discovered Jul 18)
When ALL provider calls fail with "ERROR: No output from provider", check timestamped backup files in `/home/successbrian/deliberations/`:
```bash
ls -la /home/successbrian/deliberations/tasks.json.bak.*
```
The backup from `2026-07-18_095919` (before the failed review batch at 10:06-10:07) contained **working altair_position values** for all 26 tasks, including:
- Task 3 (GPU strategy): `"RTX 3060 12GB now - sweet spot for 7B models"` (HIGH confidence)
- Task 2 (Server acquisition): `"R730XD upgrade path over R740XD $899"` (MEDIUM-HIGH)
- Task 18 (Networking): `"Tailscale mesh - zero-config, handles NAT/firewall"` (HIGH)
- etc.

**Procedure**:
1. Identify latest backup before the failed review timestamp
2. Read backup: `cat /home/successbrian/deliberations/tasks.json.bak.20260718_095919 | jq '.'`
3. Extract `altair_position` and `altair_confidence` for each task
4. Use as evidence in manual deliberation or to populate `tasks.json` for verification loop
5. Document in `resolution_notes` that position recovered from backup

**Why this works**: The provider failure affected the *current* review batch (clustered at 10:06:13–10:07:04). Prior successful reviews are preserved in hourly backups created by the deliberation runner.

## Related
- `references/dealsdesk-integration.md` — same session, same dry-run
- `references/debugging-patterns-jul18-2026.md` — general debugging patterns