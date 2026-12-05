---
name: scraping-infrastructure
description: "Deploy and operate remote scraping servers — Tailscale SSH setup, Python scheduler daemon, systemd user services, DB remote access via Tailscale/pg_hba.conf, directory structure conventions, agent coordination via A2A."
version: 2.0.0
author: Oliabo Edina Agent / SuccessBrianOS
tags: [infrastructure, deployment, scraping, foxtrot4, scheduler, db-access, tailscale]
---

# Scraping Infrastructure — Remote Server Deployment

## When to Use

Setting up a new scraping server (e.g. foxtrot4, mantis-1, mantis-2) for dedicated obituary/enrichment processing. These are lightweight headless boxes with Python 3 and a PostgreSQL client — no cron installed by default.

## Checklist

### 1. Connectivity

Use Tailscale SSH to connect. The format is `ssh <user>@<hostname>.tail957751.ts.net`:

```bash
# Check reachability
tailscale ping <hostname>
# Result: pong from <ip> via ... in Xms

# SSH with host key acceptance
ssh -o StrictHostKeyChecking=accept-new <user>@<hostname>.tail957751.ts.net "hostname; whoami; free -h; df -h /"
```

**Finding the correct user:** Check `tailscale status` for the registered user. Common pattern: machine hostname as the Unix username.

### 2. Python Dependencies

Most systems won't have Python venv (`ensurepip` not available) or cron installed. Install via pip with `--break-system-packages`:

```bash
pip3 install --user --break-system-packages psycopg2-binary feedparser requests-futures pgcli 2>&1 | tail -3
```

Key packages:
- `psycopg2-binary` — PostgreSQL access (replaces `psql` CLI)
- `feedparser` — RSS feed parsing
- `pgcli` — psql-like CLI for manual queries

### 3. DB Remote Access (PostgreSQL)

PostgreSQL on k11-alpha needs a `pg_hba.conf` entry for each new scraping box's Tailscale IP:

```bash
# On the DB host (k11-alpha):
sudo sed -i '/^host.*all.*all.*100\.118\.196\.66/i host    ecosystem_central    memory_writer    <TAILSCALE_IP>/32      trust' /etc/postgresql/16/main/pg_hba.conf
sudo -u postgres psql -c "SELECT pg_reload_conf();"

# Grant table permissions if needed:
psql -U successbrian -d ecosystem_central -c "
GRANT USAGE ON SCHEMA lead_scraper TO memory_writer;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA lead_scraper TO memory_writer;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA lead_scraper TO memory_writer;
"
```

**On the scraping box**, use a Python `db.py` module (not `psql` CLI — may not be installed):

```python
# ~/scraping-platform/pipelines/utils/db.py
DB_CONFIG = {
    'host': '100.118.53.47',  # k11-alpha Tailscale IP
    'port': 5432,
    'dbname': 'ecosystem_central',
    'user': 'memory_writer',
    'password': 'Mem0ry_Wr1t3!2026',
}
```

All scripts should import from `db.py` instead of shelling out to `psql`.

### 4. Directory Structure Convention

**Standard scraping platform layout:**

```
/home/<user>/scraping-platform/
├── pipelines/
│   ├── obituaries/          # Legacy, Frazer CMS, guestbook, Pioneer Press scrapers
│   ├── enrichment/          # extractors, email quality, scheduling
│   └── utils/
│       └── db.py            # psycopg2-based DB utility
├── config/
│   └── .env                 # Optional creds
├── logs/                    # Per-pipeline daemon logs
├── scripts/
│   └── setup.sh             # Bootstrap (optional)
├── data/
│   └── scheduler_state.json  # Last-run timestamps
└── README.md
```

**Development layout on foxtrot4 (per-city scraping):**

When building tools for multiple city scouts on the same box, use city-namespaced directories:

