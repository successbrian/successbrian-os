# DealsDesk Pipeline Health Diagnostics

Quick diagnostic queries for assessing DealsDesk pipeline state. Run against `ecosystem_central` PostgreSQL database (`psql -h 127.0.0.1 -U postgres -d ecosystem_central`).

## Two-System Architecture Alert

DealsDesk has TWO parallel data systems — always check BOTH:

| System | Table | Grading | Status |
|--------|-------|---------|--------|
| Marketplace (scrapers) | `public.marketplace_listings` | `deal_evaluations` table → `deal_tier`/`deal_score` | **Working** |
| Deal Pipeline (workflow) | `public.deal_pipeline` | `dids_score` column → DISCOVERED→GRADED | **Often disconnected** |
| CRM Pipeline | `dealsdesk.deal_pipeline` | stage: new/contacted/negotiating/won/lost | **Separate** |

Key insight: `deal_evaluations.listing_id` FK → `marketplace_listings.id`, NOT → `deal_pipeline.deal_id`. These are structurally separate. A healthy "graded" marketplace does NOT mean the deal_pipeline is healthy.

## Critical Health Queries

### 1. Pipeline Freeze Check (always run first)
```sql
SELECT status, COUNT(*) as count,
       ROUND(AVG(COALESCE(dids_score,0))::numeric, 2) as avg_dids,
       ROUND(AVG(COALESCE(acquisition_cost,0))::numeric, 0) as avg_cost
FROM public.deal_pipeline 
GROUP BY status;
```
**RED FLAG:** All DISCOVERED with `avg_dids = 0.00` → DIDS grading engine never ran. Pipeline frozen.

### 2. State Transition Audit
```sql
SELECT COUNT(*) FROM deal_state_transitions;
```
**RED FLAG:** 0 rows → no deal has ever changed status. Pipeline is entirely static.

### 3. Marketplace Status Breakdown
```sql
SELECT status, COUNT(*) as count,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) as pct
FROM marketplace_listings 
GROUP BY status 
ORDER BY COUNT(*) DESC;
```
**HEALTHY:** >10% active, <85% dead/dropped. **BLOAT:** >85% dead/dropped.

### 4. Active Velocity (last 24h)
```sql
SELECT COUNT(*) FILTER (WHERE status='active') as total_active,
       COUNT(*) FILTER (WHERE status='active' AND last_seen >= NOW() - INTERVAL '24 hours') as active_24h,
       COUNT(*) FILTER (WHERE created_at >= NOW() - INTERVAL '24 hours') as new_24h
FROM marketplace_listings;
```
**HEALTHY:** new_24h > 500/day.

### 5. Grading Coverage (marketplace side)
```sql
SELECT COUNT(*) as total_active,
       COUNT(*) FILTER (WHERE deal_tier IS NOT NULL) as has_tier,
       COUNT(*) FILTER (WHERE deal_score IS NOT NULL) as has_score,
       COUNT(*) FILTER (WHERE ai_processed = true) as ai_processed
FROM marketplace_listings 
WHERE status='active';
```
**HEALTHY:** >80% have deal_tier, >50% have deal_score.

### 6. Deal Tier Normalization Check
```sql
SELECT deal_tier, COUNT(*) FROM marketplace_listings 
WHERE status='active' AND deal_tier IS NOT NULL
GROUP BY deal_tier ORDER BY COUNT(*) DESC;
```
**RED FLAG:** >5 distinct values, case-duplicates ("Steal"/"STEAL", "Good"/"GOOD") → normalization needed before DIDS pass.

### 7. Source Velocity (which scrapers are working)
```sql
SELECT source, COUNT(*) as active_count,
       MAX(last_seen) as last_seen
FROM marketplace_listings
WHERE status='active'
GROUP BY source
ORDER BY COUNT(*) DESC;
```

### 8. DIDS Wiring Verification
```sql
-- Check if INSERT trigger exists on deal_pipeline
SELECT tgname FROM pg_trigger 
WHERE tgrelid = 'public.deal_pipeline'::regclass;

-- Check if any deals have been graded since last check
SELECT COUNT(*) FROM public.deal_pipeline WHERE dids_score > 0;
```

### 9. Service Status
```bash
systemctl status dealsdesk-agent.service --no-pager
systemctl status dealsdesk-pipeline.service --no-pager
systemctl --user status hermes-gateway-dealsdesk.service --no-pager
```

### 10. Bulk Import Detection
```sql
SELECT DATE(created_at) as day, COUNT(*) as count
FROM public.deal_pipeline
WHERE status = 'DISCOVERED'
GROUP BY DATE(created_at)
ORDER BY COUNT(*) DESC
LIMIT 10;
```
**RED FLAG:** Single day with 7,000+ entries → bulk import, likely unevaluated.

## Quick Diagnosis Checklist

When called to check DealsDesk health, run in this order:
1. [ ] Query #1 — pipeline freeze?
2. [ ] Query #2 — any transitions?
3. [ ] Query #3 — marketplace bloat?
4. [ ] Query #4 — active velocity?
5. [ ] Query #5 — grading coverage?
6. [ ] Query #8 — DIDS wiring?
7. [ ] Query #9 — services running?
8. [ ] Query #10 — bulk import detected?

If #1 shows all dids_score=0 AND #2 shows 0 transitions AND #5 shows healthy grading → **two-system disconnect confirmed.** Fix: wire DIDS to deal_pipeline, run batch pass.
