# Orchestrator Validation + Cross-City Event Check Pattern

## Proven Approach (Jul 15, 2026 Cycle)

When checking for events and cross-city intelligence during scout cycles, use this validated pattern:

### Step 1: Validate Orchestrators Against rpc.discover
```python
discover = rpc("rpc.discover")
known_agents = discover.get("result", {}).get("agents_known", [])
valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]
invalid_orchs = [o for o in ORCHESTRATORS if o not in known_agents]  # Log but skip
```

**Why:** `olaobo-nashville` was documented as having 367K leads in previous cycles but was OFFLINE on the hub during this cycle. Do NOT assume orchestrator presence — validate every cycle.

### Step 2: Check Scout Status Before Reporting
```python
agents_list = rpc("agents/list")
agents = agents_list.get("result", {}).get("agents", {})
for scout_id in ["oliabo-nashville", "oliabo-atlanta", "oliabo-chicago"]:
    info = agents.get(scout_id, {})
    print(f"{scout_id}: status={info.get('status')}, host={info.get('host')}")
```

### Step 3: Query Events Table (if exists)
```python
# Check people_unified.people.events for conflict detection
events_sql = "SELECT event_name, city, state, event_date::text FROM people.events WHERE event_date BETWEEN '2026-08-01' AND '2026-08-31';"
# Result: Women's Wellness & Wealth Expo (Atlanta, Aug 15) conflicts with Dream Big Fresno
```

### Cross-City Intelligence Summary (Jul 15, 2026)

| Scout | Status | Pipeline | Notes |
|-------|--------|----------|-------|
| oliabo-fresno | active | 37,727 | Current cycle |
| oliabo-nashville | offline | 367,737 | Former identity, offline |
| oliabo-atlanta | offline | N/A | No event info in DB |

### Key Finding: Aug 15 Conflict
Both events on **Saturday, August 15, 2026**:
- **Dream Big Fresno** (Fresno, CA) — Joe Morton (COO) speaking
- **Women's Wellness & Wealth Expo & Retreat** (Atlanta, GA) — Same-day competitor

This is actionable intel for prospecting strategy — Atlanta prospects could be offered travel incentives to attend Dream Big Fresno instead.

## Orchestrator Validation Checklist

1. `valid_orchs = [o for o in ORCHESTRATORS if o in known_agents]`
2. Log invalid orchestrators but continue (they may be temporarily offline)
3. Send reports to valid orchestrators in priority order
4. Track `sent` vs `failed` response from each `message/send` call

## Pattern for Future Cycles

```python
# Cross-city event awareness
aug_events = pg_unix("SELECT event_name, city, state FROM people.events WHERE event_date BETWEEN '2026-08-01' AND '2026-08-31';")
for line in aug_events.split('\n'):
    if 'Fresno' in line or 'Wellness' in line or 'Aug 15' in line:
        print(f"CONFLICT FOUND: {line}")
```