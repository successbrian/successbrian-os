# Phase 4 Consolidation Patterns (Sep 14 2026)

## Shared Integration Layers Across 6 Initiatives

| Layer | Initiatives Using | Consolidation Status |
|-------|-------------------|---------------------|
| n8n Workflow Layer | Revenue (23), Content (24), Affiliate (26), Vibe (28) | Spec generator shared (Content + Vibe) |
| Systeme.io + ClientForce CRM | Revenue (23), Content (24), Affiliate (26), Vibe (28) | Single webhook router with source tags |
| Tracking/Attribution (port 8090) | Revenue (23), Content (24), Affiliate (26), Vibe (28) | Single analytics ingestion service |
| Affiliate Program Registry | Revenue (23), Content (24), Affiliate (26), Vibe (28) | blog_manager.affiliate_programs (single source) |
| Content Generation Pipeline | Revenue (23), Content (24), Affiliate (26), Social (25) | Parameterized Shakespeare Voice + writer worker |
| Worker Type Pool | All 6 | delegation_worker_types (16 types) |
| Database Schemas | All 6 | blog_manager, money_flow, lead_tracking, people_unified, ecosystem_central |

## Cross-Database Integration Map

```
intel_hub_prod → blog_manager.ideas + altair.content_queue (Goal 1679)
lead_scraper.oliabo_leads + Got Backup + Neumi + Le-Vel → people_unified.campaign_targets (Goal 1680)
enrichment.enrichment_sessions + holehe_progress → auto-alert + auto-restart (Goal 1681)
```

## 3 New Consolidation Tasks (Goals 1679-1681)

1. **Unified Intel → Content Pipeline** (Content 24 + Revenue 23) — Goal 1679
   - Daily cron: intel_hub_prod high-signal → blog_manager.ideas + content_queue
   
2. **Unified Lead Pool** (Revenue 23 + Social 25) — Goal 1680
   - Merge lead_scraper.oliabo_leads + Got Backup + Neumi + Le-Vel into people_unified.campaign_targets
   
3. **Enrichment Health Dashboard** (Hygiene 27) — Goal 1681
   - Monitor enrichment.enrichment_sessions + holehe_progress → auto-alert + auto-restart via sbos-autonomous-executor

## Quick Wins Implemented

1. **Spec Generator n8n Workflow** (Content 1674 + Vibe 1674 share one)
2. **CRM Webhook Router** (single handler, source tag routing)
3. **Analytics Ingestion** (port 8090 → CTE to all 3 tracking tables)
4. **Content Factory Parameterization** (one writer worker, multiple outputs)

## SBOS Graph Topology Verified

- 6 initiative nodes in public.graph_nodes (using 'operation' kind)
- 8 edges (feeds/monetizes) in public.graph_edges
- Full topology: Revenue→Content→Social→Affiliate→monetizes→Revenue, Hygiene feeds Revenue+Content, Vibe feeds Content+monetizes via Affiliate