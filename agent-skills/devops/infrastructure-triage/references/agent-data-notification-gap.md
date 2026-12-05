# Agent Data Storage vs Notification Gap Pattern

## Symptom
Agent successfully stores data in its primary operational table (e.g., marketplace_listings, people_unified) but inserts ZERO records into the notification outbox (successbrian_outbox) for a significant time period.

## Investigation Steps
1. **Confirm agent is storing data**:
   ```sql
   -- Check primary table for recent inserts by source/agent
   SELECT source, count(*), max(created_at) as last_insert
   FROM marketplace_listings 
   WHERE created_at > NOW() - INTERVAL '24 hours'
   GROUP BY source
   ORDER BY count(*) DESC;
   ```

2. **Check outbox for agent activity**:
   ```sql
   -- Check outbox inserts for specific agent in time window
   SELECT count(*) as outbox_inserts, 
          count(telegram_message_id) as delivered,
          max(created_at) as last_outbox_attempt
   FROM successbrian_outbox
   WHERE agent = '<agent-name>' 
     AND created_at > NOW() - INTERVAL '24 hours';
   ```

3. **Check for undelivered inserts** (if any outbox inserts exist):
   ```sql
   -- Find inserts that aren't yet delivered to Telegram
   SELECT count(*) as undelivered, 
          min(created_at) as oldest_undelivered
   FROM successbrian_outbox
   WHERE agent = '<agent-name>'
     AND telegram_message_id IS NULL
     AND created_at > NOW() - INTERVAL '24 hours';
   ```

4. **Verify Redis outbox** (secondary confirmation):
   ```bash
   # Check Redis outbox length
   redis-cli -a 'RedisA2A2026SecurePass' llen successbrian:outbox
   
   # Check recent entries for agent
   redis-cli -a 'RedisA2A2026SecurePass' --raw lrange successbrian:outbox 0 -1 | 
     grep '"agent":"<agent-name>"' || echo "No recent entries for agent"
   ```

5. **Review agent code** for outbox insertion logic:
   - Look for INSERT INTO successbrian_outbox statements
   - Check for conditional logic that might skip insertion
   - Verify exception handling doesn't silently drop outbox inserts
   - Confirm the agent is running current code (not outdated binary)

## Common Causes
- **Code exception before outbox insertion**: Agent crashes or throws exception after data storage but before outbox insert
- **Configuration error**: Feature flag or config setting that disables notifications
- **Permission issues**: Agent lacks DB INSERT permissions on successbrian_outbox table
- **Outdated code**: Agent running pre-fix version after code update
- **Blocking operation**: Agent stuck in long-running operation before reaching outbox code
- **Misconfigured agent identity**: Agent using wrong 'agent' value in outbox inserts

## Verification After Fix
1. Confirm new primary table inserts continue at expected rate
2. Verify new outbox inserts appear for the agent:
   ```sql
   SELECT count(*) 
   FROM successbrian_outbox
   WHERE agent = '<agent-name>'
     AND created_at > NOW() - INTERVAL '10 minutes';
   ```
3. Verify delivery progression:
   ```sql
   SELECT count(*) as total,
          count(telegram_message_id) as delivered
   FROM successbrian_outbox
   WHERE agent = '<agent-name>'
     AND created_at > NOW() - INTERVAL '10 minutes';
   ```
4. Check Telegram for actual message delivery

## Prevention
- Implement health checks that verify both data storage AND notification insertion
- Add agent self-verification: periodic check that it can insert test outbox record
- Monitor outbox insertion rate as key agent health metric
- Use database triggers or alerts for sudden drops in agent-specific outbox inserts