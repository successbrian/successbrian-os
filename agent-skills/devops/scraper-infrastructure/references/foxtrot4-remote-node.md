# Foxtrot4 Remote Node

Tailscale name: `foxtrot4` (100.74.113.109)
User: `foxtrot4` / password: `foxtrot4`
OS: Ubuntu 24.04, 31 GB RAM, 54 GB disk (4.5 GB free)
Role: Dedicated scraper node (MSV, Tracey, obituary pipelines)

## Running Processes (Jun 2026)

- `msv_retry_scraper.py` — 4 Playwright workers, continuous MSV enrichment
- `platform-scheduler.py` — Orchestrator daemon running 16 pipeline jobs on schedule

## Database Connectivity

All scripts connect to K11-Alpha's PostgreSQL at `100.118.53.47:5432` (Tailscale IP).

**Required on K11:**
- PostgreSQL listening on `100.118.53.47` — set `listen_addresses` in `postgresql.conf` and restart
- pg_hba trust for Foxtrot4: `host people_unified successbrian 100.74.113.109/32 trust`

**Connection method:** psycopg2 via TCP (no psql binary on Foxtrot4)

## Scripts Rewired (Jun 15, 2026)

From `ecosystem_central` → `people_unified`:
- `gemma_scorer.py`, `msv_scraper.py`, `msv_test_runner.py`
- `tracey_holehe_batch.py`, `tracey_msv_batch.py` (+ chromium, firefox variants)
- `dossier_processor.py`
- `forum-intent-monitor.py`, `email-shared-resolver.py`, `email-quality-checker.py`, `email-send-scheduler.py`
- `msv_retry_scraper.py` (was already on people_unified)

## Task Reporting Wired

- `msv_retry_scraper.py` — reports total/found/escaped per run via `task_reporter.py`
- `platform-scheduler.py` — reports all 16 pipeline jobs via `run_task()` wrapper

## Task Reporter File

Located at `/home/foxtrot4/task_reporter.py`. Uses psycopg2 (not psql subprocess) since psql is not installed on Foxtrot4.

## Files

All scripts: `/home/foxtrot4/`
MSV scraper: `/home/foxtrot4/msv-scraper/`
Scraping platform: `/home/foxtrot4/scraping-platform/`
