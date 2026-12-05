# Foxtrot4 Remote Machine Setup

Foxtrot4 is a Tailscale-connected Linux machine (`100.74.113.109`) running scrapers and MSV enrichment. No Hermes agents — pure Python scripts connecting to K11's PostgreSQL via Tailscale.

## Access

```bash
sshpass -p 'foxtrot4' ssh foxtrot4@foxtrot4
```
Password: `foxtrot4` (same for user and hostname)

## Hardware

- 31 GB RAM (29 GB available)
- Intel HD Graphics 630 (no GPU acceleration — CPU-only inference)
- 54 GB disk (79% full after cleanup, 11 GB free)
- Ubuntu 24.04, same kernel as K11

## Running Services

- **msv_retry_scraper.py** — MSV enrichment, 4 Playwright workers, 24/7
- **platform-scheduler.py** — 16 pipeline jobs on schedule (obituaries, guestbooks, enrichment)
- **Ollama** — serving Gemma 4 12B for CPU inference (cold start, ~5-8 tok/s)

## Disk Space Audit Pattern

```
sudo du -sh /home/user/* | sort -rh     # Top-level user dirs
sudo du -sh /home/user/.* | sort -rh    # Hidden dirs (.cache, .ollama)
find /home/user -type f -size +50M      # Large files
du -sh /tmp                              # Temp directory
```

### Common Space Hogs

| What | Size (typical) | Can Remove? |
|------|---------------|-------------|
| `.ollama/models/blobs/` | 2.1+ GB | Only if not using for inference |
| `.cache/ms-playwright/` | 931 MB | Keep — needed by scrapers |
| `.local/lib/.../playwright/driver/node` | 118-236 MB | Keep — needed by scrapers |
| `/tmp/playwright_firefoxdev_profile-*` | 778+ MB | Stale — safe to delete |
| `/tmp/*.deb` | 125+ MB | Already installed — safe to delete |

## PostgreSQL Tailscale Connection

### On K11 (PostgreSQL server)

1. Add Tailscale IP to `listen_addresses`:
   ```
   listen_addresses = 'localhost,100.118.53.47'
   ```
2. Add trust entry in `pg_hba.conf`:
   ```
   host people_unified successbrian <remote-ip>/32 trust
   ```
3. Restart:
   ```bash
   sudo systemctl restart postgresql
   ```
4. Verify listening:
   ```bash
   sudo ss -tlnp | grep 5432
   # Should show both 127.0.0.1:5432 AND 100.118.53.47:5432
   ```

### On Foxtrot4 (remote client)

Install psql:
```bash
sudo apt-get install -y postgresql-client
```

Test connection:
```bash
psql -h 100.118.53.47 -U successbrian -d people_unified -c "SELECT 1"
```

## Task Reporter (psycopg2 Version)

Foxtrot4 does NOT have `psql` by default. The `task_reporter.py` on this machine uses `psycopg2` instead of `subprocess.run(["psql", ...])`.

File at: `/home/foxtrot4/task_reporter.py`

```python
import psycopg2
DB_HOST = "100.118.53.47"
DB_NAME = "people_unified"

def report(agent_name, task_type, status="complete", items_found=0, ...):
    conn = psycopg2.connect(host=DB_HOST, user="successbrian", dbname=DB_NAME)
    cur = conn.cursor()
    cur.execute("INSERT INTO public.scrape_logs (...) VALUES (...)")
    cur.execute("INSERT INTO ops.task_reports (...) VALUES (...)")
    conn.commit()
```

Deploy: `scp task_reporter.py foxtrot4@foxtrot4:~/` then test.

## Scripts Rewired (ecosystem_central → people_unified)

All 11 scripts in `/home/foxtrot4/` were bulk-rewired:
```bash
for f in gemma_scorer.py msv_scraper.py msv_test_runner.py \
         tracey_holehe_batch.py tracey_msv_batch.py \
         tracey_msv_batch_chromium.py tracey_msv_batch_firefox.py; do
  sed -i 's/ecosystem_central/people_unified/g' /home/foxtrot4/$f
done
```

Plus scraping-platform pipeline scripts:
- forum-intent-monitor.py
- email-shared-resolver.py (+ host/user fix)
- email-quality-checker.py (+ host/user fix)
- email-send-scheduler.py

And `dossier_processor.py` (dict-style config).

## Wired for Task Reporting

| Script | Integration Point |
|--------|------------------|
| `msv_retry_scraper.py` | After main loop summary — reports total/found/escaped |
| `platform-scheduler.py` | Inside `run_task()` — every pipeline job auto-reports |
