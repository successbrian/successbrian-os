# People Unified → Ecosystem Central → Money Flow Integration Pattern

**Session:** Aug 23, 2026 — Full pipeline integration for TrafficStreemz + Oliabo launch

## Problem

Connect Brian's massive lead database (`people_unified.people` — 210M records, 615K with emails, 2.8M WhatsApp, 9 pipelines with 6.7M+ prospects) to the revenue tracking system (`ecosystem_central.money_flow`) and campaign infrastructure (`outreach_campaigns`, `outreach_activities`, `business_prospects`, `knowledge_bridge`).

## Architecture

```
people_unified (source of truth)
    ↓ Python sync (500 per pipeline)
ecosystem_central.staging_pipeline_prospects (temp table)
    ↓ business_prospects + prospect_contacts (FK requirement for outreach_activities)
ecosystem_central.business_prospects / prospect_contacts
    ↓ outreach_activities (FK to business_prospects.id)
ecosystem_central.outreach_activities → outreach_campaigns
    ↓ money_flow attribution (valid categories only)
ecosystem_central.money_flow
    ↓ knowledge_bridge (orchestrator → all agents)
AnythingLLM workspaces + agent knowledge
```

## Key Technical Details

### 1. Pipeline-to-System Mapping

```sql
-- ecosystem_central.pipeline_system_map (9 rows)
trafficstreemz           → trafficstreemz_platform     → aff_123 → trafficstreemz_affiliate
trafficstreemz_en        → trafficstreemz_platform     → aff_123 → trafficstreemz_affiliate
oliabo_edina             → oliabo_mlm                  → aff_456 → oliabo_personal_sales
oliabo_atlanta           → oliabo_mlm                  → aff_456 → oliabo_personal_sales
oliabo_nashville         → oliabo_mlm                  → aff_456 → oliabo_personal_sales
oliabo_zoom              → oliabo_mlm                  → aff_456 → oliabo_personal_sales
oliabo_zoom_active       → oliabo_mlm                  → aff_456 → oliabo_personal_sales
oliabo_fresno            → oliabo_mlm                  → aff_456 → oliabo_personal_sales
real_estate_ga_verified  → real_estate_investing       → aff_789 → re_lead_gen_service
```

**Only 3 valid money_flow categories result** (not 9) because Oliabo pipelines share the same category.

### 2. Foreign Key Chain (Critical)

`outreach_activities.prospect_id` → `business_prospects.id` (NOT people_unified person_id)

```python
# Must create business_prospects first
bp = await conn.execute("""
    INSERT INTO business_prospects (company_name, industry_sector, prospect_stage, source, ...)
    VALUES ($1, 'Network Marketing', 'suspect', pipeline_name, ...)
""", f"Pipeline Prospect {person_id}")

# Then prospect_contacts
await conn.execute("""
    INSERT INTO prospect_contacts (prospect_id, full_name, email, is_primary)
    VALUES ($1, $2, $3, TRUE)
""", bp_id, f"Prospect {person_id}", email)

# Then outreach_activities
await conn.execute("""
    INSERT INTO outreach_activities (campaign_id, prospect_id, activity_type, ...)
    VALUES ($1, $2, 'email', ...)
""", campaign_id, bp_id)
```

### 3. Campaign-to-Pipeline Mapping

```python
CAMPAIGN_TO_PIPELINE = {
    'trafficstreemz ght launch': 'trafficstreemz',
    'oliabo edina geographic campaign': 'oliabo_edina',
    'oliabo nashville': 'oliabo_nashville',
}
```

Case-insensitive keyword matching on campaign_name.

### 4. Money Flow Attribution (Valid Categories Only)

```sql
-- Uses CASE to map pipeline names to VALID money_flow categories
SELECT 
    CASE p.pipeline
        WHEN 'trafficstreemz' THEN 'trafficstreemz_affiliate'
        WHEN 'trafficstreemz_en' THEN 'trafficstreemz_affiliate'
        WHEN 'oliabo_edina' THEN 'oliabo_personal_sales'
        ...
    END as category,
    psm.default_affiliate_id as affiliate_id
FROM staging_pipeline_prospects p
JOIN pipeline_system_map psm ON psm.pipeline_name = p.pipeline
GROUP BY p.pipeline, psm.default_affiliate_id
```

**Constraint:** `money_flow.category` has CHECK constraint with 103 valid values — pipeline names must map to valid categories.

### 5. Knowledge Bridge Updates

```sql
-- Campaign launches → all agents
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency)
VALUES ('orchestrator', 'all', 'Campaign launched: ...', 'info');

-- System rollups → 9 specific agents
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency)
VALUES ('orchestrator', 'trafficstreemz', 'System update: ...', 'info');
-- ... repeat for cryptostreemz, contactflowcrm, gotbackup, oliabo-lead, 
--      real-estate-lead, trading-desk, monetization-specialist, meghan
```

## Verification Script

`/tmp/hermes-verify-full-integration.py` — validates all 8 checkpoints:
1. Multiple pipelines in staging (≥8)
2. Prospects synced (≥3000)
3. Business prospects created (≥400)
4. Prospect contacts linked
5. Outreach activities queued (≥20)
6. Money flow categories valid (==3)
7. Knowledge bridge populated (≥70)
8. Active campaigns (==2)

## Pitfalls Avoided

| Pitfall | Solution |
|---------|----------|
| LIMIT 5000 on combined query → only 1 pipeline | Query 500 per pipeline in loop |
| outreach_activities FK to business_prospects | Create business_prospects + prospect_contacts first |
| money_flow CHECK constraint violation | Use CASE to map to valid categories only |
| knowledge_bridge schema drift | Use `source_agent`, `target_agent`, `message`, `urgency` (not `source`, `target`, `content`, `metadata`) |
| Campaign name mismatch | Case-insensitive keyword mapping |

## Running the Integration

```bash
cd /home/successbrian
/home/successbrian/money_flow_api/venv/bin/python full_integration_final.py
```

Then verify:
```bash
/home/successbrian/money_flow_api/venv/bin/python /tmp/hermes-verify-full-integration.py
```

## Files

- **Integration script:** `/home/successbrian/full_integration_final.py` (452 lines)
- **Verification script:** `/tmp/hermes-verify-full-integration.py` (150 lines)
- **Staging table:** `ecosystem_central.staging_pipeline_prospects` (temp, recreated each run)
- **Mapping table:** `ecosystem_central.pipeline_system_map` (9 rows, persistent)