### Enrichment Pipeline Overload Resolution

When the system shows high load average (>20 on 16-core system), high swap usage (kswapd0 at high CPU), and multiple Postgres processes consuming high CPU (50-90%+), check for enrichment pipeline overload:

**Identification:**
- Look for enrichment worker processes: 
  - `verified_msv_scraper` (multiple instances)
  - `people_discovery_swarm` 
  - `holehe_turbo`
  - `osv_ingester|aggregator|wildcard_worker` (check for msv/scraper/ and msv/aggregator/ paths)
  - `wildcard_worker` (specifically msv/wildcard_worker.py)
- Check for systemd services: `msv-scraper@*`, `msv-firefox@*`, `enrichment-monolith`, `enrichment-worker`, `vera-enricher`, `maigret-enricher`, `holehe-turbo-vera`
- Postgres will show many active connections running similar patterns: 
  - `SELECT COUNT(*) FROM people.people p WHERE p.state = 'XX' AND LOWER(p.city) IN (...)`
  - `INSERT INTO people.pipelines (...)`
- Ollama processes may consume excessive RAM/CPU (300%+ CPU, multi-GB RAM) - look for `llama-server`
- Monitoring scripts may run excessive `du -sh /home/*` commands (though these may be legitimate SNAP monitoring)

**Resolution Steps:**
1. Kill user-spawned enrichment processes in batches (wait 2-3s between batches, verify reduction):
   ```
   pkill -f "verified_msv_scraper"
   pkill -f "people_discovery_swarm" 
   pkill -f "holehe_turbo"
   pkill -f "osv_ingester|aggregator|wildcard_worker"
   pkill -f "msv.*worker"
   ```
2. Stop related systemd services:
   ```
   systemctl stop enrichment-monolith enrichment-worker vera-enricher maigret-enricher
   systemctl stop msv-scraper@{1..18} msv-firefox@{1..4} holehe-turbo-vera
   ```
3. Check for and kill Ollama resource hogs:
   ```
   ps -ef | grep -E "llama|ollama" | grep -v grep
   # Kill specific llama-server processes consuming excessive resources:
   kill -9 <PID>
   # Stop ollama service if needed:
   systemctl stop ollama
   ```
4. Verify improvement:
   ```
   uptime  # load average should decrease significantly
   free -h  # free memory should increase, swap usage decrease
   top -bn1 | head -10  # should see increased I/O wait (wa%) instead of pure CPU usage
   ```
5. Use redis-cli to report findings (replace API key and text as appropriate):
   ```
   redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox '{"from":"altair","text":"🔴 [DESCRIPTION]","priority":1}'
   redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox '{"from":"altair","text":"🟡 [UPDATE]","priority":2}'
   redis-cli -a RedisA2A2026SecurePass LPUSH successbrian:outbox '{"from":"altair","text":"❓ [QUESTION]","priority":3}'
   ```

**Diagnostic Queries:**
- Marketplace listings (last 24h): `SELECT COUNT(*) FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '24 hours';`
- Active STEAL listings: `SELECT COUNT(*) FROM marketplace_listings WHERE deal_tier = 'steal' AND status = 'active';`
- Outbox activity by agent: `SELECT agent, COUNT(*) as cnt_24h FROM successbrian_outbox WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY agent ORDER BY agent;`
- Recent outbox content: `SELECT agent, LEFT(message_text, 100) as preview, created_at FROM successbrian_outbox WHERE agent IN ('altair','meghan-alpha','dealsdesk') AND created_at > NOW() - INTERVAL '1 hour' ORDER BY created_at DESC LIMIT 5;`