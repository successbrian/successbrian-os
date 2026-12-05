# Ecosystem-Specific Health Checks for SuccessBrian Infrastructure

These are specialized checks for the SuccessBrian ecosystem that go beyond generic infrastructure triage.

## Routine :30 Past Hour Infrastructure Analysis (Altair Standard)

Standard periodic analysis to verify core ecosystem health. Recommended every 30 minutes during active operations.

### Core Service Checks
```bash
# Verify successbrian-svc is running and delivering
systemctl status successbrian-svc  # Should show active (running)
grep "Delivered" /var/log/successbrian-svc/*.log | tail -5  # Recent deliveries

# Verify core agents are active in outbox (last 24h)
psql -h localhost -U postgres -d ecosystem_central -c "
  SELECT agent, COUNT(*) as cnt_24h 
  FROM successbrian_outbox 
  WHERE created_at > NOW() - INTERVAL '24 hours'
  GROUP BY agent 
  ORDER BY cnt DESC;
"

# Check recent message flow (last hour)
psql -h localhost -U postgres -d ecosystem_central -c "
  SELECT agent, COUNT(*) as cnt_1h 
  FROM successbrian_outbox 
  WHERE created_at > NOW() - INTERVAL '1 hour'
  GROUP BY agent 
  ORDER BY cnt DESC;
"
```

### Agent-Specific Activity Verification
```bash
# DealsDeal: Check for new eBay finds (look for actual deal alerts, not just status)
psql -h localhost -U postgres -d ecosystem_central -c "
  SELECT created_at, LEFT(message_text, 100) as preview
  FROM successbrian_outbox
  WHERE agent = 'dealsdesk'
    AND (message_text LIKE '%typo-sniper%' OR message_text LIKE '%BIN%' OR message_text LIKE '%GPU%' OR message_text LIKE '%RTX%' OR message_text LIKE '%SSD%')
  ORDER BY created_at DESC
  LIMIT 5;
"

# Meghan: Verify decision output is flowing
psql -h localhost -U postgres -d ecosystem_central -c "
  SELECT created_at, LEFT(message_text, 100) as preview
  FROM successbrian_outbox
  WHERE agent = 'meghan-alpha'
  ORDER BY created_at DESC
  LIMIT 3;
"

# SuccessBrian Outbox Health (delivery system)
psql -h localhost -U postgres -d ecosystem_central -c "
  SELECT COUNT(*) as last_5min, MAX(created_at) as latest
  FROM successbrian_outbox
  WHERE created_at > NOW() - INTERVAL '5 minutes';
"
```

### Resource & Infrastructure Checks
```bash
# Disk usage (watch for >85%)
df -h / | awk 'NR==2 {print $5}' | tr -d '%'

# Memory availability (watch for <10GB free)
free -h | awk '/Mem:/ {print $7}'

# Redis queue health
redis-cli -a RedisA2A2026SecurePass LLEN successbrian:outbox  # Should typically be 0-10 during normal ops

# Check for zombie processes (high CPU llama-server, etc.)
ps aux --sort=-%cpu | head -10
```

### Quick Service Endpoint Checks
```bash
# AnythingLLM basic health (port 3001)
curl -s http://localhost:3001/api/health 2>/dev/null | head -5 || echo "Not responding"

# Ollama availability (check common ports, but note profile-specific ones vary)
curl -s http://localhost:11434/api/tags 2>/dev/null | head -3 || echo "Ollama not on 11434"
# For profile-specific Ollama, check profile home directories for running instances
```

## SuccessBrian Outbox Location
The `successbrian_outbox` table is located in `ecosystem_central.public`, not in `leads_db` or `people_unified`. 

**Query to check agent activity (last 24h):**
```sql
SELECT agent, COUNT(*) as count_24h 
FROM ecosystem_central.public.successbrian_outbox 
WHERE created_at >= NOW() - INTERVAL '24 hours' 
GROUP BY agent
ORDER BY count_24h DESC;
```

**Query to see recent messages:**
```sql
SELECT 
    created_at,
    agent,
    LEFT(message_text, 100) as message_preview,
    telegram_message_id
FROM ecosystem_central.public.successbrian_outbox 
WHERE agent = 'dealsdesk'
ORDER BY created_at DESC 
LIMIT 5;
```

