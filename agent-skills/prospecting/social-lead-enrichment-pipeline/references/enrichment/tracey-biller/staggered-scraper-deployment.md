# That's Them Slow Scraper — Multi-Machine Deployment

## Architecture

That's Them has a **per-IP** rate limit (~6 requests before HTTP 429, cooldown ~1 hour). Since Alpha and Zero have **different public IPs**, they can both run at 1 req/min simultaneously with NO stagger needed.

| Machine | Public IP | Mode | Status |
|---------|-----------|------|--------|
| **Alpha** (K11-Alpha) | Comcast IPv6 | `--immediate`, 1 req/min | Running |
| **Zero** (VPS node-zero) | Hostinger IPv6 | `--immediate`, 1 req/min | Running |

Combined rate: **2 req/min** → ~11,500 leads in ~4 days (not 8).

### Rate Limit Behavior

- **HTTP 429** after ~6 rapid requests from a single IP
- Cooldown: ~1 hour
- Once rate-limited, script sleeps 3600s, then resumes with a fresh lead
- Sustained 1 req/min DOES NOT trigger 429 — the per-minute rate is below threshold
- Different public IPs = independent rate limit counters

> ⚠ **Pitfall (2026-06-27):** Even at 1 req/min, That's Them may return 429 on the very first request if the IP was previously flagged. Alpha hit rate limit on first query at 10:01:52. Wait the full 60-minute cooldown before declaring the scraper broken.

## Deployment

### Zero (VPS)
```bash
ssh root@100.118.196.66
# Copy script from Alpha and patch DB_HOST for Tailscale TCP
scp -o StrictHostKeyChecking=no \
  ~/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py \
  root@100.118.196.66:~/thatsthem_slow_scraper.py
sed -i 's|DB_HOST = "/var/run/postgresql"|DB_HOST = "100.118.53.47"|' ~/thatsthem_slow_scraper.py
nohup python3 ~/thatsthem_slow_scraper.py --immediate >> ~/thatsthem_zero.log 2>&1 &
```

### Alpha
```bash
bash ~/.hermes/profiles/altair/scripts/start_thatsthem_alpha.sh
# Script passes --immediate, no delay
```

## File Locations

| Artifact | Alpha | Zero |
|----------|-------|------|
| Script | `skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py` | `/root/thatsthem_slow_scraper.py` |
| DB host | `/var/run/postgresql` (Unix socket) | `100.118.53.47` (Tailscale TCP) |
| Log | `~/thatsthem_alpha.log` | `~/thatsthem_zero.log` |

## Data Returned per Request

| Data Type | Expected Rate | Source |
|-----------|---------------|--------|
| Email | 5-15% | Person.email from JSON-LD or HTML regex near name |
| Phone | 80%+ | Person.telephone or FAQ "phone number is..." |
| Address | ~30% | Person.address.streetAddress |
| Relatives | 10-20% | Person.knows array |

## Storage

Results written to `people_unified`:
- **Email:** `people.people.primary_email` + `people.emails` (source: `'thatsthem_slow'`)
- **Relatives:** `people.personal_connections(person_id, connected_name, connected_person_id=NULL, source='thatsthem_slow')`
- **Metadata:** `extra_data.thatsthem_scraped` JSON with email_found, phones_found, status

## Volume

- ~11,476 phone-only pending across tracey_biller sources
- Combined 2 req/min = ~2,880/day → ~4 days to drain
- Expected email yield: 570-1,720 new emails (5-15%)

## Watchdogs

Both machines have hourly cron checks that restart the process if dead.

## Pitfalls

- **Different IPs = no stagger needed.** Don't add delays to one machine just because another runs.
- **Syncing fixes:** After scp to Zero, re-patch DB_HOST (it resets on overwrite).
- **That's Them 404 = no public record.** Don't retry. Mark and move on.
- **`personal_connections` schema:** `connected_name` is NOT NULL, `connected_person_id` is nullable FK to `people.people(id)`. Never use `connected_person_id = 0` — always use `connected_name` with `connected_person_id = NULL` when the relative isn't in the DB.