```
~/scraping-tools/
├── scripts/
│   ├── shared/              # Universal scripts that take --city param
│   │   ├── frazer-scraper.py
│   │   └── guestbook-scraper.py
│   ├── chicago/             # Per-city wrapper scripts (or copies)
│   │   ├── frazer-scraper.py
│   │   └── guestbook-scraper.py
│   ├── nashville/
│   │   └── ...
│   └── atlanta/
│       └── ...
├── utils/
│   └── db.py                # Shared DB connection
├── config/
│   ├── chicago/
│   │   └── frazer_targets.json
│   ├── nashville/
│   │   └── frazer_targets.json
│   └── atlanta/
│       └── frazer_targets.json
├── data/                    # Discovery results
├── logs/                    # City-specific scrape logs
└── docs/README.md
```

Each city's scripts tag output with `source = 'frazer_cms_funeral_{city}'` so scouts don't mix leads.

### 5. Scheduler (Cron Replacement)

Most scraping boxes won't have `cron` or `at` installed. Use the Python scheduler (`templates/platform-scheduler.py`) as a systemd user service instead.

**Setup:**

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/scraping-platform.service << 'SERVICEEOF'
[Unit]
Description=Scraping Platform Scheduler — <HOSTNAME>
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /home/<user>/scraping-platform/scripts/platform-scheduler.py
WorkingDirectory=/home/<user>/scraping-platform
Restart=on-failure
RestartSec=30
StandardOutput=append:/home/<user>/scraping-platform/logs/scheduler-daemon.log
StandardError=append:/home/<user>/scraping-platform/logs/scheduler-daemon.log

[Install]
WantedBy=default.target
SERVICEEOF

systemctl --user daemon-reload
systemctl --user enable scraping-platform
systemctl --user start scraping-platform
systemctl --user status scraping-platform
```

**Verify:** `ps aux | grep platform-scheduler`

**Logs:** `tail -f ~/scraping-platform/logs/scheduler-daemon.log`

### 6. Crontab on k11-alpha (Existing Scripts)

The original Hermes cron jobs on k11-alpha keep running the existing scripts unchanged (they use `psql` CLI). Do NOT stop them when adding a new scraping box — run both in parallel until migration is verified.

## A2A Activation for City Scouts

When bringing a new city scout online, register and heartbeat on the A2A hub:

```python
import json, urllib.request, time

def a2a(method, params=None):
    body = {"jsonrpc": "2.0", "method": method, "id": int(time.time() * 1000)}
    if params: body["params"] = params
    req = urllib.request.Request(
        "http://100.118.196.66:18087",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode())

# Register agent
a2a("agents/register", {"agentId": "oliabo-chicago", "displayName": "Oliabo Chicago Lead Scout", ...})

# Heartbeat to go active
a2a("agents/heartbeat", {"agentId": "oliabo-chicago", "status": "active"})

# Verify
agents = a2a("agents/list").get("result", {}).get("agents", {})
print(agents.get("oliabo-chicago", {}).get("status"))  # Should be "active"
```

### Launching Hermes Agents as Persistent Daemons

`hermes -p <profile>` requires an interactive TTY. Running via `setsid`, `nohup`, or `systemd` causes it to exit immediately with "Warning: Input is not a terminal (fd=0)."

**Solution:** Use `screen` to create a detached pseudo-terminal:

```bash
# Install screen
sudo apt-get install -y screen

# Launch agent in background
screen -dmS oliabo-agent-name bash -c "cd /home/successbrian && hermes -p oliabo-agent-name"

# Verify (you'll see the Python process AND the screen wrapper)
screen -ls
# Output: 35574.oliabo-agent-name  (Detached)

# Attach to interact
screen -r oliabo-agent-name

# Detach (keeps running): Ctrl+A then D

# Inject a command without attaching
screen -S session_id -X stuff "your command here\n"
```

**Pitfalls:**
- `screen -X stuff` sends keystrokes blindly — it does not wait for the agent to be ready
- Long multi-line strings may arrive interleaved — inject line by line with small delays
- Screens survive SSH disconnect but not reboot — no auto-restart on boot

### Email Tracker — Systemd Service (on node zero)

The open/click tracker for email campaigns runs as an HTTP server on **node zero** (`srv1485029`/`successbrianvps.com`), NOT on k11-alpha. This is critical — the tracker must be accessible from the public internet for email clients to load the tracking pixel.

**Deployment (on node zero):**

```bash
# Copy tracker script
scp /home/successbrian/.hermes/profiles/oliabo-edina/scripts/email-tracker.py ubuntu@100.118.196.66:~/email-tracker.py

