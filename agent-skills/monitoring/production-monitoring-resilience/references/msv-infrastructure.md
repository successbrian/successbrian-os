# MSV Scraper — Real Infrastructure Reference

## DB Schema (Aug 2026)

| Table | Owner | Database | Notes |
|---|---|---|---|
| `public.msv_queue` | gamma_fleet | people_unified | Task queue — workers claim here |
| `public.msv_results` | gamma_fleet | people_unified | Write destination — scrapers INSERT here |

**Critical:** `memory_writer` role cannot SELECT from `msv_results` or `msv_queue` (owned by gamma_fleet). To query:
```bash
sudo -u postgres psql -d people_unified -c "SELECT count(*) FROM public.msv_results"
```

## Process Architecture

**Running user:** `successbrian` (uid=1000, gid=1000)
**DB DSN:** `host=127.0.0.1 dbname=people_unified user=successbrian`
**Auth:** TCP/IP with `trust` (pg_hba.conf: `host all all 127.0.0.1/32 trust`)

| Variant | File | Count | Proxy |
|---|---|---|---|
| Chromium | `msv_scraper.py` | 12 workers | SOCKS5 to 100.118.196.66 |
| Firefox | `msv_scraper_firefox.py` | 12 workers | HOME=/root workaround |

## Known Failure Modes

### Peer Auth Failure (UNIX socket)
Error: `FATAL: Peer authentication failed for user "successbrian"` via `host=/var/run/postgresql`

Fix:
```bash
sed -i 's|host=/var/run/postgresql|host=127.0.0.1|g' \
  /home/people_enricher/scrapers/msv/msv_scraper.py \
  /home/people_enricher/scrapers/msv/msv_scraper_firefox.py
```

### Firefox HOME Error
Error: `Firefox is unable to launch if the $HOME folder isn't owned by the current user`

Fix in `msv_scraper_firefox.py` at line ~20:
```python
import os
os.environ["HOME"] = "/root"
```

## Verification Commands

```bash
# Count running workers (expect 24+)
ps aux | grep -cE 'msv_scraper\.py'

# DB connections as successbrian
sudo -u postgres psql -d people_unified -c \
  "SELECT count(*) FROM pg_stat_activity WHERE usename='successbrian'"

# msv_results writes in last 4 hours
sudo -u postgres psql -d people_unified -c \
  "SELECT count(*) FILTER (WHERE scrape_date > now() - interval '4 hours') FROM public.msv_results"

# Last successful scrape
sudo -u postgres psql -d people_unified -c \
  "SELECT max(scrape_date) FROM public.msv_results"
```

## Log Files
- `/home/people_enricher/logs/msv-scraper-<id>.log` — chromium variant
- `/home/people_enricher/logs/msv-scraper-firefox-<id>.log` — firefox variant
- Stdout may redirect to socket if nohup redirect is missed — always include `> /path/to/log 2>&1`
