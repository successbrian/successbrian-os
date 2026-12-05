# MSV Scraper Fleet — Restart Procedure

## Problem
`production_reactions.py` `restart_msv_lookup()` sends SIGHUP to scraper PIDs, but the MSV scraper fleet does not reload on HUP. Throughput remains low despite "restart."

## Known Failure Modes (Aug 2026)

### 1. Peer Auth Failure — UNIX Socket DSN
MSV scrapers fail with:
```
psycopg2.OperationalError: FATAL: Peer authentication failed for user "successbrian"
```
**Root cause:** DSN uses `host=/var/run/postgresql` (UNIX socket). Peer auth can fail even when OS user=DB user, with PG reporting "authenticated user name (root) do not match" despite the process running as successbrian uid=1000.

**Fix — change DSN to TCP:**
```bash
sed -i 's|host=/var/run/postgresql|host=127.0.0.1|g' \
  /home/people_enricher/scrapers/msv/msv_scraper.py \
  /home/people_enricher/scrapers/msv/msv_scraper_firefox.py
```
pg_hba.conf has `host all all 127.0.0.1/32 trust`, so TCP always succeeds.

### 2. Firefox HOME Error
Firefox variant fails with:
```
Firefox is unable to launch if the $HOME folder isn't owned by the current user.
```
**Fix — set HOME=/root at module top (before any playwright imports):**
```python
import os
os.environ["HOME"] = "/root"
```

### 3. Zero Throughput Despite Connected Workers
Workers appear in `ps aux` and hold DB connections, but `msv_results` shows 0 new writes since June 2026. This is a Cloudflare/WAF blocking issue, not a DB auth issue. No automated fix — needs Cloudflare bypass review.

## Correct Restart Procedure

**Step 1 — Kill all stale workers:**
```bash
pkill -9 -f "msv_scraper.py" 2>/dev/null
pkill -9 -f "msv_scraper_firefox.py" 2>/dev/null
pkill -9 -f "verified_msv_scraper.py" 2>/dev/null
pkill -9 -f "thatsthem_scraper.py" 2>/dev/null
sleep 3
```

**Step 2 — Verify DSN fix is in place:**
```bash
grep "DB_DSN = " /home/people_enricher/scrapers/msv/msv_scraper.py
# expect: DB_DSN = "host=127.0.0.1 dbname=people_unified user=successbrian"
```

**Step 3 — Start base + Firefox variants (nohup, not direct script):**
```bash
bash /home/people_enricher/start_msv_workers.sh
```
This spawns 12× `msv_scraper.py` (ids 1-12) + 12× `msv_scraper_firefox.py` (ids 1-12).

**Step 4 — Start verified_msv + thatsthem variants (NOT in start_msv_workers.sh):**
```bash
cd /home/people_enricher/scrapers/msv
for i in {1..8}; do
  nohup python3 verified_msv_scraper.py --id $i \
    > /home/people_enricher/logs/verified_msv-$i.log 2>&1 &
  sleep 1
done
for i in {1..2}; do
  nohup python3 thatsthem_scraper.py --id=$i \
    > /home/people_enricher/logs/thatsthem-$i.log 2>&1 &
  sleep 1
done
```

**Do NOT run `start_msv_all.sh` directly** — foreground execution times out in Hermes cron context. Use nohup + background.

**Step 5 — Verify all variants are running:**
```bash
ps aux | grep -v grep | grep -E '(msv_scraper|verified_msv|thatsthem)' | awk '{print $2, $11, $12, $13, $14}' | sort
# Expect: 34+ processes across 4 variants
```

## Verification
```bash
# Count running workers (expect 34+ across 4 variants)
ps aux | grep -v grep | grep -E '(msv_scraper|verified_msv|thatsthem)' | wc -l

# Verify all 4 variants present
ps aux | grep -v grep | grep -oE 'msv_scraper[^ ]*\.py|verified_msv_scraper\.py|thatsthem_scraper\.py' | sort | uniq -c

# DB connections as successbrian
sudo -u postgres psql -d people_unified -c \
  "SELECT count(*) FROM pg_stat_activity WHERE usename='successbrian'"

# Check msv_results for new writes (after 5 min)
sudo -u postgres psql -d people_unified -c \
  "SELECT count(*) FILTER (WHERE scrape_date > now() - interval '5 minutes') FROM public.msv_results"
```

## Variant Inventory (Aug 2026)
| Script | Count | IDs | Starter Script |
|--------|-------|-----|----------------|
| `msv_scraper.py` | 12 | 1-12 | `start_msv_workers.sh` |
| `msv_scraper_firefox.py` | 12 | 1-12 | `start_msv_workers.sh` |
| `verified_msv_scraper.py` | 8 | 1-8 | manual nohup |
| `thatsthem_scraper.py` | 2 | 1-2 | manual nohup |

**Note:** `start_msv_workers.sh` only covers msv_scraper + Firefox. verified_msv and thatsthem must be started separately.

## Pitfalls
- Multiple variants: `msv_scraper.py`, `verified_msv_scraper.py`, `msv_scraper_firefox.py`, `thatsthem_scraper.py` can coexist
- `start_msv_workers.sh` only spawns 2 of 4 variants — always manually add verified_msv + thatsthem
- `start_msv_workers.sh` times out in Hermes cron — use background=true with the script itself, not foreground nohup loops
- `ps aux` showing a running process is NOT proof of throughput — always verify msv_results writes
- Workers can hold DB connections and appear alive while producing zero throughput