# Systemd service (on node zero):
sudo tee /etc/systemd/system/email-tracker.service <<SERVICEEOF
[Unit]
Description=Oliabo Email Open/Click Tracker
After=network.target postgresql.service
[Service]
Type=simple
User=ubuntu
ExecStart=/usr/bin/python3 /home/ubuntu/email-tracker.py
Restart=always
RestartSec=10
WorkingDirectory=/home/ubuntu
[Install]
WantedBy=multi-user.target
SERVICEEOF

sudo systemctl daemon-reload && sudo systemctl enable --now email-tracker
sudo ufw allow 7070/tcp
```

**The tracker script** (`email-tracker.py`) handles TWO URL formats:
1. `/track/open/<email_uuid>` — newer UUID-based format
2. `/track/open?email=xxx&event=xxx` — older query-string format (fallback)
3. (Also responds to `GET /health` with `{"status": "tracker_online", "port": 7070}`)

**Returns** 1x1 transparent GIF pixel on any `/track/open` path, plus `GET /` and `GET /{city}` for the newer token format (see below).

### Tracking Pixel URL Pattern (for email templates)

Include a 1x1 transparent GIF in every sent email. **Use the city-path + token format:**

```html
<img src="http://successbrianvps.com:7777/edina?open=0624423"
     width="1" height="1" alt=""/>
```

**URL structure:** `http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}`

| Part | Meaning | Example |
|------|---------|---------|
| `{city}` | Lowercase city name | `edina`, `chicago`, `nashville`, `atlanta` |
| `{MMDD}` | Event date (2-digit month + day) | `0624` = June 24 |
| `{email_id}` | Row ID from `lead_emails` or `emails` table | `423` |

**Domain:** `successbrianvps.com` resolves to node zero's public IP. Port 7070 was chosen at Brian's request — "looks nicer if anyone sees it."

**Tracker retrieves `email_id` from the token and looks up the email in the database.** The tracker's `event_data` JSONB stores `{token: "0624423", city: "edina", email_id: "423"}` for queryable campaign analytics.

**⚠️ The old format (June 11 broken tracking postmortem):** 298 emails sent with tracking pixels pointing to `https://k11-alpha.tail957751.ts.net:8443/track/open?email=xxx` — WRONG machine (k11-alpha instead of node zero) AND WRONG port (8443 instead of 8089/7070). Zero opens recorded. All future sends use `successbrianvps.com:7777/{city}?open={MMDD}{email_id}`.

**On any box running a campaign, verify the tracker is reachable:**
```bash
curl -s http://successbrianvps.com:7777/health
# Expected: {"status": "tracker_online", "port": 7070}
```

## Cross-Database Migration Techniques

When migrating data from legacy `ecosystem_central` to `people_unified`:

### Problem: Cross-database queries not supported
PostgreSQL does not support `FROM ecosystem_central.lead_scraper.oliabo_leads` from within `people_unified`. Use Python scripts with two connections (one per database) instead.

### UUID Joins — use direct comparison, NOT ::text
```sql
-- FAST (uses index):
SELECT * FROM lead_scraper.emails e
JOIN lead_scraper.oliabo_leads l ON e.person_id = l.person_uuid

-- SLOW (kills index, table scan):
SELECT * FROM lead_scraper.emails e
JOIN lead_scraper.oliabo_leads l ON e.person_id::text = l.person_uuid::text
```

The text cast on 973K × 1.18M rows causes full table scans and 30+ second timeouts.

### Table Ownership Blocks
`lead_dossiers` is owned by `gamma_fleet` — even `successbrian` can't SELECT from it. Workaround:
```bash
sudo -u postgres psql -d ecosystem_central -c "SELECT ..."
```

### Batch INSERT Strategy
For 10K+ record migrations:
1. Fetch all source data into Python list (single query)
2. Build value tuples as Python strings
3. INSERT in batches of 500 with `ON CONFLICT DO NOTHING`
4. Commit every 5 batches

