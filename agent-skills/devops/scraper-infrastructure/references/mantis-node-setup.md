# Mantis Node Setup Guide

## Quick Setup

```bash
# On mantis node (as root or with sudo)
mkdir -p /opt/mantis

# Copy files from Alpha OR use USB bootstrap
# Preferred: USB files already staged at /mnt/foxtrot5-persist/foxtrot5-setup/
bash /mnt/foxtrot5-persist/foxtrot5-setup/setup-all.sh
```

## Required Configuration

### 1. Tailscale SSH Pattern

Mantis nodes may share Alpha's public IP. Connect via Tailscale hostname:
```bash
# SSH to mantis node
ssh mantis@foxtrot5.tail957751.ts.net  # typical pattern

# Test connectivity
tailscale ping foxtrot5
ssh -o StrictHostKeyChecking=accept-new mantis@foxtrot5.tail957751.ts.net 'hostname'
```

If hostname doesn't resolve, the node may not be running Tailscale yet.

### 2. Database Environment
Create `/opt/mantis/config/database.env`:
```bash
DB_HOST=100.118.53.47
DB_PORT=5432
DB_NAME=people_unified
DB_USER=mantis_user
DB_PASSWORD=<set by setup-all.sh or manually>
```

### 3. Start Services (after WiFi up)
```bash
systemctl start mantis-msv@{1..4}
# OR start scrapers manually:
python3 /opt/mantis/pull-workload.py  # Pull batch to SQLite
# WiFi off - scrape offline
python3 /opt/mantis/sync-results.py   # Push results + complete tasks
```

## USB Bootstrap Scenario

When foxtrot5 is being reinstalled via USB, setup files are staged on Alpha's casper-rw partition:

- Location: `/mnt/foxtrot5-persist/foxtrot5-setup/`
- See `references/foxtrot5-local-access.md` for full file list

This is used when the node doesn't yet have network connectivity.

## The MSV Tasks Queue

**The special queue table is `people.tasks` with `task_type='msv_enrich'` and `status='pending'`.**

- 86,591 pending MSV tasks
- `person_id` links to `people.people`
- `pull-workload.py` claims from this queue into local SQLite
- `sync-results.py` completes tasks on Alpha after sync

## Dependencies

### Installed by setup-all.sh
- System: python3, python3-pip, python3-venv, curl
- Python: playwright, psycopg2-binary, httpx
- Browsers: chromium (via playwright)

## Migration Steps

1. **Prepare Alpha**: `mantis_user` DB role created (done)
2. **Deploy Mantis Nodes**: Run setup-all.sh, configure database.env
3. **Verify on Alpha**: Check `people_unified.people.tasks` for completed records
4. **Parallel processing**: Foxtrot5 pulls WITHOUT locking - both systems can process same records
5. **Optional disable**: `systemctl stop msv-scraper@{1..4}` on Alpha when mantis nodes are proven

## See Also

- `references/foxtrot5-local-sqlite-workflow.md` - Local SQLite offline pattern
- `references/foxtrot5-local-access.md` - USB bootstrap details
- `templates/setup-bridge-nat.sh` - WiFi-to-Ethernet bridge for foxtrot4