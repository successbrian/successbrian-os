# minimax-m3:free Daily Rate Limit Pattern

**Date:** 2026-09-05
**Severity:** Hard block under fleet load
**Status:** Removed from active fallback chains

## Symptom

Fleet-wide `429 Rate limit exceeded` errors originating from `minimax/minimax-m3:free`:

```
KiloCode HTTP error: 429 {"error":{"message":"Rate limit exceeded: limit_rpd/minimax/minimax-m3-20260531/<id>. Daily limit reached for minimax/minimax-m3:free via GMICloud. Credits don't affect..."}}
```

## Why deprioritization failed

Prior sessions moved `minimax-m3:free` to the last fallback position. Under single-agent or low-concurrency use this reduced collisions, but under fleet load (multiple agents, multiple cron cycles per minute) the daily limit was still hit. Position in the chain does not matter when the model is saturated.

## Root cause

- `minimax-m3:free` is served via GMICloud on OpenRouter/KiloCode gateway
- Daily request quota is shared across all fleet users of that model
- Concurrent cycles from 28+ profiles + Meghan CEO cycles exhaust the pool within minutes during peak load

## Fix applied

1. Removed `minimax/minimax-m3:free` from global `config.yaml` fallback_providers
2. Removed `minimax/minimax-m3:free` from all profile `config.yaml` fallback_providers
3. Patched `meghan-alpha-kilocode.service` unit file:
   - `Environment=KILOCODE_MODEL=minimax/minimax-m3:free` → `Environment=KILOCODE_MODEL=kilo-auto/free`
   - `systemctl daemon-reload && systemctl restart meghan-alpha-kilocode.service`
4. Verified replacement models (`poolside/laguna-s-2.1:free`, `nemotron-3-ultra-550b-a55b:free`) do not trigger the same daily limit under fleet load

## Verification

- `kilo-auto/free` returns HTTP 200 under concurrent test
- `minimax-m3:free` continues to return 429 during the same window (daily limit still exhausted)
- Meghan service env confirmed: `KILOCODE_MODEL=kilo-auto/free`
- 5-minute post-fix window: 429 count dropped from 60+/5min to 0/5min

## Log signature for detection

```
Rate limit exceeded: limit_rpd/minimax/minimax-m3-<date>/<uuid>. Daily limit reached for minimax/minimax-m3:free via GMICloud.
```

## Replacement guidance

When a free model shows fleet-wide daily-limit 429s:
1. Remove it from ALL config files (global + profiles + service units)
2. Substitute with a model that has higher daily throughput under concurrency
3. Verify via live test that the excluded model still 429s while replacement succeeds
4. Do not keep the saturated model as a "last resort" — it will trigger regardless of position