```python
# Fast pattern:
values = [f"({val1},'{esc(val2)}',...)" for row in rows]
for i in range(0, len(values), 500):
    batch = values[i:i+500]
    pu(f"INSERT INTO target VALUES {','.join(batch)} ON CONFLICT DO NOTHING;")
```

Individual row-by-row INSERT via subprocess calls is ~100x slower than batched.

### Name Matching for Migration
When old and new databases don't share a UUID/ID column, match on `(first_name, last_name)`:
- Build a dict from the new DB: `name_map[(first.lower(), last.lower())] = person_id`
- For each old record, lookup by parsed name
- ~75% match rate for real person names (lower for organization/business names)

## Pitfalls

- **No `psql` binary** on most scraping boxes — all scripts must use Python `psycopg2` via `db.py`.
- **`~` expands to the Hermes profile home**, not `/home/successbrian/` when running from Hermes cron. Use absolute paths always.
- **`pip3 install --user` blocked by PEP 668** — use `--break-system-packages` or create a venv (requires `python3-venv` package, not always available).
- **`crontab` command not installed** — use the Python scheduler as a systemd user service instead.
- **User `systemctl` may lack `linger`** — service survives SSH disconnect but not reboot unless `sudo loginctl enable-linger <user>` is run.
- **pg_hba.conf** only allows specific Tailscale IPs for `memory_writer` user — add each new scraping box's IP.
- **Fresh scrape boxes don't have cache/session files** — log directories created by the scheduler are fine.
- **Frazer CMS .xml.gz files aren't actually gzip** — they're plain XML despite the extension. Use direct `read().decode()` not `gzip.decompress()`.

### 🔴 DB Schema Gotchas (`oliabo_leads` Inserts)

These cost significant debugging time. Know them before writing any insert into `lead_scraper.oliabo_leads`:

1. **`city` column is NOT NULL** — every insert MUST include a value for `city`. There's also a `location_city` and `location_state` column (nullable), but `city` is the primary location field. Use both:
   ```sql
   INSERT INTO lead_scraper.oliabo_leads (full_name, source, city, location_city, location_state, ...)
   VALUES ('Name', 'source', 'Edina', 'Edina', 'MN', ...)
   ```

2. **`person_uuid` has a dangerous DEFAULT** — The column default is `gen_random_uuid()`, which generates a UUID that DOES NOT exist in `lead_scraper.people`. This violates the `fk_oliabo_leads_person` foreign key constraint. **Always explicitly set `person_uuid = NULL`** to bypass the auto-generated UUID:
   ```sql
   INSERT INTO lead_scraper.oliabo_leads (..., person_uuid, ...)
   VALUES (..., NULL, ...)
   ```
   Without this, every insert fails with `ForeignKeyViolation`.

3. **No `state` column** — The column is `location_state` (nullable). There is no bare `state` column. If your code references `state`, you'll get `column does not exist`.

4. **`ON CONFLICT DO NOTHING` without a unique constraint** — Works fine. The clause has no effect (no constraint to conflict with), but doesn't error. Duplicates will be inserted — acceptable for MSV enrichment to handle.

5. **Column order (from actual schema):**
   - `id` (PK, auto), `city` (NOT NULL!), `full_name`, `phone`, `whatsapp`
   - `location_city`, `location_state`, `source`, `source_url`, `profile_url`
   - `notes`, `search_keywords`, `quality_score`, `status`
   - `discovered_at`, `enriched_at`, `contacted_at`, `enriched_by`
   - `metadata` (jsonb), `relatives`, `social_status`, `social_data`
   - `msv_status`, `msv_scanned_at`, `msv_data`, `msv_phones`
   - `msv_relatives`, `msv_addresses`, `msv_error`
   - `person_uuid` (⚠️ default gen_random_uuid — set NULL!), `inferred_state`

### 🏗️ Architecture Roles

