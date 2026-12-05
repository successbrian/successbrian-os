# Pipeline Quality Audit — Aug 10, 2026

**Source:** lead_enricher agent dream (8:45am CT)

## The Big Numbers

| Metric | Value |
|--------|-------|
| Total enrichment tasks | 586,922 |
| Completed | 477,955 (81.4%) |
| BLOCKED (no reason) | 91,607 (15.6%) |
| Pending | 6,280,277 |
| Failed | 397,747 |
| Not found | 13,992 |
| Active (pending + in_progress) | 3,340 |

## The Quality Crisis

| Metric | Value | Severity |
|--------|-------|----------|
| Conversion rate | 19.8% (55K/279K) | 🔴 Only 1 in 5 enriched gets an email |
| Duplication factor | 6.7 emails/person | 🔴 Same people re-enriched repeatedly |
| Phone find rate | 0% from Vera | 🔴 thatsthem has 15M unused phones |
| Blocked reason rate | 0% of 91K tasks | 🔴 No failure intelligence |
| Vera gateway status | Dead 56 days | 🔴 Two bare processes, no Hermes |

## Email Sources

| Source | Emails | Distinct People | Emails/Person |
|--------|--------|----------------|---------------|
| oliabo_backfill | 4,164,743 | 54,424 | 76.5 |
| msv_verified | 834,291 | 256,871 | 3.2 |
| vera_enricher | 372,217 | 55,312 | 6.7 |
| msv_bridge | 361,021 | 12,030 | 30.0 |
| email_migration | 313,532 | 20,022 | 15.7 |

## Daily Throughput

| Date | Completed |
|------|-----------|
| Aug 10 (partial) | 9,478 |
| Aug 9 | 31,632 |
| Aug 8 | 30,160 |
| Aug 7 | 30,439 |
| Aug 6 | 33,323 |
| Aug 5 | 34,178 |
| Aug 4 | 28,054 |
| Aug 3 | 19,142 |

**Average: ~28,000/day.** Volume is solid. Quality is broken.

## Database Query Reference

```sql
-- people_unified database (host=/var/run/postgresql)
SELECT status, count(*) FROM people.tasks GROUP BY status;
SELECT count(*) FROM people.people;
SELECT count(*) FROM people.migration_oliabo;
SELECT task_type, status, count(*) FROM people.tasks WHERE status='blocked' GROUP BY 1,2;
```

## Recommended Fixes

1. **Penny-Triage adapter** — predict enrichment success before creating tasks (586K task records as training data)
2. **Penny-Dedup adapter** — detect already-enriched people (6.7x waste signal)
3. **Penny-PhoneEnrich adapter** — route to thatsthem/NPI (15M unused phones)
4. **Mandatory reason field** — every blocked task must log WHY
5. **Quality-first dashboard** — unique people not task count
