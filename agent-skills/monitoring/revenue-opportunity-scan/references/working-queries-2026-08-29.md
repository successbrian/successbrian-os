# Working Queries — 2026-08-29 08:47 CT Scan (Canonical Map CORRECTED)

## CRITICAL: Tables That DO NOT EXIST (verified by to_regclass + \d)
- `ecosystem_central.public.deal_pipeline` — **MISSING** (no deal tables in leads_db either)
- `ecosystem_central.public.crypto_intel_log` — **MISSING** (no crypto/intel tables in leads_db)
- `altair.altair.mlm_companies` — **MISSING** (only `people_unified.people.mlm_affiliations` exists: 10 rows, all Sipology)
- `llm_trainer.altair.content_ideas` — **MISSING** (only `leads_db.public.content_queue` exists: 2 playbook pages)

## Verified EXISTING Tables for This Scan

### marketplace_listings — Buy Score > 200% (ecosystem_central)
```sql
SELECT id, title, price, market_value,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score,
       flip_score, deal_tier, confidence_score,
       high_value_parts, strategic_tags, url, seller,
       days_on_market, created_at, status
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0 AND (market_value / price) < 10.0
  AND COALESCE(source,'') <> 'jawa.gg'
  AND COALESCE(deal_flags->>'graded_by','') NOT IN ('category_fallback','deal_desk_4hr')
  AND status = 'active'
ORDER BY buy_score DESC;
```

### marketplace_listings — GPU mispricing (MI50/V100/A2000) (ecosystem_central)
```sql
-- Uses title ILIKE since parsed_specs->>'gpu_model' not reliably populated
SELECT id, title, price, market_value, flip_score, deal_tier, url, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND title ILIKE ANY(ARRAY['%MI50%', '%V100%', '%A2000%', '%A100%', '%H100%'])
  AND status = 'active'
ORDER BY created_at DESC;
```
**Result Aug 29:** 8x RTX A2000 12GB ($320-499, market $384-655, tiers GOOD→EXCELLENT, flip_score=0). **0 MI50 / 0 V100**.

### crypto_intel_log — SKIP (TABLE MISSING)
No crypto/intel tables exist in any DB. Report as CRITICAL infrastructure gap.

### mlm_companies — SKIP (TABLE MISSING)
Only `people_unified.people.mlm_affiliations` exists (10 rows, all Sipology IG followers, Jun 2026). Report as CRITICAL — zero actionable MLM target list.

### content_ideas — SKIP (TABLE MISSING)
Only `leads_db.public.content_queue` exists (2 rows, 'pending_review' playbook pages). Report as CRITICAL — zero SEO pipeline.

### agent_dreams — NEW REQUIRED SOURCE (people_unified.altair.agent_dreams)
```sql
SELECT id, from_agent, category, title, dream_summary, dream_findings,
       hard_questions, money_ideas, flags_for_human, created_at
FROM altair.agent_dreams
WHERE created_at >= '<cutoff>'
ORDER BY created_at DESC;
```
**Result Aug 29:** 3 dreams (lead-enricher 08:29, gotbackup 08:01, altair 08:10/08:12) revealing:
- DeepSeek kill switch ACTIVE (-$0.35 → 402 errors fleet-wide, 14 profiles missing fallback)
- MSV poisoning 8,556 breach emails/day, 10,329 contacts with >10 emails, no name-match gate
- GotBackup convert engine DEAD (363 leads, 95K phones/31K emails, 16 days $0)

