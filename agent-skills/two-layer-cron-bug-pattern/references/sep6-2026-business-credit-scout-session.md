# Sep 6, 2026 Business Credit Scout Session Learnings

## Key Findings

### 1. DeepSeek API Balance Critical
- Balance went NEGATIVE (−$0.35 @ 22:40 UTC)
- Confirmed hard stop for enrichment (not just forecast)
- Balance-check fix deployed: scripts/check-deepseek-balance.sh corrected config path
- Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks)

### 2. Two-Layer Cron Bug Pattern Confirmed Fleet-Wide
- **Layer 1**: Scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm)
- **Layer 2**: Followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking)
- Any agent with "healthy but silent" cron must check BOTH layers

### 3. Data Quality Issues
- 115 people records from scout sources have NULL occupation (blocks targeted enrichment routing)
- 10 stale leads (>3d in new/empty status) need triage (bump/reassign/mark-cold)
- 1,155 Oliabo leads missing emails (Vera enrichment backlog = single biggest revenue unblock)

### 4. Prospecting Results
- **Mastodon prospecting WORKS for niche verticals**: Confirmed 10 real EVOO prospects via federated search
- Only working B2B channel out of multiple tested — replicate across professional verticals

### 5. System Health
- Disk pressure relieved: 73% usage (484G free, improved from 89% AM)
- Load 19.63 (down from 54.84)
- /tmp ~129G unaccounted — investigate cleanup

### 6. Business Credit Scout Specific Results
- Successfully deployed scout_credit_clone31.py
- Found 10 new business credit prospects from fresh verticals:
  - Mobile notary signing agent
  - Process server legal courier  
  - Mobile windshield repair
  - Mobile pet grooming
  - Mobile bike repair
  - Mobile tire service
  - Pool cleaning maintenance
  - Window cleaning business
  - Pressure washing business
  - Christmas light installation
  - Snow removal business
  - Septic tank pumping
  - Portable toilet rental
  - Dumpster rental business
  - Equipment rental business
  - Tool rental business
  - Party equipment rental
  - Tent rental business
  - Audio visual rental
  - Photo booth rental
  - Bounce house rental
  - Popcorn machine rental
  - Food truck POS
  - Ice cream truck business
  - Coffee cart business
  - Mobile barista
  - Mobile bartender
  - Mobile mixologist

## Verification Commands Run
```bash
# Verify inserts
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT id, first_name, last_name, status FROM people.people WHERE source='credit-scout' AND id >= 288723111 ORDER BY id;"

# Verify emails
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "SELECT p.id, p.first_name, p.last_name, e.email FROM people.people p JOIN people.emails e ON p.id = e.person_id WHERE p.source='credit-scout' AND p.id >= 288723111 ORDER BY p.id;"
```

## Next Steps
1. Run DeepSeek balance check before any enrichment cycles
2. Address NULL occupation field at ingestion (add NOT NULL + default 'unknown')
3. Triage stale leads (>3d in new/empty status)
4. Prioritize Vera enrichment backlog for Oliabo leads
5. Expand Mastodon prospecting to other professional verticals
6. Continue GitHub repo clone mining for business credit prospects (clone32+)