## Autonomous Cycle Execution Pattern (Jul 26, 2026)

### Verified Heartbeat TTL
The hub returned `heartbeat_ttl: 300` seconds on registration. This is an increase from the previously documented 120 seconds, giving scouts a longer window between heartbeats.

### Heartbeat Response Shapes
Two shapes observed:

**Shape 1 - Spurious -32004 error (active agent):**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "error": {"code": -32004, "message": "Agent not found"}
}
```
Proceed anyway - check `agents/list` to confirm status=active.

**Shape 2 - Clean success:**
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {"status": "active", "time": 1785092987.999, "pending_messages": 0}
}
```

### Cross-City Check SQL
```sql
-- Atlanta GA leads with wellness/MLM keywords (blocks cross-promo due to Aug 15 competitor)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'GA';
-- Result: 2,695 GA leads, 1,610 with wellness/MLM keywords

-- Nashville TN leads (scout offline)
SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE UPPER(location_state) = 'TN';
-- Result: 1,702 TN leads, 575 with wellness/MLM keywords

-- Fresno Metro breakdown
SELECT UPPER(location_city) as city, COUNT(*) FROM lead_scraper.oliabo_leads 
WHERE UPPER(location_city) IN ('FRESNO','CLOVIS','MADERA','VISALIA','TULARE','HANFORD') 
AND UPPER(location_state) = 'CA' GROUP BY UPPER(location_city) ORDER BY city;
```