## knowledge_bridge Push — ACTUAL Working Schema (ecosystem_central.public.knowledge_bridge)
```sql
-- Columns: id, sender, source_agent, target, target_agent, subject, message, urgency, body, created_at, read_at
-- NOT llm_trainer.altair.knowledge_bridge (different schema) nor ecosystem_central.altair.knowledge_bridge (Meghan bridge)
INSERT INTO public.knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES
  ('altair', 'gotbackup',
   'agent_dreams reveal: GotBackup 363 leads, 95k phones/31k emails in DB, 16 days $0 revenue — convert engine dead. NPs = 128+/363 (HIPAA risk, per-diem, no backup). Action: Rebuild lead list JOIN phone/email (1 JOIN), human dials 5/day, ship lead-magnet funnel (proven port 8091). Est $37/mo M1 → $300/mo M3.',
   'critical', NOW()),
  ('altair', 'all',
   'agent_dreams reveal: DeepSeek fleet kill switch ACTIVE (-$0.35 balance), 14 profiles missing fallback_providers. Meghan CEO, social-media-architect, 5 oliabo, mavity, dealdesk, onetrade, vault-reader. Vera fallback WORKED 08:18 (kilocode/nvidia/nemotron-3-super-120b-a12b:free). Action: Deploy kilocode/openrouter fallback to all 14 profiles TODAY.',
   'critical', NOW()),
  ('altair', 'lead-enricher',
   'agent_dreams reveal: MSV poisoning 8,556 breach-dump emails/day into 10,329 contacts — name-match gate MISSING. 65,828 MSV lookups/24h rejected Invalid name (restaurant names). 80,646 Vera restaurant blocks. Action: Add mandatory first+last name validation before MSV writes to people.emails. Est $15K/mo recovered lead quality.',
   'critical', NOW()),
  ('altair', 'dealsdesk',
   'marketplace_listings: 8x RTX A2000 12GB active (GOOD→EXCELLENT), 0 MI50/V100. $320-499 (market $384-655). 1,517 active total, 1,119 new active/24h. Action: Price A2000 comps; buy < $350 for 12GB = $150-300/unit flip. Est $1.2-2.4K/mo if 8-12 units.',
   'high', NOW()),
  ('altair', 'oliabo-lead',
   'altair.mlm_companies MISSING — MLM data only in people.mlm_affiliations (10 rows, all Sipology, Jun 2026). Zero actionable MLM company intel. Action: Populate altair.mlm_companies with target companies (Neumi, Le-Vel, GotBackup) + comp plans + distributor counts.',
   'high', NOW()),
  ('altair', 'content-team',
   'content_ideas table MISSING — only content_queue (2 pending playbook pages). Zero keyword research, zero SEO pipeline. Action: Create content_ideas table with keyword, volume, competition, priority. Seed from SearXNG/Gemini.',
   'high', NOW()),
  ('altair', 'all',
   'deal_pipeline table MISSING from leads_db. No deal tables at all. DIDS grading engine cannot be wired. Action: DealsDesk create deal_pipeline schema or confirm alternate location.',
   'critical', NOW()),
  ('altair', 'all',
   'crypto_intel_log table MISSING from leads_db. No crypto/intel tables. Action: Build crypto_intel_log schema or confirm alternate location.',
   'high', NOW());
```

## Cutoff Calculation (CT timezone, -05)
```bash
# Scan at 6am  -> cutoff = today 00:00:00-05 (midnight)
# Scan at noon -> cutoff = today 06:00:00-05
# Scan at 6pm  -> cutoff = today 12:00:00-05
# Scan at 12am -> cutoff = today 18:00:00-05
TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S%z'
```

## Session Results (2026-08-29 08:47 CT)
| Table | Status | Findings | KB Pushed |
|-------|--------|----------|-----------|
| marketplace_listings | EXISTS | 8x A2000 12GB, 0 MI50/V100, 1.1K new active/24h | 1 (id 721) |
| deal_pipeline (DIDS) | **MISSING** | Table does not exist — blocking DIDS | 1 (id 722) |
| crypto_intel_log | **MISSING** | Table does not exist — no crypto intel | 1 (id 723) |
| mlm_companies | **MISSING** | Table does not exist — only 10 Sipology rows in people.mlm_affiliations | 1 (id 724) |
| content_ideas | **MISSING** | Table does not exist — only 2 playbook pages in content_queue | 1 (id 725) |
| agent_dreams | EXISTS (NEW) | 3 dreams: DeepSeek kill, MSV poisoning, GotBackup dead | 3 (ids 726-728) |

**Total KBs pushed:** 8 (ids 721-728)

**Net dollar impact findings:**
- A2000 flips: $1.2-2.4K/mo potential
- GotBackup convert fix: $37/mo → $300/mo by M3
- MSV name-match gate fix: $15K/mo recovered lead quality
- DeepSeek fallback rollout: prevents 50%+ fleet capacity loss
- Missing tables: 4 revenue pipelines blocked (DIDS, crypto, MLM, content)