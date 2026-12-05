# Revenue Scan Template — Aug 30, 2026 (5:32 PM CT)

## Verified Working Setup

### Connection
Use `psql -d altair` for: `mlm_companies`, `content_ideas` (altair schema), `knowledge_bridge`.
Use `psql -d ecosystem_central` for: `marketplace_listings`, `deal_pipeline`, `crypto_intel_log`, `content_ideas` (public schema), `business_prospects`.

Local socket — no password needed:
```bash
psql -h /var/run/postgresql -U successbrian -d altair
psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```

### SQL File Approach (avoids shell quoting hell with INTERVAL)
Write SQL to a temp file and execute with `psql -f`:
```bash
psql -d <db> -f /tmp/scan_query.sql
```

---

## "Since Last Scan" Cutoff — USE KB TIMESTAMP, NOT fixed 6h

Query the last scan's timestamp from `altair.public.knowledge_bridge`:
```sql
-- Find when the last revenue scan ran
SELECT MAX(created_at) FROM public.knowledge_bridge 
WHERE source = 'altair_revenue_scan';
```
Then use that timestamp as the cutoff:
```sql
-- Marketplace
WHERE created_at > '<last_scan_timestamp>'

-- Deal pipeline  
WHERE created_at > '<last_scan_timestamp>' OR updated_at > '<last_scan_timestamp>'

-- Crypto (recency column is discovered_at)
WHERE discovered_at > '<last_scan_timestamp>'

-- MLM companies (recency is updated_at / created_at)
WHERE updated_at > '<last_scan_timestamp>' OR created_at > '<last_scan_timestamp>'

-- Content ideas (altair schema, recency is created_at)
WHERE created_at > '<last_scan_timestamp>'
```

---

## 1. marketplace_listings (ecosystem_central.public)

### Verified columns
```
id, source, source_id, title, price, price_text, url, condition, location,
category, subcategory, scraped_via, status, last_seen, created_at,
market_value, discount_pct, deal_tier, deal_flags(jsonb), body_text, 
body_fetched_at, city, ai_processed, ai_processed_at, deal_score(text), 
total_market_value, deal_notes
```

### Buy Score = (market_value / price) * 100  — NO stored buy_score column
```sql
SELECT source, source_id, LEFT(title,90), price, market_value,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score_pct,
       discount_pct, deal_tier, created_at
FROM public.marketplace_listings
WHERE status='active'
  AND price > 0 AND market_value > 0
  AND (market_value/price) > 2.0   -- Buy Score > 200%
  AND created_at > '<last_scan_timestamp>'
ORDER BY (market_value/price) DESC;
```

**IMPORTANT:** Do NOT use upper bound `market_value/price < 10.0` — it filters out
legitimate high-ratio listings (ebay_typo_sniper thermal plates at $5/$644 = 12880%).

### GPU search — WATCH FOR ACCESSORY FALSE POSITIVES
```sql
SELECT source, source_id, title, price, market_value, deal_tier, url
FROM public.marketplace_listings
WHERE status='active'
  AND (LOWER(title) LIKE '%a2000%' 
       OR LOWER(title) LIKE '%mi50%' 
       OR LOWER(title) LIKE '%v100%'
       OR LOWER(title) LIKE '%tesla m40%'
       OR LOWER(title) LIKE '%tesla k80%')
  AND created_at > '<last_scan_timestamp>'
ORDER BY created_at DESC;
```

**Accessory false positive patterns (exclude these):**
- "thermal copper plate" — NOT a GPU card, it's a heatsink plate
- "baffle strip" — NOT a GPU card, it's a cooling bracket
- "fan kit" / "bracket" / "mounting" — accessories, not cards
- "for graphics card" — indicates it's a PART for the card, not the card itself

ebay_typo_sniper generates these accessory false positives. Always read the full title.

