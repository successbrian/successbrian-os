# Infra Grader — Scheduling, Path, and "0 items" Interpretation

Verified Aug 13, 2026 (altair session running the 6-hourly `grade_infra_local.py` cron).

## Where the grader actually lives

The grader invoked by the recurring infra-grading cron is:

```
/home/successbrian/.hermes/profiles/dealsdesk/scripts/grade_infra_local.py
```

NOT `/home/dealsdesk/scripts/`. This differs from the older
"Infrastructure-Driven Sourcing Pipeline" note that implied scripts live under
`/home/dealsdesk/scripts/`. Always `ls` the real path before assuming.

## Scheduling mechanism

The infra jobs are NOT in the Linux `crontab -l`. They are scheduled by the
Hermes dealsdesk profile's own cron store:

```
/home/successbrian/.hermes/profiles/dealsdesk/cron/jobs.json   (schedule source)
/home/successbrian/.hermes/profiles/dealsdesk/cron/executions.db
```

ticked every 30 min by the Linux crontab entry:

```
*/30 * * * * HERMES_PROFILE=dealsdesk /bin/bash \
  /home/successbrian/.hermes/profiles/dealsdesk/scripts/scheduler_watchdog.sh
```

So "is job X running?" is answered by inspecting `jobs.json` / `executions.db`,
not `crontab -l`.

## What the grader grades (and why "0 items" is normal)

`grade_infra_local.py` selects ONLY:

```sql
SELECT gq.id, gq.listing_id, ml.title, ml.price
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE gq.status = 'pending'
  AND ml.scraped_via IN ('infra_sourcing', 'manual_infra_sourcing')
ORDER BY ml.price DESC NULLS LAST
LIMIT 50;
```

It prints `Graded 0 items` when this query returns zero rows — i.e. there is no
pending infra-sourced backlog. That is the **healthy idle** state, not a bug.

## Idle vs broken — diagnostic

```sql
-- status breakdown for infra-sourced queue rows
SELECT ml.scraped_via, gq.status, COUNT(*)
FROM grading_queue gq
JOIN marketplace_listings ml ON gq.listing_id = ml.id
WHERE ml.scraped_via IN ('infra_sourcing','manual_infra_sourcing')
GROUP BY 1,2;
```

- `pending` = 0 → grader has nothing to do. Do not "fix" the grader.
- Investigate the **sourcing** side instead:

```sql
-- last time the sourcing engine produced a candidate
SELECT MAX(created_at), COUNT(*) FILTER (WHERE created_at::date = CURRENT_DATE)
FROM marketplace_listings
WHERE scraped_via IN ('infra_sourcing','manual_infra_sourcing');
```

A quiet sourcing stretch (last infra listing >24h old) is the real signal —
the grader is only downstream and will correctly report 0 items until new
candidates arrive. Check whether the sourcing engine is still scheduled/running,
not the grader.
