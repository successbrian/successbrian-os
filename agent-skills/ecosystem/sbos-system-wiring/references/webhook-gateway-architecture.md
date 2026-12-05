# SBOS Universal Webhook Gateway — Architecture Reference

## Overview
Single ingress for all external webhooks with declarative routing to n8n, internal handlers, A2A, knowledge_bridge, HWQ.

## Database Schema
- `webhook_sources` — 7 default sources (dealsdesk, github, stripe, telegram, email, n8n, generic)
- `webhook_routes` — Declarative rules with JSONPath matching, priority-based routing
- `webhook_events` — Immutable event log with idempotency keys
- `webhook_dispatch_log` — Full audit trail of every dispatch
- `webhook_sync_state` — Polling checkpoints for non-webhook sources
- `financial_blockers` extended with `dealsdesk_listing_id`, `dealsdesk_grade`, `webhook_event_id`
- `revenue_events` / `revenue_velocity` — Revenue velocity tracking

## Routing Rules (4 DealsDesk routes configured)
| Priority | Trigger | Actions |
|----------|---------|---------|
| 100 | deal.graded grade A/A+ | n8n workflow + knowledge_bridge alert + create_financial_blocker |
| 90 | vision.analyzed GPU detected | knowledge_bridge alert + create_financial_blocker |
| 80 | deal.sold | update_revenue_velocity + n8n post-sale + knowledge_bridge |
| 50 | pipeline.stalled | HWQ task + knowledge_bridge |

## Gateway Deployment Target
Node Echo (FastAPI on port 8080 + n8n on 5678 + PostgreSQL + Redis)

## Key Design Decisions
- Single entry point: `POST /webhook/{source}` with HMAC verification per source
- Raw payload persisted before routing (audit + replay)
- 202 Accepted immediately (async processing via background tasks)
- Rules stored in DB — no code deploy for new routes
- n8n handles complex workflows; gateway handles fast-path internal handlers
- Idempotency keys from source headers (X-Delivery-ID) or payload