### 2026-08-30 evening scan findings
- 3 new listings with buy_score > 200%:
  1. Tesla M40 GPU (heatsink only) — $39.99, MV $196, buy_score 490%, STEAL
  2. RTX A2000 Thermal Copper Plate — $5, MV $644, buy_score 12880%, SNATCH (❌ accessory)
  3. RTX A2000 Baffle Strip — $28.40, MV $350, buy_score 1232%, SNATCH (❌ accessory)
- No actual MI50, V100, or A2000 GPU cards found
- jawa.gg: 0 new listings since 12:07 PM scan
- ebay_typo_sniper: 3 new listings at 13:32:09

---

## 2. deal_pipeline (ecosystem_central.public) — DIDS ENGINE

### Verified columns
```
deal_id(uuid), source_platform, external_listing_id, title, status, tier,
dids_score(numeric), acquisition_cost, estimated_resale, actual_resale, 
fl_cogs(numeric, default 0), metadata(jsonb), created_at, updated_at
```

### Status enum values (9 total)
`DISCOVERED | GRADED | RESERVED | ACQUIRED | IN_REPAIR | LISTED | SOLD | SETTLED | SCRAPPED`
Only `GRADED` and `SCRAPPED` have data.

### DIDS grading verification
```sql
SELECT status, 
       COUNT(*) FILTER (WHERE dids_score>0) AS scored,
       COUNT(*) AS total,
       ROUND(AVG(dids_score),2) AS avg_dids_score
FROM public.deal_pipeline 
GROUP BY status;
```

### New deals since last scan
```sql
SELECT deal_id, source_platform, LEFT(title,80), status, tier, dids_score,
       acquisition_cost, estimated_resale,
       (estimated_resale - acquisition_cost - fl_cogs) AS profit,
       created_at
FROM public.deal_pipeline
WHERE created_at > '<last_scan_timestamp>'
ORDER BY created_at DESC LIMIT 10;
```

### 2026-08-30 evening scan findings
- 0 new deals since 12:07 PM scan
- 0 deals updated since 12:07 PM scan
- DIDS engine IS wired: 2,502 GRADED + 5,042 SCRAPPED
- 2,459 with dids_score > 0, avg dids_score 56.16
- No DISCOVERED status deals (pipeline goes GRADED → SCRAPPED at ingest)

---

## 3. crypto_intel_log (ecosystem_central.public)

### Verified columns
```
id, source_url, source_name, project_name, influencer_name, intel_type,
severity, summary, raw_text, entities(jsonb), discovered_at, processed,
knowledge_bridge_id, created_at
```

### Recency column: `discovered_at` (NOT created_at)
### intel_type values: social_signal, new_launch, collapse_warning, exit_scam, 
reboot, arrest, fraud_warning, regulatory_action, promoter_activity, 
wallet_movement, social_signal, competitor_intel, general

### Scan query
```sql
SELECT id, intel_type, severity, source_name, project_name, influencer_name,
       LEFT(summary,150), discovered_at
FROM public.crypto_intel_log
WHERE discovered_at > '<last_scan_timestamp>'
  AND intel_type != 'social_signal'   -- exclude CoinGecko trending noise
ORDER BY discovered_at DESC LIMIT 15;
```

### 2026-08-30 evening scan findings
- 360 entries in last 24h, ALL social_signal (CoinGecko trending, info severity)
- 0 new entries since 12:07 PM scan (non-social_signal)
- 0 unprocessed entries
- 0 scam alerts, 0 new launches, 0 influencer movements
- Only push to KB on intel_type in (collapse_warning, promoter_activity, exit_scam, 
  fraud_warning, regulatory_action, new_launch) with severity critical/high

---

## 4. mlm_companies (altair.altair.schema)

**EXISTS at `altair.mlm_companies`** — verified by \d on Aug 30 17:32 CT.

### Verified columns
```
id, name, status, founders(text[]), website, founded_date, collapsed_date,
source_urls(jsonb), scam_type, behindmlm_url, businessforhome_url,
last_scraped_at, created_at, updated_at
```

