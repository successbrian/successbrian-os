# Fresno Scout Cycle — August 15 Event Prep (Jul 19, 2026)

## Execution Summary
Autonomous cycle executed via file-based script pattern. All queries returned successfully. Reports delivered via A2A `message/send` to orchestrators.

## Verified Metrics

| Metric | Value | Source |
|--------|-------|--------|
| Total Pipeline | 117,598 | `people.pipelines` |
| Email Coverage (CA-only) | 57,027 | `primary_email` (includes phones from NPI) |
| Actual Email Address Count | 55,675 | `primary_email LIKE '%@%'` |
| Wellness/Health/Fitness (CA) | 1,784 | Occupation ILIKE query |
| MLM Consultants (CA) | 8 | Company-specific query |
| Out-of-State Contamination | 428 | Records with state != CA |
| Tagged Prospects (score≥70) | 144 | Lead score threshold |
| Prospects with Phones (score≥70) | 113 | Visible in `primary_email` field |

## Key Observations

### Email vs Phone Data Pattern
NPI-sourced leads (18,177 in pipeline) store phone numbers in the `primary_email` field. Only 4 leads in `lead_scraper.oliabo_leads` have actual verified email addresses. The 57K "email coverage" number is misleading - it includes phone numbers.

### Working Connection Pattern
For cron-mode cycles, use Unix socket with `successbrian` role:
```python
cmd = ['psql', '-U', 'successbrian', '-d', 'people_unified', '-t', '-A', '-c', sql]
```

No password required. TCP connection with `PGPASSWORD` for `memory_writer` failed in this session (authentication issue) but was unnecessary because the autonomous cycle uses A2A `message/send` for reporting instead of direct DB insert.

### Cross-City Conflict
- **Dream Big Fresno** (Aug 15, CA) — Joe Morton (COO) speaking
- **Women's Wellness & Wealth Expo & Retreat** (Aug 15, GA) — Competitor
- Atlanta scout offline — opportunity for cross-promo with travel incentive

## Fresno Metro Territory Coverage
All 6 target cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) have NPI data. Source breakdown shows `npi_fresno_metro` as primary wellness lead source.

## Next Actions
1. Prioritize 123 nutritionists/dietitians (lead_score = 80) for Aug 15 invites
2. Clean contamination: 428 out-of-state records should be tagged or removed
3. Enrich NPI phone numbers with emails via social vetting or manual lookup