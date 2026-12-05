# Webhook Gateway Architecture

## 5 Tables
- `webhook_sources` — 7 configured (DealsDesk, GitHub, Stripe, Telegram, Email, n8n, Generic)
- `webhook_routes` — declarative routing rules (priority ordered)
- `webhook_events` — immutable event log
- `webhook_dispatch_log` — audit trail
- `webhook_sync_state` — polling checkpoints

## 5-Phase Deployment
1. Foundation: Tables, columns, webhook endpoints
2. Push: Webhook handlers, end-to-end test
3. Pull/Sync: 4 cron jobs, reconciliation
4. Revenue: Velocity tracking, dashboard API
5. Bidirectional: Hardware needs push, priority sync

## Handlers
PostgreSQL functions that process events → money_flow, knowledge_bridge, A2A

## Example Routes
| Route | Source | Priority | Actions |
|-------|--------|----------|---------|
| dealsdesk-high-grade | dealsdesk | 100 | n8n + alert + financial_blocker |
| dealsdesk-vision-gpu | dealsdesk | 90 | alert + financial_blocker |
| dealsdesk-sale-closed | dealsdesk | 80 | revenue + n8n + alert |
| content-published-revenue | n8n | 100 | money_flow + knowledge_bridge + A2A |