**NO `business_model` column** — pitfall #13's claim is WRONG.

### Recency: `updated_at` and `created_at`

### Scan query
```sql
-- New companies since last scan
SELECT id, name, status, scam_type, founded_date, created_at, updated_at
FROM altair.mlm_companies
WHERE created_at > '<last_scan_timestamp>'
ORDER BY created_at DESC;

-- Updated companies since last scan
SELECT id, name, status, created_at, updated_at
FROM altair.mlm_companies
WHERE updated_at > '<last_scan_timestamp>'
ORDER BY updated_at DESC;

-- Status changes (risky statuses)
SELECT id, name, status, scam_type, updated_at
FROM altair.mlm_companies
WHERE status IN ('collapsed','exit_scam','ponzi','legal_action',
                 'regulation_warning','pyramid','ponzi_reboot','click_button_ponzi')
  AND updated_at > '<last_scan_timestamp - 48h>'
ORDER BY updated_at DESC;
```

### 2026-08-30 evening scan findings
- 0 new companies in 24h
- 0 updated in 24h
- 0 status changes in 48h
- All data last updated Aug 13 08:30 (17 days stale — scraper inactive)
- Breakdown: 360 ponzi, 353 active, 106 regulation_warning, 68 legal_action,
  33 collapsed, 10 pyramid, 4 ponzi_reboot, 2 click_button_ponzi, 1 exit_scam

---

## 5. content_ideas

**Two tables exist (same name, different schemas):**

### ecosystem_central.public.content_ideas
Columns: `id, source_agent, target_agent, stream_category, idea_type, title, hook,
key_points(text[]), data_evidence, priority, status, suggested_at, assigned_at,
published_at, published_url, notes, original_source_agent, contributing_agents(text[]),
contribution_log(jsonb), raw_dump, source_url, source_type, evidence_ref,
is_raw_dump, quick_tags(text[]), rejection_reason, developed_by_agent`

**NO seo_* columns** — pitfall #13's claim is WRONG.

### altair.content_ideas (pipeline status table)
Columns: `title, category, priority, status, deal_data(jsonb)`

### Scan query (use ecosystem_central.public.content_ideas)
```sql
SELECT id, source_agent, target_agent, stream_category, idea_type, 
       LEFT(title,80) as title, priority, status, suggested_at
FROM public.content_ideas
WHERE suggested_at > '<last_scan_timestamp>'  
  OR created_at > '<last_scan_timestamp>'
ORDER BY suggested_at DESC LIMIT 15;
```

### 2026-08-30 evening scan findings
- 0 new content ideas since 12:07 PM scan
- 19 high-priority ideas, all "suggested", none published
- Most recent: Aug 26 (DDR5 SODIMM 509% ROI, 1208% ROI SK hynix RAM)

---

## knowledge_bridge — ACTUAL VERIFIED TARGET

**Table: `altair.public.knowledge_bridge`**
Columns: `id, target, source, message, created_at`

NOT `ecosystem_central.public.knowledge_bridge` (skill's pitfall #20 is WRONG).
NOT `llm_trainer.altair.knowledge_bridge` (skill's pitfall #6 is WRONG).

Both the 12:07 PM scan and the 17:32 scan wrote here successfully.
Use `source='altair_revenue_scan'`, `target='dealsdesk'` (or 'brian', 'content-monolith').

```sql
INSERT INTO public.knowledge_bridge (source, target, message)
VALUES ('altair_revenue_scan', 'dealsdesk', '<BRIEF message>');
```

Via psql: `psql -d altair -c "INSERT INTO public.knowledge_bridge (source, target, message) VALUES ('altair_revenue_scan', 'dealsdesk', '...');"`

---

## Report format delivered to Brian
Final response = concise bullet findings per table. No send_message.
Net dollar impact line at end. KB ids pushed.