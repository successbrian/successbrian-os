# People Unified → Ecosystem Central → Money Flow Integration (Aug 23, 2026)

**Session:** Full pipeline integration for TrafficStreemz + Oliabo launch

## What This Covers

The bridge between `people_unified.pipelines` (CRM pipeline memberships) and `ecosystem_central` revenue/campaign infrastructure:

```
people_unified.people (210M) + people.pipelines (9 pipelines, 6.7M+ prospects)
    ↓ Python sync (500 per pipeline, balanced)
ecosystem_central.staging_pipeline_prospects (temp table, 4,000 rows)
    ↓ business_prospects + prospect_contacts (FK chain for outreach_activities)
ecosystem_central.business_prospects / prospect_contacts
    ↓ outreach_activities (FK to business_prospects.id)
ecosystem_central.outreach_activities → outreach_campaigns
    ↓ money_flow attribution (valid categories only)
ecosystem_central.money_flow
    ↓ knowledge_bridge (orchestrator → all agents)
AnythingLLM workspaces + agent knowledge
```

## Pipeline System Map (ecosystem_central.pipeline_system_map)

| Pipeline | System | Affiliate | money_flow Category |
|----------|--------|-----------|---------------------|
| trafficstreemz | trafficstreemz_platform | aff_123 | trafficstreemz_affiliate |
| trafficstreemz_en | trafficstreemz_platform | aff_123 | trafficstreemz_affiliate |
| oliabo_edina | oliabo_mlm | aff_456 | oliabo_personal_sales |
| oliabo_atlanta | oliabo_mlm | aff_456 | oliabo_personal_sales |
| oliabo_nashville | oliabo_mlm | aff_456 | oliabo_personal_sales |
| oliabo_zoom | oliabo_mlm | aff_456 | oliabo_personal_sales |
| oliabo_zoom_active | oliabo_mlm | aff_456 | oliabo_personal_sales |
| oliabo_fresno | oliabo_mlm | aff_456 | oliabo_personal_sales |
| real_estate_ga_verified | real_estate_investing | aff_789 | re_lead_gen_service |

**Key insight:** 9 pipelines → 3 money_flow categories (Oliabo pipelines share category).

## Campaign-to-Pipeline Mapping

```python
CAMPAIGN_TO_PIPELINE = {
    'trafficstreemz ght launch': 'trafficstreemz',
    'oliabo edina geographic campaign': 'oliabo_edina',
    'oliabo nashville': 'oliabo_nashville',
}
```

Case-insensitive keyword matching on `outreach_campaigns.campaign_name`.

## Foreign Key Chain (Critical)

`outreach_activities.prospect_id` → `business_prospects.id` (NOT people_unified person_id)

```python
# 1. Create business_prospects
bp_id = await conn.fetchval("""
    INSERT INTO business_prospects (company_name, industry_sector, prospect_stage, source, ...)
    VALUES ($1, 'Network Marketing', 'suspect', pipeline_name, ...)
    RETURNING id
""", f"Pipeline Prospect {person_id}")

# 2. Create prospect_contacts
await conn.execute("""
    INSERT INTO prospect_contacts (prospect_id, full_name, email, is_primary)
    VALUES ($1, $2, $3, TRUE)
""", bp_id, f"Prospect {person_id}", email)

# 3. Create outreach_activities
await conn.execute("""
    INSERT INTO outreach_activities (campaign_id, prospect_id, activity_type, ...)
    VALUES ($1, $2, 'email', ...)
""", campaign_id, bp_id)
```

## Money Flow Attribution (Valid Categories Only)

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

## Knowledge Bridge Updates

```sql
-- Campaign launches → all agents
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency)
VALUES ('orchestrator', 'all', 'Campaign launched: ...', 'info');

-- System rollups → 9 specific agents
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency)
VALUES ('orchestrator', 'trafficstreemz', 'System update: ...', 'info');
-- ... cryptostreemz, contactflowcrm, gotbackup, oliabo-lead, 
--      real-estate-lead, trading-desk, monetization-specialist, meghan
```

## Integration Scripts

| Script | Purpose |
|--------|---------|
| `/home/successbrian/full_integration_final.py` | Main integration (452 lines) |
| `/tmp/hermes-verify-full-integration.py` | Verification (8 checkpoints) |

## Verification Checkpoints (All PASS)

1. Multiple pipelines in staging (≥8) ✓
2. Prospects synced (≥3000) ✓
3. Business prospects created (≥400) ✓
4. Prospect contacts linked ✓
5. Outreach activities queued (≥20) ✓
6. Money flow categories valid (==3) ✓
7. Knowledge bridge populated (≥70) ✓
8. Active campaigns (==2) ✓

## Pitfalls Avoided

| Pitfall | Solution |
|---------|----------|
| LIMIT 5000 on combined query → only 1 pipeline | Query 500 per pipeline in loop |
| outreach_activities FK to business_prospects | Create business_prospects + prospect_contacts first |
| money_flow CHECK constraint violation | Use CASE to map to valid categories only |
| knowledge_bridge schema drift | Use `source_agent`, `target_agent`, `message`, `urgency` |
| Campaign name mismatch | Case-insensitive keyword mapping |

## Running

```bash
/home/successbrian/money_flow_api/venv/bin/python full_integration_final.py
/home/successbrian/money_flow_api/venv/bin/python /tmp/hermes-verify-full-integration.py
```

## Related

- `ecosystem-orchestration` skill — references this integration in its Key References
- `pipeline-audience-targeting` — upstream pipeline schema and targeting queries
- `lead-tracking-infrastructure` — downstream tracking (email_recipients, link_click_events)