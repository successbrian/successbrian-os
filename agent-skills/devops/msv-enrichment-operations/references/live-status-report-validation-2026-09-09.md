# Live MSV Status Validation — 2026-09-09

Validated workflow for answering "how is MSV scraping right now?"

## Canonical output checks

Database timezone was `America/Chicago`. A single indexed query over the newest 24-hour `msv_date` range returned:

- 122 successful person writes in 5 minutes
- 351 in 15 minutes
- 614 in 30 minutes
- 1,289 in 60 minutes
- 15,533 so far that CDT day
- latest successful write only seconds old

Minute buckets were bursty: many minutes had 1–6 writes, followed by roughly 90–110 writes every five minutes. Therefore, use 15/30/60-minute windows for the verdict and minute buckets only to explain collector cadence.

## Service-state validation

`systemctl` displayed the feeder and collector as `activating/start`, but deeper inspection showed healthy operation:

- each had a live MainPID
- `Result=success`
- `NRestarts=0`
- feeder logs showed successful two-hour cycles and cleanup
- collector logs showed 100 processed / 0 failed every five minutes
- 31 scraper/worker units were active
- no fresh warning/error entries appeared after the latest restart window

Do not declare a oneshot feeder/collector unhealthy from `ActiveState=activating` alone. Inspect MainPID, Result, NRestarts, logs, and—most importantly—the `msv_date` output delta.

## Reporting rule

For a live status answer, report:

1. successful writes in the last hour
2. successful writes so far today
3. last-write freshness
4. active worker/service count
5. one concise caveat only if material

Never lead with pending-task backlog: MSV backlog is self-growing by design and is not the throughput metric.