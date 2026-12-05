# Fresno vs Edina Holehe Architecture Divergence — Jul 19, 2026

## The Discovery

Two parallel holehe/social enrichment pipelines exist for different Oliabo lead sources:

| Aspect | **Edina (holehe-social-finder.service)** | **Fresno (fresno-holehe-run-10.py)** |
|--------|------------------------------------------|--------------------------------------|
| **Architecture** | Systemd daemon, 4 workers, continuous | Cron job (manual), 10 emails/run, sequential |
| **Batch Size** | 10 emails per worker | 10 emails total per cron hit |
| **Enrichment Depth** | Deep-dive: SearXNG lookups for LinkedIn/IG/Twitter handles | Holehe only — no social profile discovery |
| **Concurrency** | 40 emails in flight (4 workers × 10) | 10 emails per run |
| **Queue Backlog** | 40 unprocessed emails | **176,272 unprocessed emails** (mostly ISP: Yahoo, Hotmail, AOL, Outlook) |
| **Deployment** | `systemctl start holehe-social-finder.service` | Manual: `python3 fresno-holehe-run-10.py` |

## Current State (Jul 19, 2026)

```sql
-- Fresno: oliabo_fresno pipeline, city='Fresno'
SELECT e.holehe_status, COUNT(*) 
FROM people.emails e
JOIN people.pipelines p ON p.person_id = e.person_id
WHERE p.pipeline = 'oliabo_fresno' AND p.city = 'Fresno'
GROUP BY e.holehe_status;

-- Result:
-- NULL (unprocessed):  154,497
-- valid:               129
-- invalid:             0

-- Edina: oliabo_edina pipeline, city='Edina'
SELECT e.holehe_status, COUNT(*) 
FROM people.emails e
JOIN people.pipelines p ON p.person_id = e.person_id
WHERE p.pipeline = 'oliabo_edina' AND p.city = 'Edina'
GROUP BY e.holehe_status;

-- Result:
-- NULL (unprocessed):  40
-- valid:               0
```

**No holehe daemons running on either machine** — confirmed via `ps aux | grep -E "(holehe|fresno|edina)"` and `systemctl list-units --all | grep -iE "(holehe|edina|fresno|social|people)"`.

## Root Cause

The Fresno script (`/home/successbrian/.hermes/profiles/oliabo-lead/scripts/fresno-holehe-run-10.py`) was designed as a **manual cron helper**, not a daemon:
- Processes 10 emails per invocation
- Sequential (no worker pool)
- No cursor persistence (re-scans from start each run)
- No SearXNG deep-dive for social handles
- No systemd service registration

The Edina daemon (`/home/unified_people_pipeline/scripts/holehe/holehe_social_finder.py`) is the **production architecture**:
- 4 concurrent workers
- Batch 10 per worker
- Continuous loop with 1s sleep
- SearXNG lookups for LinkedIn/IG/Twitter when holehe finds social registrations
- Systemd service (`holehe-social-finder.service`)

## Performance Projection

| Pipeline | Current Rate | 176K Backlog ETA |
|----------|-------------|------------------|
| Fresno (cron, 10/run, hourly) | 240/day | **2 years** |
| Edina daemon (4 workers, ~5/min) | 7,200/day | 25 days |
| **Edina-style on Fresno (4 workers)** | ~7,200/day | **~25 days** |

## Recommended Action

**Deploy Edina-style daemon on Fresno pipeline:**

1. **Copy & adapt** `/home/unified_people_pipeline/scripts/holehe/holehe_social_finder.py` → `fresno_holehe_social_finder.py`
2. **Modify query filter**: `WHERE p.pipeline = 'oliabo_fresno' AND p.city = 'Fresno'`
3. **Register systemd service**: `holehe-social-finder-fresno.service`
4. **Start 4 workers** (or 2 on Alpha + 2 on Zero via modulo split)
5. **Monitor via** `/tmp/fresno_holehe_cursor.txt` and `/tmp/fresno_holehe.log`

## Campaign Goal Clarification (Pending Brian)

The optimal deployment depends on campaign objective:

| Goal | Recommended Approach |
|------|---------------------|
| **A) Cold B2B outreach** — decision-makers, need LinkedIn + email | Deploy Edina-style on Fresno (deep-dive SearXNG for LinkedIn handles) |
| **B) Affiliate/consumer lead gen** — high-intent with social proof (IG/TikTok) | Deploy Edina-style on Fresno (SearXNG for Instagram/TikTok) |
| **C) Real estate deals** — mobile home owners, cash buyers with phone + email | Filter Fresno to only leads from Phase 2 pipeline (tax liens, mobile homes), skip ISP emails |
| **D) Other** | Define first |

**Question for Brian:** Which campaign goal (A/B/C/D) drives the Fresno enrichment priority?

## Files Referenced

| File | Role |
|------|------|
| `/home/unified_people_pipeline/scripts/holehe/holehe_social_finder.py` | Edina daemon (production architecture) |
| `/home/successbrian/.hermes/profiles/oliabo-lead/scripts/fresno-holehe-run-10.py` | Fresno cron script (legacy, manual) |
| `holehe-social-finder.service` | Systemd unit for Edina daemon |

## Related Skills

- `devops/velocity-instrumentation` — `references/bug-fixes-and-completion.md` (this session's integration test completion)
- `prospecting/lead-finding-free-sources` — Free source techniques for lead discovery
- `devops/lyra-auto-healing` — Daemon watchdog pattern (applicable for monitoring holehe daemons)