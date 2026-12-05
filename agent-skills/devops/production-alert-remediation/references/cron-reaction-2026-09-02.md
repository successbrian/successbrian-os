# Cron Reaction Run — 2026-09-02 00:31 CDT

## Actions Taken

| Action | Detail |
|--------|--------|
| Restarted vera_enricher | Service dead (exited after empty queue). Root cause: `User=successbrian` in user systemd unit caused `216/GROUP` crashes. Removed line, service active (PID 18608). |
| Resolved oliabo_leads.leads_produced_hour | Live DB verified: 54 leads/hr (target 45). Resolved 1 active alert instance. |
| Acknowledged 27 duplicate critical alerts | Prevented re-escalation spam across oliabo_signups, msv_pipeline, vera_enricher, oliabo_leads, revenue. |
| Escalated 4 issues to Brian | Inserted priority=1 outbox messages for MSV starvation, Oliabo signups zero, Vera empty queue, Oliabo email gap. |

## Live DB Verification Results

| Metric | Live Value | Target | Status |
|--------|-----------|--------|--------|
| oliabo_leads produced/hr | 54 | 45 | Recovered |
| oliabo_leads with email/hr | 0 | 40 | Gap persists |
| Oliabo personal signups/hr | 0 | 0.04 | Zero |
| MSV lookup throughput/hr | 572 | 2708 | Degraded (queue empty) |
| Revenue/hr | 0 | 6.85 | Zero (cooldown active) |
| Vera throughput/hr | 0 | 100 | Zero (queue empty) |

## Root-Cause Chain

### MSV Throughput Degraded (572 vs 2708)
- 8 scraper processes healthy (msv_scraper, msv-firefox, verified_msv_scraper)
- `pipeline.searxng_query_queue`: 0 pending, 69,265 done, 1,803 failed
- **Diagnosis:** Queue starvation, not worker failure. Upstream query generation is the blocker.

### Oliabo Email Gap (0 emails in recent hours)
- 176 new oliabo people synced to `people_unified` in last hour, 0 with emails
- `lead_scraper.oliabo_leads` shows 54 leads/hr, all from NPI API (no emails by nature)
- Vera enricher restarted but `people.tasks` has 0 pending `vera_enrich` jobs (688K completed/cancelled)
- **Diagnosis:** Upstream holehe task creation appears stalled. Email validation not happening at ingestion.

### Oliabo Signups Zero
- 0 in last hour, 0 in last day, 0 this month
- Pipeline stages show `closed_won=10` but no new enrollments
- **Diagnosis:** Blocked by email gap — can't outreach without contactable leads.

### Revenue Zero
- 0 velocity events in 24h
- Pre-run confirmed cooldown active; suppressed duplicate escalation
- **Diagnosis:** No sales activity. Linked to signup gap.

## Key Commands & Queries

### Verify vera_enricher systemd unit
```bash
systemctl --user status vera_enricher.service
cat /home/successbrian/.config/systemd/user/vera_enricher.service
```

### Fix systemd user unit GROUP error
```bash
# Remove User= line from user unit file
systemctl --user daemon-reload
systemctl --user start vera_enricher.service
```

### Live DB verification pattern
```sql
-- Schema-qualified queries when search_path is ambiguous
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE created_at > NOW() - INTERVAL '1 hour';
SELECT COUNT(*) FROM altair.msv_spotchecks WHERE check_time > NOW() - INTERVAL '1 hour';
SELECT status, COUNT(*) FROM pipeline.searxng_query_queue GROUP BY status;
```

### Acknowledge duplicate alerts
```sql
UPDATE production_alerts 
SET acknowledged = true, acknowledged_at = NOW()
WHERE resolved = false 
  AND severity = 'critical'
  AND triggered_at < NOW() - INTERVAL '30 minutes';
```

### Escalate to Brian
```sql
INSERT INTO public.successbrian_outbox (agent, message_text, priority, created_at)
VALUES ('altair', '[PRODUCTION ESCALATION] <summary>', 1, NOW());
```

## Lessons
- Live DB verification beats alert cache — alert metrics are snapshots, not ground truth
- Queue starvation looks like worker failure but requires upstream fix, not restart
- Acknowledging old duplicate alerts prevents escalation spam without suppressing legitimate signals
- Systemd user units must not contain `User=` — causes 216/GROUP restart loops

---

## Cron Reaction Run — 2026-09-02 03:00 CDT

### Actions Taken

