# Agent Rename Workflow — oliabo-chicago → enrichment-people

**Executed:** Sep 12, 2026
**Author:** Altair

## Complete Steps

### 1. Pre-Flight Verification

```bash
# Check no active processes
ps aux | grep "oliabo-chicago\|HERMES_PROFILE=oliabo-chicago" | grep -v grep

# Check profile size
du -sh ~/.hermes/profiles/oliabo-chicago
du -sh ~/.hermes-oliabo-chicago
```

### 2. Archive Old Data

```bash
mkdir -p /home/successbrian/reports/oliabo-chicago-archive
cp ~/.hermes/profiles/oliabo-chicago/state.db /home/successbrian/reports/oliabo-chicago-archive/state.db.backup
cp ~/.hermes/profiles/oliabo-chicago/SOUL.md /home/successbrian/reports/oliabo-chicago-archive/
cp ~/.hermes/profiles/oliabo-chicago/config.yaml /home/successbrian/reports/oliabo-chicago-archive/config.yaml.original
```

### 3. Rename Profile Directory

```bash
cd ~/.hermes/profiles
mv oliabo-chicago enrichment-people
```

### 4. Rewrite SOUL.md

Create new `~/.hermes/profiles/enrichment-people/SOUL.md` with mission-specific content.

### 5. Update Config.yaml

**Key changes:**
- Remove DeepSeek fallback chain (kilo-auto/free, ollama)
- Add authorized fallback chain (nemotron-3-ultra:free, nemotron-3-super:free, stepfun/step-3.7-flash:free, inclusionai/ling-3.0-flash-vl:free)
- Set default model appropriately

### 6. Clear Old Cron Jobs

```bash
cd ~/.hermes/profiles/enrichment-people
echo "[]" > cron/jobs.json
rm -f cron/executions.db cron/executions.db-wal cron/executions.db-shm
rm -f cron/ticker_last_success cron/ticker_heartbeat cron/next_tick
rm -rf cron/catch_up_occurrences cron/output
find cron -name "*.json.bak*" -delete
```

### 7. Update Systemd Service

```bash
# Stop and disable old service
systemctl stop hermes-gateway-oliabo-chicago
systemctl disable hermes-gateway-oliabo-chicago

# Rename service file (sudo required)
sudo mv /etc/systemd/system/hermes-gateway-oliabo-chicago.service \
  /etc/systemd/system/hermes-gateway-enrichment-people.service

# Update service file content
sudo sed -i 's|HERMES_HOME=/home/successbrian/.hermes-oliabo-chicago|HERMES_HOME=/home/successbrian/.hermes-oliabo-enrichment-people|g' /etc/systemd/system/hermes-gateway-enrichment-people.service
sudo sed -i 's|HERMES_PROFILE=oliabo-chicago|HERMES_PROFILE=enrichment-people|g' /etc/systemd/system/hermes-gateway-enrichment-people.service
sudo sed -i 's|Oliabo Chicago|Enrichment-People|g' /etc/systemd/system/hermes-gateway-enrichment-people.service

# Rename HERMES_HOME directory
sudo mv /home/successbrian/.hermes-oliabo-chicago /home/successbrian/.hermes-oliabo-enrichment-people

# Reload and start
sudo systemctl daemon-reload
sudo systemctl enable hermes-gateway-enrichment-people
sudo systemctl start hermes-gateway-enrichment-people
```

### 8. Create New Cron Jobs

```bash
# 30-min heartbeat
cronjob create --name "enrichment-people-heartbeat" --schedule "*/30 * * * *" \
  --prompt "Enrichment heartbeat prompt..." --skills "second-brain"

# Daily huddle 8am
cronjob create --name "enrichment-people-daily-huddle" --schedule "0 8 * * *" \
  --prompt "Daily huddle prompt..." --skills "second-brain"
```

### 9. Write Second Brain Entry

```sql
INSERT INTO altair.second_brain (topic, category, content, confidence, source, 
  verification, expires_at, tags, session_id)
VALUES ('Enrichment-People agent launched', 'ecosystem', '...', 'high', 
  'terminal: agent launch', 'direct_query', '2026-09-25', 
  '{enrichment-people,agent-launch,renaming,a2a,cron}', 'session-sep12-XX');
```

### 10. Verify

```bash
# Service status
systemctl is-active hermes-gateway-enrichment-people
systemctl is-enabled hermes-gateway-enrichment-people

# Config check
grep -r "kilo-auto/free\|ollama" ~/.hermes/profiles/enrichment-people/config.yaml

# A2A registration (appears on first heartbeat)
curl -s -X POST "http://100.118.196.66:18087/" -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}' | python3 -c "import json,sys; d=json.load(sys.stdin); print('enrichment-people' in d.get('result',{}).get('agents',{}))"
```

## Key Lessons

- Always archive state.db (1.5GB) before rename
- Systemd service MUST have correct HERMES_HOME and HERMES_PROFILE
- Old service file must be removed (not just disabled)
- A2A registration happens on first heartbeat — wait for it
- Config must be rewritten BEFORE restarting service