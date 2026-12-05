# DealsDesk Recovery — Aug 5, 2026

## Incident: DealsDesk Agent Unreachable

Brian reported "dealsdesk doesnt open the dealsdesk agent."

## Root Causes Found (3 distinct issues)

### 1. Hermes Gateway Dead Since Jul 20 (16 days)

The DealsDesk Hermes profile gateway (`hermes --profile dealsdesk`) was started from bash, not systemd. When it received SIGTERM on Jul 20 (loadavg 23.49, `hermes gateway restart` loop), it exited and nothing restarted it.

**Evidence:**
- `gateway_state.json`: `"gateway_state": "stopped"`, last updated `2026-07-20T07:35:34Z`
- `gateway-exit-diag.log`: `"tag": "gateway.exit_nonzero"`, PID 53996
- No systemd unit existed for this gateway

**Fix:** `hermes gateway install --profile dealsdesk`

### 2. DB Errors in dealsdesk_agent.py (Python scanner service)

Three sequential bugs in the marketplace_listings INSERT at line 258-289:

**Bug A — `EXCLUDED.price` column mismatch:**
- Symptom: `column excluded.price does not exist` on deal_pipeline INSERT
- Root cause: Old code (commit 42fe3e1, Jul 29) used `EXCLUDED.price` but table uses `acquisition_cost`
- Source was fixed Aug 4 at 11:34, but systemd process PID 54020 (started Jul 29) still had old code in memory
- Fix: Restarted service to pick up the Aug 4 fix

**Bug B — params/placeholders mismatch:**
- Symptom: `not all arguments converted during string formatting`
- Root cause: 12 params passed but only 11 `%s` placeholders. Orphan param `f"p{priority}"` had no matching column
- Fix: Removed `f"p{priority}"` from params tuple at line 287

**Bug C — Partial unique index ON CONFLICT:**
- Symptom: `there is no unique or exclusion constraint matching the ON CONFLICT specification`
- Root cause: `marketplace_listings` has partial unique index `WHERE url IS NOT NULL AND url <> ''` but ON CONFLICT used bare `(source, url)`
- Fix: Changed to `ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET`

### 3. Two Services Running Same Script

`dealsdesk-agent.service` and `dealsdesk-pipeline.service` (triggered by `dealsdesk-pipeline.timer`) both run `/home/dealsdesk/dealsdesk_agent.py` — an infinite-loop scanner. This means every scan cycle runs twice.

**Detection:** `/proc/PID/cgroup` revealed different cgroups:
- PID 27584 → `dealsdesk-pipeline.service`
- PID 29117 → `dealsdesk-agent.service`

**Status:** Flagged to Brian for consolidation.

## Aliases

Added to `~/.bashrc` (line 141, alongside other agent aliases):
```
alias dealsdesk="hermes --profile dealsdesk"
```

Placed directly in `.bashrc` rather than `.bash_aliases` — other aliases (`enrichment`, `lyra`) follow the same pattern at lines 138-140.

## Key Files

| File | Purpose |
|------|---------|
| `/home/dealsdesk/dealsdesk_agent.py` | Main deal scanner (lines 258-289: marketplace INSERT) |
| `/etc/systemd/system/dealsdesk-agent.service` | Main agent service |
| `/etc/systemd/system/dealsdesk-pipeline.service` | Timer-triggered duplicate (every 2h) |
| `~/.config/systemd/user/hermes-gateway-dealsdesk.service` | Hermes gateway (installed Aug 5) |
| `ecosystem_central.public.marketplace_listings` | Has partial unique index on (source, url) |
| `ecosystem_central.public.deal_pipeline` | Uses `acquisition_cost`, not `price` |

## Verification Script

`/tmp/hermes-verify-dealsdesk-fix.py` — 5 checks: orphan param removed, ON CONFLICT WHERE present, placeholder count, real DB upsert, syntax check. All passed.