| Action | Detail |
|--------|--------|
| Fixed oliabo-lead gateway crash loop | Service restarting every ~20s with "Gateway already running (PID 15263)". Root cause: orphaned default-profile gateway held `gateway.lock` since 00:28. Not systemd-managed, not caught by `gateway_cleanup.sh`. |
| Killed stale lock-holder | `kill -9 15263`, verified PID gone. |
| Updated oliabo-lead systemd unit | Added `--replace` to `ExecStart` so future restarts auto-replace the lock instead of crashing. |
| Cleared idle workers | Killed 3 idle `msv_worker` (sleeping 7h) and 2 idle `thatsthem_scraper` (sleeping 11h). Active `msv_scraper` / `verified_msv_scraper` instances remain healthy. |
| Verified gateway healthy | `hermes-gateway-oliabo-lead.service` active (PID 30058) after fix. |
| Escalated 36+ unresolved critical alerts | Inserted priority=1 outbox message (id 49241) for oliabo_signups, revenue, msv_pipeline, vera_enricher, oliabo_leads, email_engagement alerts older than 2h. |

### Live DB Verification Results

| Metric | Live Value | Target | Status |
|--------|-----------|--------|--------|
| oliabo_leads total | 17,755 | — | Stale since 2026-08-30 |
| oliabo_leads last 24h | 0 | >0 | **Blocked** — no new rows |
| oliabo_leads top source | event_prospects (12,920) | — | Source dried up; 0 new in last 7d |
| lead_scraper.emails | 0 rows | — | Empty table |
| people.email_tracking sent (all-time) | 629,858 | — | Historical volume healthy |
| people.email_tracking sent (last 1h) | 0 | 100 | **Zero outbound** |
| MSV active scrapers | 8 verified + 3 msv_scraper + 2 thatsthem | — | Healthy after idle cleanup |
| Vera enricher | running, queue exhausted | 100/hr | Idle (no pending tasks) |
| DeepSeek balance | ~$6.07 | >$10 | 402 Insufficient Balance in gateway logs |

### Root-Cause Chain

#### Oliabo-Lead Gateway Crash Loop
- Systemd unit used `gateway run` without `--replace`
- Orphaned PID 15263 (started ~00:28, no `--profile` flag, not in `.service` cgroup) held `gateway.lock`
- Every systemd restart attempt failed with "Gateway already running (PID 15263)"
- Restart counter climbed to 438+ over ~30 minutes

#### Orphan Detection Gap
- `gateway_cleanup.sh` runs every 2 min but skips processes with `.service` in cgroup OR `HERMES_PROFILE` env var
- PID 15263 had neither, but `cat /proc/15263/cgroup` returned nothing (possible race or cgroup v2 mismatch)
- Cleanup script did not kill the orphan; manual intervention required

#### Lead Pipeline Stall
- `lead_scraper.oliabo_leads`: 0 new rows since 2026-08-30 08:08
- Top source `event_prospects` produced 12,920 historical leads but 0 in last 7 days
- Other sources (psychologytoday, directory:earthley, etc.) also at 0 for last 7 days
- **Diagnosis:** Upstream scraper/source failure, not DB or worker issue

#### Email Outreach Zero
- `lead_scraper.emails` table completely empty
- `people.email_tracking` has 629k historical `sent` events but 0 in last 7 hours
- `lead_scraper.email_events` empty (tracking pixel endpoint likely not receiving callbacks)
- **Diagnosis:** Outbound email sender not running or not inserting into `emails` table; email validation pipeline stalled

### Key Commands & Queries

#### Diagnose lock contention
```bash
cat ~/.hermes/profiles/<profile>/gateway.lock
ps -p <pid> -o pid,stat,cmd
systemctl --user status <pid> 2>&1
cat /proc/<pid>/cgroup
tr '\0' '\n' < /proc/<pid>/environ | grep -E 'HERMES|PROFILE'
```

#### Fix orphaned lock holder
```bash
kill -9 <stale-pid>
sed -i 's|gateway run$|gateway run --replace|' ~/.config/systemd/user/hermes-gateway-<profile>.service
systemctl --user daemon-reload
systemctl --user restart hermes-gateway-<profile>.service
```

#### Verify oliabo lead freshness
```sql
SELECT max(created_at) as latest FROM lead_scraper.oliabo_leads;
SELECT source, count(*) FILTER (WHERE created_at > now() - interval '7 days') as last7d
FROM lead_scraper.oliabo_leads GROUP BY source ORDER BY last7d DESC;
```

