# Cycle Script Upgrades — v1.41.0

The `scripts/a2a-cycle.py` was patched on 2026-07-06 to add three capabilities
that were discovered to be missing during the Jul 6 11:06 UTC cycle.

## 1. Live Event Calendar Queries (Phase 3)

**Before (stub):** Phase 3 printed "Calendar maturity: confirmed mature (expecting
0 new discoveries)" and checked only A2A message event mentions. It never
queried `people.events`, so a real event (SCW Atlanta MANIA, id=27) was missed
in the initial report.

**After:** Phase 3 queries `people.events` directly:
```sql
SELECT id, event_name, event_date, city, state, is_active
FROM people.events
WHERE pipeline = 'oliabo_atlanta'
ORDER BY event_date;
```

**Critical column names (NOT intuitive):**
| Column | Actual Name | Wrong Name (ERROR) |
|--------|-------------|-------------------|
| Event name | `event_name` | `name` |
| Active flag | `is_active` | `status` |

These are NOT recent schema changes — the `name` and `status` columns never
existed in `people.events`. Every new scout agent should verify column names
with `\d people.events` before writing event queries.

## 2. Pipeline Delta Tracking (Mid-Cycle Seeding Detection)

The `scout-wake-cycle.md` reference in `lead-campaign-management` emphasizes
tracking prior pipeline counts, but the cycle script had no state persistence.

**State file:** `~/.hermes/profiles/oliabo-atlanta/cycle-scripts/.pipeline_state.json`

```json
{"pipeline_total": 17836, "cycle_tag": "2026-07-06T1106TUTC", "timestamp": "2026-07-06 11:06 UTC"}
```

On each cycle, the script loads this file, queries current total, computes
`delta = current - prior`, and flags:
- **Positive delta (🚨):** Pipeline grew — likely mid-cycle seeding by orchestrator
- **Negative delta (⚠️):** Pipeline shrank — possible data loss or cleanup
- **Zero delta:** Stable — no change since last cycle

## 3. Email Tracking Query (Phase 2)

**Added queries:**
```sql
-- Sent count
SELECT COUNT(*) FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'sent';

-- Open count (note: only exists after sends happen)
SELECT COUNT(*) FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'open';

-- Reply count
SELECT COUNT(*) FROM people.email_tracking et
JOIN people.pipelines pl ON pl.person_id = et.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'reply';
```

## 4. Supplemental Correction Pattern

When the cycle script detects events AFTER sending its initial B2A report
(e.g., the events query returns results, or manual investigation finds new
events that the script's Phase 3 missed), send a supplemental report:

```python
{
    "type": "event_discovery",
    "agent": "oliabo-atlanta",
    "cycle": "<CYCLE_TAG>-SUPPLEMENT",
    "status": "active",
    "new_event_found": True,
    "event": { ... event details ... },
    "pipeline_update": { ... corrected pipeline stats ... }
}
```

Send to all reachable orchestrators (altair, meghan-alpha, oliabo-lead). This
overrides the initial report's `new_discovered: 0` claim.

## Why This Happens

The cycle script runs Phase 1-4 sequentially. By the time Phase 3 runs and
finds events, Phase 4 has already prepared a report with `event_mentions` set
based on A2A message content (not DB content). The report payload needs to
reflect what Phase 3 actually found, not what Phase 1 saw in messages.
