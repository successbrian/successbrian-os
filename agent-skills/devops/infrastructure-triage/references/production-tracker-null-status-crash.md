# production-tracker null-status crash (Aug 31 2026)

## Symptom

`python3 ~/.hermes/scripts/production_tracker.py` exits with `AttributeError: 'NoneType' object has no attribute 'replace'`. The hourly collection NEVER reaches `production_hourly` table, so production_alerts freeze and `production_reactions.py` escalation is blocked.

## Crash site

```
File "/home/successbrian/.hermes/scripts/production_tracker.py", line 220, in collect_oliabo_leads
    safe_status = status.replace(" ", "_")
```

## Root cause

`status_breakdown` is built from `GROUP BY status` on `lead_scraper.oliabo_leads` AND `people_unified.people.people`. Both tables contain:

1. **NULL statuses** — rows where the `status` column was never set
2. **Geographic tags stored in status** — e.g. 233 rows with `status='geo:edina_25mi'` (legacy pollution from the geographic-scope fix that needs to be re-classified and the geo tag moved to a separate column)

The `for status, count in status_breakdown.items()` loop calls `status.replace()` without a NULL guard, and `None.replace` raises `AttributeError`.

## Fix (already shipped Aug 31)

```python
for status, count in status_breakdown.items():
    if status is None:
        safe_status = "null"
    else:
        safe_status = str(status).replace(" ", "_")
    results.append((f"leads_status_{safe_status}", count, "count", False))
```

Patch file: `~/.hermes/scripts/production_tracker.py`, line ~219-222.

## Verification

```bash
cd /home/successbrian && python3 .hermes/scripts/production_tracker.py
# Expect: "Collected 46 metrics across 5 pipelines", exit 0

PGPASSWORD=your-password-here psql -h 127.0.0.1 -U postgres -d ecosystem_central -c \
  "SELECT count(*), max(recorded_at) FROM production_hourly WHERE recorded_at >= NOW() - INTERVAL '15 minutes'"
# Expect: count > 0, recorded_at within 5 min
```

## Lesson — applies to every collector in any hourly metric script

**Rule**: any time a collector does `{row[0]: row[1] for row in cursor.fetchall()}` from a `GROUP BY` on a NULLABLE column, the downstream loop MUST handle:

| Hazard | Guard |
|---|---|
| `value is None` | `safe_value = "null"` |
| `value` is non-string (numeric/JSONB/enum) | `safe_value = str(value)` |
| `value` contains spaces/colons | `.replace(" ", "_")` on `str(value)` |

Do NOT add `WHERE col IS NOT NULL` to the SQL — that silently loses the count, hiding the real data problem. Better to name it `leads_status_null` in the metric than lose visibility.

## Other collectors in production_tracker.py to audit

| Function | Pattern present? | Action |
|---|---|---|
| `collect_oliabo_leads` | **fixed** | none |
| `collect_oliabo_signups` | uses `count(*)` only | safe |
| `collect_msv_pipeline` | iterates task rows; `last_error` is NULLABLE | audit `last_error` consumers |
| `collect_revenue` | `GROUP BY event_type` (enum NOT NULL) | safe |
| `collect_vera_enricher` | aggregate `count(*)` only | safe |

**Audit command** for future drift:

```bash
grep -n '\.replace(' ~/.hermes/scripts/production_tracker.py
```

If a new collector appears, every `.replace(` call after a dict-comprehension from `GROUP BY` needs the three-line NULL guard.

## Related

- **infrastructure-triage** umbrella skill (this one) — class-level fix library
- **production-tracking-system** skill — owns the high-level hourly/daily tracking workflow (this bug belongs there too; flagged for user to adopt that skill before curator can patch it in place)
- **production-status-taxonomy** (from Oliabo campaign notes) — geo tags should live in a separate column, not in `status`. Fixing the upstream cause prevents this category of bug.

## Why this matters

The production monitoring chain is:

```
production_tracker.py → production_hourly → production_alerts → production_reactions.py → escalation
```

A silent crash in step 1 freezes all downstream. **Collectors must exit cleanly even when source tables are dirty** — visibility beats hidden counts every time.