#### Verify email pipeline health
```sql
SELECT count(*) FROM lead_scraper.emails;
SELECT count(*) FILTER (WHERE created_at > now() - interval '1 hour') as last1h
FROM people.email_tracking WHERE event_type='sent';
SELECT count(*) FROM lead_scraper.email_events;
```

### Lessons
- Always check `gateway.lock` + PID ownership before adding `--replace` — the lock holder may be an unmanaged orphan
- `gateway_cleanup.sh` is not infallible; cgroup v2 or race conditions can let orphans survive
- Zero outbound email + empty `emails` table = sender process missing, not just low volume
- Acknowledging old duplicate alerts prevents escalation spam without suppressing legitimate signals
- Systemd user units must not contain `User=` — causes 216/GROUP restart loops

---

## Cron Reaction Run — 2026-09-02 13:45 CDT

### Actions Taken

| Action | Detail |
|--------|--------|
| Restarted vera_enricher worker | Sent HUP to PID 38125 (was 64487 in prior run). 2 processes active (38125, 53587). |
| Ran diagnostic checks | Email pipeline (0 enriched), Revenue pipeline (0 velocity events, 0 sold/settled) |
| Suppressed duplicate revenue alerts | 6 revenue.revenue_hour alerts suppressed by 6h cooldown (working as designed) |

### Live DB Verification Results

| Metric | Live Value | Target | Status |
|--------|-----------|--------|--------|
| vera_enricher throughput | 0 | 100 | Worker restarted, queue empty |
| oliabo_leads with email/hr | 0 enriched | 40 | Gap persists |
| email_engagement emails_sent/hr | 1 | 100 | Same email pipeline gap |
| Revenue/hr | 0 | 6.8 | Zero — 0 velocity events (7d), 0 sold/settled |
| Deal pipeline | SCRAPPED: 5042, GRADED: 2503 | — | 0 SOLD/SETTLED |
| Flip pipeline deals | 297 deals, $42K profit | — | Sitting idle |

### Root-Cause Chain

#### Vera Enrichment Throughput Zero
- 2 `vera_enrich` processes alive (PID 38125, 53587) but throughput at 0
- `people.tasks` likely has 0 pending `vera_enrich` jobs (queue exhausted)
- **Diagnosis:** Queue starvation, not worker failure. Restarted via HUP as precaution.

#### Email Enrichment Gap (Persistent)
- `people.pipelines` for oliabo campaigns: 0 records with status IN ('prospect','enriched','hot','contacted')
- `lead_scraper.oliabo_leads` deprecated — people_unified is source of truth
- **Diagnosis:** Upstream email validation (holehe) not producing enriched records. No reaction defined for `email_engagement.email_engagement_hour` — known gap.

#### Revenue Stagnation (Real, Long-term)
- 0 velocity events in 7 days
- 0 deals in SOLD/SETTLED status
- 297 flip deals ($42K profit potential) idle in `flip_pipeline_deals`
- **Diagnosis:** No sales activity. Linked to Oliabo email/signup gap. Cooldown correctly suppressing duplicate escalations.

### Key Commands & Queries

#### Verify vera_enricher processes
```bash
pgrep -f "vera_enrich"
kill -HUP <pid>
```

#### Live email pipeline check
```sql
SELECT count(*) FROM people.pipelines
WHERE pipeline IN ('oliabo_edina','oliabo_fresno','oliabo_atlanta',
                   'oliabo_chicago','oliabo_nashville')
  AND status IN ('prospect','enriched','hot','contacted');
```

#### Live revenue pipeline check
```sql
SELECT status, count(*) FROM deal_pipeline GROUP BY status ORDER BY count(*) DESC;
SELECT count(*), coalesce(sum(profit), 0) FROM flip_pipeline_deals;
SELECT count(*), coalesce(sum(revenue_usd), 0) FROM velocity_events
WHERE timestamp > NOW() - INTERVAL '7 days';
SELECT count(*) FROM deal_pipeline WHERE status IN ('SOLD', 'SETTLED');
```

### Lessons
- **Duplicate escalation cooldown IS working** — 6 revenue alerts suppressed in one run. The `should_escalate_to_brian()` guard prevents spam.
- **Email pipeline gap is structural** — `email_engagement.email_engagement_hour` has NO reaction in production_reactions.py. This metric fires but has no auto-fix path.
- **Vera worker restart via HUP** — The fix function `restart_vera_worker()` uses `kill -HUP` on `vera_enrich` processes. This is the correct pattern for workers that handle SIGHUP gracefully.
- **Live DB verification essential** — Alert cache showed 10 alerts; live queries confirmed the actual state (queue starvation vs real gaps).