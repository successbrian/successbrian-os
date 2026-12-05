# MSV Degraded Status & Email Poisoning (Aug 27, 2026)

## Current State

The `altair.msv_spotchecks` table reports `overall_status = 'degraded'` as of Aug 27, 2026.

**Key finding:** All 8 `verified-msv-scraper` instances report `healthy: true`, but the
`zero_write_metrics` array in the `checks` JSON contains `["new_people", "relatives"]` —
meaning the pipeline is writing emails but creating **zero new persons** and **zero relatives**.

### MSV Spotcheck Query

```sql
-- Database: ecosystem_central (table: altair.msv_spotchecks)
SELECT id, check_time, overall_status, checks
FROM altair.msv_spotchecks
ORDER BY check_time DESC
LIMIT 3;
```

### Latest spotcheck (Aug 27, 20:00 UTC)

```json
{
  "overall": "degraded",
  "timestamp": "2026-08-27T20:00:01.849150",
  "data_metrics": {
    "emails": {"day": 119, "hour": 9, "alert_hours": 23},
    "relatives": {"day": 0, "hour": 0, "alert_hours": 0},
    "new_people": {"day": 0, "hour": 0, "alert_hours": 0}
  },
  "scraper_health": {
    "total": 8,
    "details": {
      "verified-msv-scraper@1": true,
      "verified-msv-scraper@2": true,
      "...": true,
      "verified-msv-scraper@8": true
    },
    "healthy": 8
  },
  "zero_write_metrics": ["new_people", "relatives"]
}
```

## Root Cause: mavity_msv Email Poisoning

`mavity_msv` writes household/breach-dump emails with **NO name-match gate** — it produces
8,556 emails/24h, with 10,329 people having >10 emails each. These are bulk household emails
from breach dumps, not individual person records. Without a name-match gate, the emails are
inserted into the acquisition pipeline but never linked to actual persons, so:

- `people.emails` grows with unvalidated/uncorrelated addresses
- `people.people` (persons table) sees **zero** new inserts
- `people.personal_connections` (relatives) sees **zero** new inserts

This poisons acquisition across:
- `lead-capture-specialist` (false email counts inflate lead quality scores)
- `lead-enricher` (holehe attempts validation on garbage emails, wasting credits)

## Remediation

1. **Add name-match gate** in `mavity_msv` before inserting emails — only write emails where
   a matching person record (by name) exists or can be resolved.
2. **Track actual persons created** (not just emails) as the primary MSV throughput metric.
3. **Rate-limit household/breach-dump sources** to prevent downstream flooding.

## Related

- See GUESS-FABRICATION LEAK detection in enrichment-pipeline-diagnostics SKILL.md —
  similar pattern where `first.last@domain` guesses inflate email counts without real persons.
  mavity_msv has migrated into this role after `altair_guess` was guarded on Aug 19.
- See ZOMBIE SCRAPER detection in enrichment-pipeline-diagnostics SKILL.md —
  the "done != productive" pattern. mavity_msv is the current instance: processes appear
  healthy and produce output, but the output goes to dead-end tables.
