# That's Them Slow Scraper — Aug 30, 2026 Operational Follow-up

Follow-up to `thatsthem-slow-scraper-idle-verification.md` (Aug 20) and
`thatsthem-slow-scraper-ops-aug29.md` (Aug 29). Same PID 45385 running
continuously since Aug 29 00:12:31 — but deeper DB diagnostics reveal the
scraper is silently failing at scale.

## Process State

| Field | Value |
|-------|-------|
| PID | 45385 |
| Started | Sat Aug 29 00:12:31 2026 |
| Elapsed at check | ~23h56m |
| Mode | `--immediate` ("Zero mode" label — stale, applies to both nodes now) |
| Sleep cycles logged | 678 (every 60s, no gaps) |
| Actual HTTP requests made in 24h | **0** |
| Errors in log | 0 |
| CPU / MEM | 0.0% / 0.0% (idle between 60s polls) |

**Log file**: `/home/successbrian/thatsthem_alpha.log` (34 KB, mtime within 60s)

The scraper is alive and healthy but has been **100% idle for 24 hours** — it
finds 0 valid pending leads every cycle. This is NOT a crash; it is genuine
pipeline starvation (see Root Causes below).

## DB State (people_unified @ 100.118.53.47)

### Current pending (exact scraper query — with name filter)

```sql
SELECT COUNT(*) FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
  AND p.primary_email IS NULL
  AND p.first_name IS NOT NULL AND p.last_name IS NOT NULL
  AND EXISTS (SELECT 1 FROM people.phones ph WHERE ph.person_id = p.id)
  AND (p.extra_data IS NULL OR p.extra_data::text NOT LIKE '%thatsthem_scraped%');
```

Result: **0** — the scraper is correct to be idle.

### Source-count breakdown (looser query — without name filter)

```sql
SELECT source,
  COUNT(*) AS total,
  COUNT(*) FILTER (WHERE first_name IS NULL OR last_name IS NULL) AS name_missing
FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii', 'tracey_biller:hot_list', 'tracey_biller:nutrition_networkers')
GROUP BY source ORDER BY source;
```

| Source | Total | Name-missing |
|--------|-------|-------------|
| tracey_biller:hawaii | 12,260 | 67 |
| tracey_biller:hot_list | 4,511 | 0 |
| tracey_biller:nutrition_networkers | 2,371 | 0 |

The 67 "pending" leads in `hawaii` (found by the looser query) all have
`first_name IS NULL OR last_name IS NULL`. The scraper's `first_name IS NOT NULL
AND last_name IS NOT NULL` filter correctly excludes them. This is the **name-missing
edge case** — always run BOTH queries when diagnosing zero-pending (see
`thatsthem-slow-scraper-idle-verification.md`).

### Historical yield audit (the real problem)

Of 16,962 records with `thatsthem_scraped` in `extra_data`:

```sql
SELECT extra_data->>'status' AS status, COUNT(*) AS count
FROM people.people p
WHERE p.source IN ('tracey_biller:hawaii','tracey_biller:hot_list','tracey_biller:nutrition_networkers')
  AND p.extra_data IS NOT NULL AND p.extra_data::text LIKE '%thatsthem_scraped%'
GROUP BY extra_data->>'status'
ORDER BY count DESC;
```

| Status | Count |
|--------|-------|
| `new` | 11,619 |
| `(null)` | 2,870 |
| `http_403` | 2,380 |
| `enriched` | 80 |
| `hot` | 8 |
| `error: <urlopen ...>` | 4 |
| `error: ... timed out` | 1 |

**Critically: `email_found = true` count is ZERO across all 16,962.**

| Status | Interpretation |
|--------|---------------|
| `new` (11,619) | **Written by a DIFFERENT pipeline** (Holehe or vera_enrich), NOT this scraper. The scraper only writes `ok`/`not_found`/`rate_limited`/`http_<code>`/`error:...`. Multi-writer JSONB contamination — flat `status` key was overwritten. |
| `http_403` (2,380) | **That's Them is blocking the IP** with 403 Forbidden. The scraper's rate-limit check only catches 429, not 403 — these failures are silently treated as "not found." |
| `(null)` (2,870) | Status field missing — likely from yet another writer or schema mismatch. |
| `enriched`/`hot` (88) | Written by other enrichment pipelines. |

## Root Causes

1. **HTTP 403 site blocking** — That's Them returns 403 Forbidden for 2,380 requests.
   The urllib-based scraper lacks Playwright's `curl_cffi` TLS impersonation and
   cannot pass Cloudflare Turnstile (see `thatsthem-cloudflare-turnstile.md`).
   The scraper's `search_thatsthem()` checks `resp.status == 429` but never `403`.

2. **Multi-writer `extra_data` contamination** — `thatsthem_slow_scraper.py` writes
   `extra_data = COALESCE(extra_data, '{}') || '{rt_json}'::jsonb` with flat
   top-level keys (`status`, `email_found`, etc.). Other pipelines (Holehe,
   vera_enrich) do the same, causing key collisions. The 11,619 records with
   `status = 'new'` were written by vera_enrich overwriting thatsthem's
   `status = 'http_403'` or `status = 'not_found'`.

3. **No upstream replenishment** — All three `tracey_biller:*` sources were seeded
   on **June 12, 2026** (`MIN(created_date) == MAX(created_date)` for all three).
   No upstream cron continuously injects new name-bearing, email-less,
   phone-having leads. The backlog is being consumed faster than replenished.

## Actions for Brian

1. **Add 403 detection** to `thatsthem_slow_scraper.py` `search_thatsthem()` — check
   `resp.status == 403` and treat as rate-limited with longer backoff.
2. **Migrate to Playwright** with `playwright-stealth` for Turnstile bypass
   (see existing `references/thatsthem-cloudflare-turnstile.md`).
3. **Namespace `extra_data` writes** — use
   `jsonb_build_object('thatsthem_slow', rt_data)` instead of flat keys.
4. **Seed or replenish tracey_biller sources** — either re-import with name data
   or add an upstream cron that injects fresh leads.

## Restart Command (if down)

```bash
nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
```

## Zero node

Unreachable from this cron environment (Tailscale MagicDNS does not resolve;
SSH to 100.118.196.66 / `node-zero-a2a` fails with exit 255; hostname `zero`
does not resolve). Could not verify Zero's `thatsthem_scraper` process.
Run from a Tailscale-connected host:
```bash
ssh -i ~/.ssh/altair_nodezero root@srv1485029.tail957751.ts.net \
  "pgrep -af thatsthem; tail -3 /home/successbrian/thatsthem_zero.log"
```