## AnythingLLM Health
AnythingLLM runs on port **3001** (not the commonly assumed 3344).

**Health check endpoints:**
- Basic health: `curl -s http://localhost:3001/api/health`
- Chat test: `curl -s -X POST http://localhost:3001/api/v1/chat -H "Content-Type: application/json" -d '{"message":"test","mode":"chat","sessionId":"test123"}'`
- Workspace-specific: `curl -s -X POST http://localhost:3001/api/v1/workspace/dealsdesk-content-intelligence/chat -H "Content-Type: application/json" -d '{"message":"test","mode":"chat"}'`

**Ollama model issues:**
- Symptoms: RAG/chat failures, "model not found" errors in logs
- Diagnosis: Health endpoint returns HTML instead of JSON
- Fix: Pull missing model - `ollama pull <model-name>` (check `.env` for `OLLAMA_MODEL_PREF`)
- Example: `ollama pull qwen2.5:1.5b`

## DealsDesk Pipeline Diagnostics
When DealsDesk appears stalled or not processing finds:

**Check for actual scraped data:**
```sql
-- Total listings seen
SELECT COUNT(*) FROM ecosystem_central.public.seen_listings;

-- New today
SELECT COUNT(*) FROM ecosystem_central.public.seen_listings 
WHERE first_seen::date = CURRENT_DATE;

-- By platform
SELECT platform, COUNT(*) as cnt 
FROM ecosystem_central.public.seen_listings 
GROUP BY platform 
ORDER BY cnt DESC;
```

**Check deal pipeline status:**
```sql
-- Pipeline status breakdown
SELECT status, COUNT(*) as cnt, MAX(created_at) as latest
FROM ecosystem_central.public.deal_pipeline
GROUP BY status
ORDER BY cnt DESC;

-- Recent SCRAPPED deals (indicates active scraping)
SELECT 
    external_listing_id,
    title,
    source_platform,
    created_at
FROM ecosystem_central.public.deal_pipeline
WHERE status = 'SCRAPPED'
ORDER BY created_at DESC
LIMIT 10;
```

**Review outbox for actual finds (not just status reports):**
```sql
SELECT 
    created_at,
    LEFT(message_text, 200) as message_preview
FROM ecosystem_central.public.successbrian_outbox 
WHERE agent = 'dealsdesk'
  AND (message_text LIKE '%typo-sniper%' 
       OR message_text LIKE '%Binance%' 
       OR message_text LIKE '%GPU%'
       OR message_text LIKE '%RTX%'
       OR message_text LIKE '%SSD%')
ORDER BY created_at DESC 
LIMIT 10;
```

## DeepSeek Balance Issues
DeepSeek 402 errors indicate a fleet-wide issue.

**Identification:**
- Look for "HTTP 402: Insufficient Balance" in agent logs
- Check MEMORY.md for balance status (search for "below $13 floor")
- All DeepSeek-funded crons will fail simultaneously when this occurs

**Verification:**
- DeepSeek API balance check requires accessing their dashboard (credential-dependent)
- Fallback providers (kilo-code, etc.) should be configured in agent config.yaml
- When fallbacks are engaged, watch for 429 rate limit errors in logs

**Fallback configuration check:**
In each agent's `config.yaml`, look for:
```yaml
fallback_providers:
  - provider: kilocode
    model: kilo-auto/free
    base_url: https://api.kilo.ai/api/gateway
  # ... other fallbacks
```

## Ollama Model Issues for AnythingLLM
Specific to AnythingLLM's local LLM usage.

**Symptoms:**
- RAG/chat failures
- "model not found" errors in anythingllm logs
- Health check returns HTML interface instead of JSON

**Diagnosis:**
```bash
# Check if model is pulled
ollama list | grep <model-name>

# Check AnythingLLM logs
journalctl -u anythingllm --no-pager -n 20 | grep -i ollama
```

**Fix:**
```bash
# Pull the missing model (check .env for OLLAMA_MODEL_PREF)
ollama pull qwen2.5:1.5b  # example

# Verify
ollama list | grep qwen2.5:1.5b
```

**Prevention:**
- Consider setting `OLLAMA_MAX_LOADED_MODELS=1` in environment if memory constrained
- Monitor for zombie llama-server processes (see references/ollama-llama-server-zombie.md)