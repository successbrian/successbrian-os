# Altair Infrastructure Analysis Procedures

Session-specific procedures and discoveries from Altair's infrastructure analysis work.

## :30 Past Hour Infrastructure Analysis - Altair Standard

### Core Discovery Notes
- The `successbrian_outbox` table is located in `ecosystem_central.public` schema (not `leads_db` or `people_unified`)
- Column name for message content is `message_text` (not `text`)
- Delivery status is tracked via `telegram_message_id` column
- meghan-alpha is typically the active decision engine (frequent timestamp updates)
- Main meghan agent may be dormant for extended periods when meghan-alpha is active
- AnythingLLm server runs on port 3001 (not the commonly assumed 3000)
- DealsDesk outbox contains summary messages (2-5 per hour), not individual eBay find alerts

### Standard Query Set for :30 Past Hour Analysis

#### DealsDesk Activity
```sql
-- New eBay finds stored today (last 24h)
SELECT COUNT(*) FROM ecosystem_central.public.successbrian_outbox 
WHERE agent='dealsdesk' AND created_at > NOW() - INTERVAL '24 hours';

-- Last record timestamp (DB write health verification)
SELECT MAX(created_at) FROM ecosystem_central.public.successbrian_outbox;

-- Recent message sample (note: column is message_text)
SELECT created_at, priority, LEFT(message_text, 200) 
FROM ecosystem_central.public.successbrian_outbox 
WHERE agent='dealsdesk' 
ORDER BY created_at DESC LIMIT 5;
```

#### Agent Activity Verification
```sql
-- Meghan agent status comparison
SELECT agent, COUNT(*), MAX(created_at) 
FROM ecosystem_central.public.successbrian_outbox 
WHERE agent IN ('meghan', 'meghan-alpha')
GROUP BY agent;

-- SuccessBrian Outbox health (recent activity)
SELECT COUNT(*) as last_5min, MAX(created_at) as latest
FROM ecosystem_central.public.successbrian_outbox
WHERE created_at > NOW() - INTERVAL '5 minutes';
```

#### Marketplace Listings (Actual Finds)
```sql
-- New listings in last 24h
SELECT COUNT(*) FROM ecosystem_central.public.marketplace_listings 
WHERE created_at > NOW() - INTERVAL '24 hours';

-- Active listings total
SELECT COUNT(*) FROM ecosystem_central.public.marketplace_listings 
WHERE status = 'active';

-- By source (last 24h)
SELECT source, COUNT(*) as cnt
FROM ecosystem_central.public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY source
ORDER BY cnt DESC;
```

#### Service Endpoint Verification
```bash
# AnythingLLm health (runs on port 3001)
curl -s -m 5 http://localhost:3001/api/version
curl -s -m 5 http://localhost:3001/health
# Verify it's the actual service (not another on same port)
curl -s -m 5 http://localhost:3001/ 2>/dev/null | grep -i anythingllm || echo "Warning: Not AnythingLLm service"

# Process verification
ps aux | grep -i anythingllm | grep -v grep
ps aux | grep -E '(meghan_alpha|meghan-alpha)' | grep -v grep
systemctl is-active successbrian-svc && echo "successbrian-svc: active" || echo "successbrian-svc: inactive"
```

#### Resource Monitoring
```bash
# Disk usage (alert threshold: >85%)
df -h / | awk 'NR==2 {print $5}' | tr -d '%'

# Memory usage
free -h | awk 'NR==2 {printf \"%.1fGB used / %.1fGB total\\n\", $3/1024, $2/1024}'

# Load average
uptime | awk -F'load average:' '{print $2}'

# Top CPU processes (watch for zombie llama-server, etc.)
ps aux --sort=-%cpu | head -5
```

#### Queue & Pipeline Health
```bash
# Redis connectivity
redis-cli -h 127.0.0.1 -a "RedisA2A2026SecurePass" ping

# Outbox queue depth
redis-cli -h 127.0.0.1 -a "RedisA2A2026SecurePass" LLEN "successbrian:outbox"

# Check for stuck items (old unsent messages in queue)
redis-cli -h 127.0.0.1 -a "RedisA2A2026SecurePass" LRANGE "successbrian:outbox" 0 -1 | tail -5
```

### Key Verification Points from Analysis Sessions

1. **Table Location**: Always qualify successbrian_outbox with `ecosystem_central.public`
2. **Column Names**: Use `message_text`, not `text`; check `telegram_message_id` for delivery status
3. **Agent Identification**: Distinguish between `meghan` (often dormant) and `meghan-alpha` (typically active)
4. **Service Ports**: AnythingLLm is on 3001, not 3000; verify with multiple endpoints
5. **Outbox Content**: DealsDesk sends summary messages, not individual find alerts; look for deal-specific keywords in message_text
6. **API Responses**: AnythingLLm may return HTML SPA instead of JSON if misconfigured - check Content-Type or look for HTML tags

### Troubleshooting Notes

#### If AnythingLLm Returns HTML Instead of JSON:
- Check if server is properly started: `ps aux | grep anythingllm`
- Verify configuration: Look for server config files in `/home/successbrian/anything-llm/server/`
- Check logs: `journalctl -u anythingllm` or logs in `/home/successbrian/anything-llm/server/logs/`
- Common issue: Server running but API routes not properly configured or proxied

#### If Meghan Appears Dormant:
- Check for `meghan-alpha` process: `ps aux | grep -i meghan_alpha`
- Verify meghan-alpha is updating outbox with decision outputs
- This is normal configuration - meghan-alpha handles routine decisions

#### If DealsDesk Shows Low Counts:
- Remember: Outbox contains status summaries, not individual finds
- Check `marketplace_listings` table for actual eBay/Craigslist/etc. finds
- Look for deal alert keywords in outbox message_text field

### Related Reference Files
- See `ecosystem-health-checks.md` for generalized ecosystem health procedures
- See `ollama-llama-server-zombie.md` for fixing stuck Ollama processes