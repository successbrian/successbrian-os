# Monitoring False Negatives - September 4, 2026

## Issue
Agent status monitoring (agent-status.log) showed multiple agents as "down" including:
- dealsdesk
- meghan  
- enrichment-pipeline
- oliabo-lead
- gotbackup-lead
- lyra
- scout-fleet
- social-architect
- blog-specialist
- seo-specialist
- muncheye
- altair

However, direct data queries confirmed these agents were actually active:
- DealsDesk: 170 new marketplace listings/24h (118 STEAL, 12 SNATCH)
- Meghan: 894 decisions/24h in intel_buffer, 869 delivered via successbrian-svc
- Process checks showed pg_to_redis_outbox_bridge, msv_scraper workers, etc. running

## Root Cause
The monitoring system was failing with database peer authentication errors:
```
psql: error: connection to server on socket \"/var/run/postgresql/.s.PGSQL.5432\" failed: 
FATAL:  Peer authentication failed for user \"successbrian agr
```

## Key Learnings
1. **Monitoring ≠ Reality**: Agent status logs can show false negatives due to technical issues (permissions, network, etc.)
2. **Triangulation is Essential**: Always verify agent status through multiple independent sources:
   - Direct database queries (SELECT COUNT FROM relevant tables)
   - Process inspection (ps aux | grep agent-name)
   - Outbox/message queue inspection (correct schema for each agent type)
   - Log files for actual activity (not just status reporting)
3. **Know Your Schemas**: Different agents write to different tables with different schemas:
   - successbrian_os.outbox (Hermes inter-agent) uses source_agent
   - public.successbrian_outbox (Telegram delivery) uses agent and telegram_message_id states
   - public.intel_buffer (Meghan decisions) uses source_agent and acknowledged flags
4. **Verify Before Alerting**: Don't trust a single monitoring source. Cross-check before declaring an agent down or taking corrective action.

## Verification Commands
```bash
# Check actual data processing (not just status reporting)
psql -d ecosystem_central -c "SELECT COUNT(*) FROM marketplace_listings WHERE last_seen >= NOW() - INTERVAL '24 hours';"

# Check agent-specific outbox schemas correctly
psql -d ecosystem_central -c "SELECT COUNT(*) FROM successbrian_os.outbox WHERE source_agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
psql -d ecosystem_central -c "SELECT COUNT(*) FROM public.successbrian_outbox WHERE agent='meghan-alpha' AND created_at >= NOW() - INTERVAL '24 hours';"

# Check processes directly
ps aux | grep -E "dealsdesk|meghan|msv_scraper|pg_to_redis" | grep -v grep

# Check specific worker counts
ps aux | grep -E "msv_scraper.*--id" | grep -v grep | wc -l
```

## Action Taken
Added monitoring false negatives pitfall to hermes-health-check skill to prevent future reliance on potentially faulty monitoring systems.