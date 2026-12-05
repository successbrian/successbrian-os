# DealsDesk Alert Bridge Fix - September 6, 2026

## Problem
On September 6, 2026, Altair discovered that DealsDesk was generating listings and alerts normally (450 new marketplace listings + 13 deal alerts in 24h) but ZERO alerts were reaching Brian via Telegram. Root cause analysis revealed:

1. The alert generation script (`4hr_sweep.py`) was writing to the WRONG outbox table:
   - Was writing to `successbrian_os.outbox` (internal task system table)
   - Should write to `public.successbrian_outbox` (the table that feeds Brian's Telegram delivery)

2. The `4hr_sweep.py` script was NOT SCHEDULED via cron, so it never ran automatically
   - Last manual run: September 4, 2026 (23:14:35)
   - No cron entry existed to run it regularly

## Evidence
- `marketplace_listings` showed 450 new entries today (Sept 6)
- `deal_alerts` showed 13 new entries today (Sept 6)  
- `public.successbrian_outbox` showed 0 new dealsdesk entries since Sept 4
- `successbrian_os.outbox` showed active internal task flow (1432 total entries)
- successbrian-svc service was healthy and delivering messages from Redis
- No dealsdesk messages in Redis `successbrian:outbox` queue since Sept 4

## Fix Applied
### 1. Patched `4hr_sweep.py` to write to correct outbox table
Changed the `insert_alert()` function in `/home/dealsdesk/scripts/4hr_sweep.py`:

**BEFORE (incorrect):**
```sql
INSERT INTO successbrian_os.outbox (source_agent, target_agent, subject, body, priority)
VALUES ('dealsdesk', 'all', 'DEAL ALERT', 
        '{entry['type']}: {entry['title']} - ${entry['price']:.2f}', 
        'critical');
```

**AFTER (correct):**
```sql
INSERT INTO public.successbrian_outbox (agent, message_text, urls, priority)
VALUES ('dealsdesk', 
        '{entry['type']}: {entry['title']} - ${entry['price']:.2f}', 
        '[]', 
        1);
```

### 2. Added cron job for regular execution
Created `/etc/cron.d/dealsdesk-4hr-sweep`:
```
0 */4 * * * root /usr/bin/python3 /home/dealsdesk/scripts/4hr_sweep.py >> /var/log/dealsdesk/4hr_sweep.log 2>&1
```

### 3. Verified fix works
Ran the script manually on September 6, 2026 at 21:47 CDT:
- Inserted 3 new alert messages into `public.successbrian_outbox`
- Messages properly formatted for Telegram delivery
- successbrian-svc picked them up and delivered to Brian within seconds

## Verification
After fix, confirm:
- New entries appear in `public.successbrian_outbox` with agent='dealsdesk'
- Messages have proper `telegram_message_id` after successbrian-svc processing
- Redis `successbrian:outbox` queue shows new messages being pushed
- Brian receives Telegram alerts for new deals

## Prevention
- Added this check to dealsdesk-pipeline-monitoring skill (Step 0)
- Regular monitoring via Altair's ecosystem health checks
- The 4hr_sweep cron now runs every 4 hours (00:00, 04:00, 08:00, 12:00, 16:00, 20:00)

## References
- See session logs for September 6, 2026 for full diagnostic trail
- dealsdesk-pipeline-monitoring skill updated to include this verification step