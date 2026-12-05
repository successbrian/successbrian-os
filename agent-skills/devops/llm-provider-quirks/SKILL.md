---
name: llm-provider-quirks
description: Provider failure detection and config update quirks.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM Provider Quirks

Reference notes for LLM provider failure detection and config updates.

## DeepSeek `/user/balance` Response Structure

The `/user/balance` endpoint is the reliable failure detector. `/v1/models` returns HTTP 200 even without valid auth.

**Actual response when account is unavailable:**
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

**Detection rules:**
- `is_available=false` → hard stop, enrichment halts immediately
- `total_balance < 3.0` → below kill-switch threshold
- Negative balance → account in debt, API calls will fail

**Parsing pattern:**
```python
data = response.json()
if not data.get('is_available', True):
    # hard stop
balance_infos = data.get('balance_infos', [])
balance = float(balance_infos[0].get('total_balance', '0')) if balance_infos else 0.0
```

## Config Update Safety

Always use `yaml.safe_load()` + `yaml.dump()` for config.yaml edits. Line-based text manipulation corrupts YAML structure (confirmed Sep 5 corruption event). Always backup before write, validate YAML parses after write.

## Removing a provider → neutralize the re-injectors

Removing a provider from `fallback_providers` (e.g. local ollama) gets silently reverted ~30-40 min later by auto-fixer cron jobs + the skills they load + injector scripts in multiple dirs. Neutralize all three (pause the job, banner the skill, `.disabled` the scripts) and re-verify ~40 min later. See `references/removing-a-provider-reinjection-loop.md`.

## KiloCode Model Sync Bearer Token Bug

Multiple copies of `kilocode-model-sync.py` have a recurring bug where `f'Authorization: Bearer ***'` is used instead of `f'Authorization: Bearer {key}'`. The `get_kilocode_key()` function returns the real key but the curl command ignores it. This has recurred across multiple sessions (Aug 28, Aug 30, Sep 3).

**Affected scripts:**
- `/home/successbrian/.hermes/scripts/kilocode-model-sync.py`
- `/home/agents/workspace/scripts/kilocode-model-sync.py`
- `/home/successbrian/.hermes/profiles/altair/skills/devops/kilocode-model-selector/scripts/kilocode-model-sync.py`

**Detection:** Static code analysis: `if "Bearer ***" in src` in verify-kilocode-sync.py.

**Note:** The `/models` endpoint is PUBLIC (no auth required), so this bug is latent, not a silent failure.