# Sep 1 2026 Production Reaction Engine Run — 20:15 Cycle

Pre-run script executed automated fixes and posted escalations before this analysis.

| Alert | Verdict | Action | Outcome |
|-------|---------|--------|---------|
| msv_lookup_throughput=455–506 | Genuinely degraded (~18%) | HUP sent to PID 59035 | Throughput still far below 2,708 target; external Cloudflare throttle suspected |
| personal_signups_hourly=0 | Accurate zero | Already escalated by pre-run | Pipeline empty: 0 enrollments in last 7 days, 0 in-progress, 10 closed_won |
| leads_produced_hour=0 | Accurate zero | Already escalated by pre-run | Cloudflare stalling new lead intake; 2 leads created in last hour |
| leads_with_email_hour=0 | Accurate zero | Already escalated by pre-run | Enrichment pipeline not writing emails; 0 enriched records |
| emails_sent_hour=0–11 | Below target | Already escalated by pre-run | 11/hr vs 100 target; dispatch not converting enrichment hits into sends |
| vera_throughput=0 | No reaction defined | None | Skill gap: vera_throughput missing from reaction map |
| email_engagement_hour=0 | No reaction defined | None | Skill gap: email_engagement_hour missing from reaction map |
| revenue_hour=0 | Accurate zero | Cooldown active | Suppressed duplicate escalation |

## MSV Scraper Failure Patterns

Two distinct failure modes observed in logs:

**Firefox workers** (`msv-scraper-firefox-*.log`):
```
Sandbox: CanCreateUserNamespace() unshare(CLONE_NEWPID): EPERM
TimeoutError: BrowserType.launch: Timeout 180000ms exceeded
RenderCompositorSWGL failed mapping default framebuffer
```
Root cause: Playwright Firefox cannot create user namespace under systemd sandbox. Workers enter `activating (auto-restart)` loop.

**Standard workers** (`msv-scraper-*.log`):
```
psycopg2.OperationalError: SSL connection has been closed unexpectedly
```
Root cause: intermittent SSL drop to Postgres. Worker attempts relaunch but connection may remain unstable.

## leads_db Schema Reality

`leads_db` contains only `test_emails` and `test_people` tables. Real oliabo lead data lives elsewhere (likely `ecosystem_central` or `people_unified`). The pre-run script queries succeed against the correct database; ad-hoc `psql` queries against `leads_db` will fail with "relation does not exist."

## Reaction Engine State

- Outbox dedup + 2-hour cooldown working correctly.
- All escalations for this cycle already queued by pre-run script (priority 1).
- 8 metrics × 3 duplicate rows each = 24 unresolved alert rows in `production_alerts`.
- No duplicate outbox writes needed from this analysis pass.
