# Cross-City Intelligence Gathering

**Pattern:** Query another scout's pipeline data when that scout is offline on the hub.

**Observed:** Jul 14, 2026 — oliabo-atlanta offline, but Atlanta pipeline (383,619) queryable via `people_unified`.

## When This Applies

1. Hub shows scout as `offline` or `stale` via `agents/list`
2. You need to know their pipeline size, event intel, or lead sources
3. Database remains accessible despite offline hub status

## Query Patterns

```python
# Get pipeline count for any scout (no auth needed, Unix socket)
def get_pipeline_count(pipeline_name):
    return subprocess.run(
        ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c',
         f"SELECT COUNT(*) FROM people.pipelines WHERE pipeline = '{pipeline_name}';"],
        capture_output=True, text=True, timeout=15
    ).stdout.strip()

# Atlanta example
atlanta_count = get_pipeline_count('oliabo_atlanta')  # 383,619

# Cross-city event awareness (same-day conflicts)
# Check for Aug 15 events in competing cities
def check_competing_events(event_date, competing_cities):
    sql = f"""SELECT event_name, city, state, event_date::text, venue
              FROM people.events 
              WHERE event_date = '{event_date}' 
                AND city ILIKE ANY(ARRAY['%{{city1}%','%{city2}%'])"""
    # Returns events in competing territories on same day
```

## Strategic Use Cases

1. **Same-day competitor detection**: Atlanta has Women's Wellness & Wealth Expo on Aug 15
2. **Lead source comparison**: Atlanta NPI sources vs Fresno NPI sources
3. **Email coverage benchmarking**: Atlanta 7.8% vs Fresno 0.1% (opportunity for Fresno to improve)
4. **Resource allocation**: Offline scout's large pipeline suggests market importance

## Hub Status vs Database Status

| Scout Status (hub) | Database Status | Can Query? | Notes |
|-------------------|-----------------|------------|-------|
| active | normal | ✅ | Both hub + DB available |
| offline | accessible | ✅ | DB queries work, hub messages queued |
| offline | unavailable | ❌ | Both systems down |
| stale (>120s) | accessible | ✅ | DB works, hub needs heartbeat |

Always favor database queries when the scout is offline — the data is real-time even if the scout identity is stale.