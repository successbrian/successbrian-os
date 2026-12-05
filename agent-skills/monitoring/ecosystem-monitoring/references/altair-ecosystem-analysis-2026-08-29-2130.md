# :30 Ecosystem Analysis — 21:30 CDT, Aug 29, 2026

## Key Commands Run
```bash
# Outbox query (ecosystem_central.public.successbrian_outbox, NOT leads_db)
psql -d ecosystem_central -c "SELECT agent, COUNT(*) as msgs_24h, MAX(created_at) as last_created FROM public.successbrian_outbox WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY agent ORDER BY msgs_24h DESC;"

# marketplace_listings volume
psql -d ecosystem_central -c "SELECT COUNT(*) as cnt, MAX(created_at) as last_ts FROM marketplace_listings;"
psql -d ecosystem_central -c "SELECT COUNT(*) as finds_today FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '24 hours';"
psql -d ecosystem_central -c "SELECT deal_tier, COUNT(*) FROM marketplace_listings WHERE created_at > NOW() - INTERVAL '24 hours' GROUP BY deal_tier ORDER BY cnt DESC;"

# Agent journal for rate-limit detection
journalctl -u dealsdesk-agent.service --since "1 hour ago" --no-pager -n 20

# Service status
systemctl is-active successbrian-svc.service dealsdesk-agent.service meghan-alpha.service meghan-alpha-kilocode.service anythingllm.service

# Resources
df -h / /home /tmp; free -h; uptime; nproc  # 16 cores
```

## Numbers
- **DealsDesk outbox**: 2 messages in 24h (daily report + snipe)
- **marketplace_listings**: 37,335 total, **840 in 24h**, last write 21:12:43
- **eBay sources**: eBay Browse API 498 + ebay 38 + eBay 2 = 538 eBay finds
- **STEAL-tier**: 24 (was 0 at 13:33 daily report — async classification lag)
- **deal_tier values**: MARGINAL(380), DROPPED(276), GOOD_DEAL(66), GREAT_DEAL(32), SNATCH(29), EXCELLENT_DEAL(26), STEAL(24), DEAL(7)
- **successbrian_outbox**: 20,770 rows, ALL delivered (0 unsent, 0 queued-to-redis)
- **meghan-alpha**: 8,641 messages in 24h, all delivered, last at 21:31:00
- **AnythingLLM**: HTTP 200 on /api/v1/server-urls, 0.008s
- **Disk**: 83% (300G free on 1.8T)
- **Memory**: 90G total, 77G available (12G used)
- **Load avg**: 10.74, 10.26, 11.94 on 16 cores (~67%)
- **Redis**: PONG

## Issue Detected
**DealsDesk rate-limited by eBay API** — journal shows "Rate limited — will retry next cycle" + "New: 0 | Total hits: 0 | Scanned: 23" repeatedly. Last eBay data write at 09:42 (Browse API). Agent is alive but producing 0 new eBay finds. eBay-side 429, not fixable by restart. Escalated to Brian as priority=1 + Q1.

## Questions for Brian (pushed as priority=3)
1. eBay rate-limit fix: rotate API credential vs extend backoff delays (30s→120s)?
2. deal_tier async classification timing: should daily production report wait for classification before reporting steal/insane counts?

## Service Status (all active)
- a2a-agent-bridge.service — active
- anythingllm.service — active
- deals-api.service — active (PID 46843, 2 days uptime)
- dealsdesk-agent.service — active
- lyra-pipeline-monitor.service — active
- meghan-alpha-kilocode.service — active
- meghan-alpha.service — active
- successbrian-os-aggregator.service — active
- successbrian-os-ingester.service — active
- successbrian-svc.service — active (PID 46429)
