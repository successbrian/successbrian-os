# Fleet Health Trend Tracking

## Why Snapshots Aren't Enough

A cycle report that says `12 active / 12 known` one cycle and `5 active / 11 known` two hours later has missed the trend. The intermediate values (11, 8, 7) are where the signal lives.

**Fleet health is a time series, not a point value.**

## Pattern

```python
# After rpc.discover
result = rpc("rpc.discover")
known = result.get("result", {}).get("agents_known", [])
active = result.get("result", {}).get("agents_active", [])
current_active = len(active)
current_known = len(known)

# Track prior value (store in report or local variable)
# In a cron cycle script, the prior value is whatever the last cycle logged.
# For simplicity, any agent count change > 10% gets flagged.
prev_active = current_active  # in practice, read from last cycle's output
delta = current_active - prev_active
pct_change = abs(delta / max(prev_active, 1)) * 100

if delta < 0 and pct_change > 10:
    print(f"  📉 Fleet health: {prev_active}→{current_active} active ({delta}, {pct_change:.0f}% drop)")
elif delta > 0 and pct_change > 10:
    print(f"  📈 Fleet health: {prev_active}→{current_active} active (+{delta}, {pct_change:.0f}% gain)")
else:
    print(f"  Fleet health: {current_active} active / {current_known} known")
```

## When to Escalate

- **3+ consecutive negative-delta cycles** → sustained decline, not noise
- **>25% decline from peak** → significant fleet event, flag as `⚠️` in report
- **>50% decline from peak** → critical, escalate to orchestrator

## Real Example: Nashville (C100→C104)

| Cycle | Active | Known | Delta | Cumulative % from peak |
|-------|:------:|:-----:|:-----:|:----------------------:|
| C100  | 12     | 12    | —     | 0% (peak) |
| C101  | 11     | 12    | -1    | -8% |
| C102  | 8      | 11    | -3    | -33% |
| C103  | 7      | 11    | -1    | -42% |
| C104  | 5      | 11    | -2    | **-58%** |

At C102 (−33%) the trend was visible but no single cycle flagged it as unusual. By C104 the fleet had lost over half its active agents and the 4-cycle sustained decline was unmistakable.

## Integration with Cycle Reports

Every scout cycle should include a fleet health line in the report:

```
Fleet health: 5 active / 11 known (peak was 12, −58% over 4 cycles → ⚠️)
```

This is distinct from `hub/status` (queue depth, uptime, TTL stats) — fleet health trend tracks the active-agent time series.

## Caveats

- `rpc.discover` returns BOTH `agents_known` (all ever-registered IDs) and `agents_active` (subset currently heartbeating). Use `agents_active` length, not `agents_known`.
- Re-registering an agent may temporarily inflate the active count if the hub hasn't aged out the prior registration.
- Agents on different poll schedules may naturally go in and out of active state — 2-cycle drops are normal. 4+ cycle drops are not.
- The hub's `heartbeat_ttl` is 120s. If your cycle cadence is >2 min, you're working with stale data. Note `hub uptime` alongside fleet health.
