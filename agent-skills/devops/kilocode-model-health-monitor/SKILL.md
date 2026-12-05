---
name: kilocode-model-health-monitor
description: Run KiloCode health checks. Report deltas only.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# KiloCode Model Health Monitor

## Purpose
Run model health checks against KiloCode gateway and detect degradation. Only report to Brian when a model's health **worsened** since the last check.

## Core Principle
**Report only on delta — never a healthy status dump.** The session-end protocol rejects verbose healthy logs in favor of exception reporting.

## Standard Operating Procedure

### 1. Run Health Check

Execute the health check script:
```bash
python3 /home/agents/workspace/scripts/model-health-check.py
```

Output is written to `/home/agents/workspace/config/model-health.json`.

### 2. Compare Against Previous Check

Load both files:
```bash
python3 -c "
import json
prev = json.load(open('/home/agents/workspace/config/model-health-previous.json'))
curr = json.load(open('/home/agents/workspace/config/model-health.json'))
"
```

Compare status changes. Track:
- OK → BAD_RESPONSE/ERROR/EXCEPTION (degradation)
- Rate limit changes
- New 403/402 (subscription issues)
- New 404 (model removed)

### 3. Delta Detection Logic

```python
rank = {'OK': 0, 'BAD_RESPONSE': 1, 'ERROR': 2, 'EXCEPTION': 3}
for model in prev_results:
    p = prev_results[model]
    c = curr_results[model]
    if rank.get(c['status']) > rank.get(p['status']):
        # DEGRADED — report to Brian
        print(f"DEGRADED: {model}: {p['status']} -> {c['status']}")
```

### 4. Report Format

If degradation detected, report:
```
DEGRADED: <model>: OLD_STATUS -> NEW_STATUS
```

If no degradation, respond with exactly:
```
[SILENT]
```

### 5. Push to AnythingLLM

After health check, push report to AnythingLLM `sbos-tools-services` workspace regardless of degradation status.

## Pitfall: Script Bug — NoneType.strip on cohere and dots-studio (Sep 18, 2026)

`model-health-check.py` crashes with `'NoneType' object has no attribute 'strip'` on two models **consistently across runs** (also present Sep 17):
- `cohere/north-mini-code:free`
- `dots-studio/dots-3-note-preview:free`

These always report `EXCEPTION` (0ms) regardless of actual availability. Do not treat as a network issue or model removal — it's a script bug. The models may or may not be available; the check cannot determine this until fixed.

**Fix:** The script passes `None` into a `.strip()` call when the model response is null/empty. Patch the error handler to handle None responses before string operations.

## Pitfall: kilo-auto Sub-Routers Return HTTP 402 (Sep 18, 2026)

The kilo-auto sub-routers `/balanced`, `/efficient`, and `/frontier` all return `HTTP 402: Paid Model - Credits Required` despite being classified as auto-routers (presumably free). Only `kilo-auto/free` responds OK. When evaluating gateway health, do not count sub-router 402s as "unavailable" — they require paid credits in the gateway. Only `kilo-auto/free` is the viable free path.

## Pitfall: Running Against Stale Model Lists

The `model-health-check.py` tests a hardcoded list that includes models no longer in the free tier:
- `kwaipilot/kat-coder-pro-v2.5:free` — went paid Jul 24-27
- `tencent/hy3:free` — removed Aug 31
- `minimax/minimax-m3:free` — 404

**Fix:** Sync model list from `kilocode-gateway.json` → `free_models` before testing.

## Pitfall: No API Key in Cron Environment

**What happened:** The script reads API key from only `config.yaml` and `env var`. Cron has no env var, causing "No KiloCode API key found".

**Fix:** Patched `get_kilocode_key()` to also read from `.env` file.

## Related Skills
- `kilocode-model-selector` — Unified KiloCode gateway model management
- `anythingllm-health-monitor` — AnythingLLM health monitoring