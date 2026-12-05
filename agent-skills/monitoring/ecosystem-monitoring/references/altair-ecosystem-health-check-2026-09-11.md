# Altair Ecosystem Health Check - 2026-09-11 10:07 CDT

## Session Summary
Performed :30 past hour ecosystem health analysis. Key findings:
- DealsDesk: 23 msgs/24h, 13 listings/2h, last listing 2.2h ago (expected per sbos_task_router 4h cadence)
- PostgreSQL: Active, no stuck transactions, 7 processes
- successbrian-svc: Active, 0 undelivered msgs in 24h
- Meghan: Active, 63 msgs/1h, 1,733 msgs/24h
- AnythingLLM: Web UI responsive on port 3000 (200 OK returns HTML), API endpoints on /api/v1/* return 404
- Ollama: Process running with 4 models (Chuck/minicpm5-2b:q8_0, qwen3:8b, qwen2.5:1.5b, qwen2.5:7b), systemd service shows "inactive" due to manual start
- Disk: 77% used (403G free), /tmp has root-owned files requiring sudo to clean
- Memory: 31Gi used / 58Gi available
- Load: 37.7 driven by postgres memory_writer and oliabo-edina tirith

## Key Learnings for Future Monitoring

### 1. Ollama Systemd State Drift
- **Observation**: `systemctl status ollama` shows "inactive (dead)" but `pgrep -a ollama` shows process running and serving on port 11434
- **Cause**: Service likely started manually or via script, not via systemd
- **Verification Pattern**: 
  ```bash
  # Check process
  pgrep -a ollama
  
  # Check API health (don't rely on systemctl alone)
  curl -s --max-time 3 http://127.0.0.1:11434/api/tags
  
  # Check models loaded (Chuck is the tagger model)
  curl -s http://127.0.0.1:11434/api/tags | python3 -c 'import json,sys; d=json.load(sys.stdin); print([m.get("name") for m in d.get("models",[])]'
  ```
- **Implication**: After reboot, Ollama won't auto-start unless systemd is enabled

### 2. Redis Outbox Push Pattern (Confirmed)
- **Queue**: `successbrian:outbox`
- **Command**: `r.lpush("successbrian:outbox", json.dumps(payload))`
- **Payload Format**:
  ```json
  {
    "from": "altair",  // or other agent name
    "text": "Human-readable summary message",
    "priority": 1,     // 1=issue, 2=update, 3=question
    "urls": []         // optional array of URLs for context
  }
  ```
- **Priority Usage**:
  - Priority 1: Critical issues (services down, data loss, security)
  - Priority 2: Routine status updates (what this check is)
  - Priority 3: Questions requiring Brian's input

### 3. DeepSeek Hard Stop Behavior (Confirmed)
- **Balance Negative or `is_available: false`**: Hard stop for all DeepSeek-dependent enrichment, not just a forecast
- **Verification**: 
  ```bash
  # Check balance script output when negative:
  # "ALERT: Negative balance detected for $profile_name ($balance)"
  # Return code 2 indicates enrichment must halt
  ```
- **Recovery**: Manual top-up required at https://platform.deepseek.com/account

### 4. DealsDesk Scheduler Cadence
- **Primary scheduler**: `sbos_task_router.py` runs every 4 hours at minutes 0,4,8,12,16,20 (via crontab `0 */4 * * *`)
- **Expected behavior**: Outbox gaps of 2-4h between runs are normal, not indicative of pipeline failure
- **Investigation trigger**: No listings found for 6+ hours OR no outbox msgs for 8+ hours

### 5. AnythingLLM Port Verification
- **Web UI**: Port 3000 returns 200 OK with HTML landing page
- **API endpoints**: May return 404 on `/api/v1/*` paths (service appears to be serving static files primarily)
- **Health check**: Verify port 3000 is listening and returning 200 for root path
- **Note**: Do not assume API is on port 8080 or 8081 without verification

## Action Items from This Session
1. [ ] Investigate /tmp disk pressure with sudo to remove root-owned cache files
2. [ ] Consider enabling Ollama systemd service for auto-start on reboot
3. [ ] Verify if AnythingLLM API is accessible via different port or path
4. [ ] Monitor DealsDesk for listing generation during next sbos_task_router window