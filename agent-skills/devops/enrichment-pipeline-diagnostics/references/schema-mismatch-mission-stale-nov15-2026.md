# Schema Mismatch: Mission Spec vs Live Reality (Nov 15 2026)

## Incident
Enrichment-People 30-minute heartbeat mission specified `people_unified.people` as the target table, but the live schema is `public.people_people` in `ecosystem_central` database.

## Stale References Found
- **Wrong table**: `people_unified.people` does NOT exist (actual: `public.people_people`)
- **Missing column**: `address` referenced in mission spec does NOT exist in `people_people` schema
- **Missing queue**: `public.msv_queue` does NOT exist in ecosystem_central
- **Wrong schema prefix**: Mission spec used `people_unified.` prefix (actual table uses `public.`)

## Live Schema (verified Nov 15 2026)
**Table**: `public.people_people` (ecosystem_central DB)
**Columns**: person_id (uuid), organization_id (uuid), first_name (varchar), last_name (varchar), handle_or_nickname (varchar, not null), email (varchar), phone (varchar), is_primary_contact (bool, default true), notes (text), created_at (timestamp, not null), occupation (text)
**No address column exists**

## Root Cause
Enrichment mission specs are written against a schema that may have changed. The `people_unified` database context has different tables than `ecosystem_central.public`. Mission specs are not versioned or validated against live schema.

## Lesson
**ALWAYS run `\d <table_name>` BEFORE executing any enrichment SQL.** Never trust mission spec schema references without live verification. This is a class-level failure pattern — stale mission specs are the norm, not the exception.

## Related
- references/heartbeat-schema-checklist-nov9-2026.md
- references/nov6-schema-correction.md
- references/people-people-schema-nov11-2026.md