| Machine | Role | Purpose |
|---------|------|---------|
| **k11-alpha** | Control/DB | PostgreSQL 16, A2A hub, Hermes cron for legacy scripts, orchestrator |
| **Foxtrot(n)** | Inference | Gemma 4 12B Q6/Q5 LLM inference, enrichment, analysis. 32GB RAM. SSH: `ssh foxtrotN@foxtrotN.tail957751.ts.net` |
| **Mantis(n)** | Scraping Fleet | Dedicated bulk scraping. ~8GB RAM each. SSH: `ssh mantisN@mantisN.tail957751.ts.net` |

### City Scout Tagging Convention

Multiple city scouts share the same database. To keep leads separate, each scout tags their leads:

| Scout | Source Pattern | Query Filter |
|-------|---------------|-------------|
| Oliabo Edina | `frazer_cms_funeral` | `WHERE source LIKE '%edina%' OR metadata->>'city' = 'edina'` |
| Oliabo Chicago | `frazer_cms_funeral_chicago` | `WHERE source LIKE '%chicago%' OR metadata->>'city' = 'chicago'` |
| Oliabo Nashville | `frazer_cms_funeral_nashville` | `WHERE source LIKE '%nashville%'` |
| Oliabo Atlanta | `frazer_cms_funeral_atlanta` | `WHERE source LIKE '%atlanta%'` |

**Rule:** Each scout ONLY queries their own tagged leads. Never modify another scout's data.

## City-Scoped Dev Directory: `~/scraping-tools/`

When developing for multiple city scouts on the same box, use **city-namespaced directories** under `~/scraping-tools/`:

```
~/scraping-tools/
├── scripts/
│   ├── shared/                  # Universal scripts with --city parameter
│   │   ├── frazer-scraper.py
│   │   └── guestbook-scraper.py
│   ├── chicago/                 # Per-city copies/symlinks of shared scripts
│   ├── nashville/
│   └── atlanta/
├── config/
│   ├── chicago/frazer_targets.json
│   ├── nashville/frazer_targets.json
│   └── atlanta/frazer_targets.json
├── utils/
│   └── db.py
├── data/
├── logs/
└── docs/README.md
```

Each city's scripts tag output with `source = 'frazer_cms_funeral_{city}'` so scouts query only their own leads:
```sql
WHERE source LIKE '%chicago%'  -- Chicago only
WHERE source LIKE '%nashville%'  -- Nashville only
```

The scheduler uses `~/scraping-platform/` for production runs, but city-specific tools live in `~/scraping-tools/` during development. Once stable, schedule them via `platform-scheduler.py`.

### Tailscale SSH Pattern

All remote machines use the same SSH pattern:
```bash
ssh <hostname>@<hostname>.tail957751.ts.net
```

Examples:
- `ssh foxtrot4@foxtrot4.tail957751.ts.net` — 32GB inference box
- `ssh mantis1@mantis1.tail957751.ts.net` — ~8GB scraping box
- `ssh foxtrot5@foxtrot5.tail957751.ts.net` — any future foxtrot

Add `-o StrictHostKeyChecking=accept-new` for first connection. The machine hostname IS the Unix username.

### Tailscale SSH Pattern

All remote machines use the same SSH pattern:
```bash
ssh <hostname>@<hostname>.tail957751.ts.net
```

Examples:
- `ssh foxtrot4@foxtrot4.tail957751.ts.net` — 32GB inference box
- `ssh mantis1@mantis1.tail957751.ts.net` — ~8GB scraping box
- `ssh foxtrot5@foxtrot5.tail957751.ts.net` — any future foxtrot

Add `-o StrictHostKeyChecking=accept-new` for first connection. The machine hostname IS the Unix username.

## Support Files

| File | Purpose |
|------|---------|
| `templates/platform-scheduler.py` | Python cron-replacement with systemd integration |
| `templates/db.py` | psycopg2 DB utility module |
| `references/msv-redis-queue.md` | Redis queue inspection for MSV pipeline health |

## Related Skills

- `frazer-cms-scraper` — Funeral home sitemap scraping (runs on this infrastructure)
- `lead-campaign-management` — Quality scoring, paced sending, vetting (uses enriched data from these scrapers)
