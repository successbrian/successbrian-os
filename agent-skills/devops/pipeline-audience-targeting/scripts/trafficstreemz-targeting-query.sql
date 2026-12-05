-- TrafficStreemz Targeting Query Templates
-- Usage: Copy and modify parameters as needed

-- ============================================================
-- 1. Oliabo Pipeline Members for TrafficStreemz Upsell
-- ============================================================
-- Target: People in Oliabo pipelines who might want TrafficStreemz
-- Phone-first, prioritized by pipeline status
SELECT 
    p.id AS person_id,
    p.full_name,
    p.email,
    ph.phone_number AS phone,
    pl.pipeline,
    pl.status,
    pl.lead_score,
    pl.temperature,
    pl.date_entered
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
LEFT JOIN people.phones ph ON pl.phone_id = ph.id
WHERE pl.pipeline IN ('oliabo_edina', 'oliabo_nashville', 'oliabo_zoom', 'oliabo_fresno', 'oliabo_atlanta', 'oliabo_georgia')
  AND pl.status IN ('suspect', 'prospect', 'customer')
  AND ph.phone_number IS NOT NULL
ORDER BY 
    CASE pl.status 
        WHEN 'customer' THEN 3 
        WHEN 'prospect' THEN 2 
        WHEN 'suspect' THEN 1 
        ELSE 0 
    END DESC,
    pl.lead_score DESC NULLS LAST
LIMIT 10000;

-- ============================================================
-- 2. Multi-Pipeline Intersection (High Intent)
-- ============================================================
-- Target: People in Oliabo pipeline AND crypto_forex pipeline
-- Requires crypto_forex pipeline to exist
SELECT 
    p.id AS person_id,
    p.full_name,
    p.email,
    ph.phone_number AS phone,
    pl1.pipeline AS oliabo_pipeline,
    pl1.status AS oliabo_status,
    pl2.pipeline AS crypto_pipeline,
    pl2.status AS crypto_status
FROM people.people p
JOIN people.pipelines pl1 ON p.id = pl1.person_id
JOIN people.pipelines pl2 ON p.id = pl2.person_id
LEFT JOIN people.phones ph ON pl1.phone_id = ph.id
WHERE pl1.pipeline LIKE 'oliabo_%' 
  AND pl1.status IN ('suspect', 'prospect', 'customer')
  AND pl2.pipeline = 'crypto_forex' 
  AND pl2.status IN ('suspect', 'prospect', 'customer')
  AND ph.phone_number IS NOT NULL
LIMIT 5000;

-- ============================================================
-- 3. GotBackup Customers for Systeme.io Upsell
-- ============================================================
-- Requires got_backup pipeline to exist and be populated
SELECT 
    p.id AS person_id,
    p.full_name,
    p.email,
    ph.phone_number AS phone,
    pl.date_entered AS gotbackup_since
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
LEFT JOIN people.phones ph ON pl.phone_id = ph.id
WHERE pl.pipeline = 'got_backup' 
  AND pl.status = 'customer'
  AND ph.phone_number IS NOT NULL
ORDER BY pl.date_entered ASC
LIMIT 5000;

-- ============================================================
-- 4. GottaHaveTraffic Members for Funnel/CRM Upsell
-- ============================================================
-- Requires got_traffic pipeline to exist
SELECT 
    p.id AS person_id,
    p.full_name,
    p.email,
    ph.phone_number AS phone,
    pl.pipeline,
    pl.status,
    pl.lead_score
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
LEFT JOIN people.phones ph ON pl.phone_id = ph.id
WHERE pl.pipeline = 'got_traffic' 
  AND pl.status IN ('suspect', 'prospect', 'customer')
  AND ph.phone_number IS NOT NULL
ORDER BY pl.lead_score DESC NULLS LAST
LIMIT 5000;

-- ============================================================
-- 5. Scraped Oliabo Leads (lead_scraper) - Phone First
-- ============================================================
-- Raw leads not yet in pipelines - import to target_audience first
SELECT 
    id AS source_id,
    full_name,
    email,
    phone,
    city,
    state,
    status,
    discovered_at,
    source,
    'lead_scraper.oliabo_leads' AS source_table
FROM lead_scraper.oliabo_leads
WHERE phone IS NOT NULL
  AND phone != ''
ORDER BY discovered_at DESC
LIMIT 50000;

-- ============================================================
-- 6. TrafficStreemz Target Audience - High Priority
-- ============================================================
-- From blog_manager.trafficstreemz_target_audience
-- Prioritized by composite_score
SELECT 
    audience_id,
    source_table,
    source_id,
    full_name,
    phone,
    email,
    city,
    state,
    pipeline,
    pipeline_status,
    composite_score,
    interest_oliabo,
    interest_gotbackup,
    interest_systems_leads,
    interest_crypto_forex,
    interest_mlm_network,
    status
FROM blog_manager.trafficstreemz_target_audience
WHERE status IN ('new', 'contacted')
  AND composite_score >= 60
ORDER BY composite_score DESC, last_contacted_at ASC NULLS FIRST
LIMIT 1000;

-- ============================================================
-- 7. Day 75-90 Conversion Sequence Targets
-- ============================================================
-- Members approaching trial expiry
SELECT 
    ta.audience_id,
    ta.full_name,
    ta.phone,
    ta.email,
    ta.trial_ends_at,
    ta.leads_captured_during_trial,
    ta.webinars_attended_during_trial,
    ta.crm_videos_processed,
    ta.funnel_optins,
    CURRENT_DATE - ta.trial_ends_at AS days_until_expiry
FROM blog_manager.trafficstreemz_target_audience ta
WHERE ta.status = 'trial'
  AND ta.trial_ends_at BETWEEN CURRENT_DATE + INTERVAL '5 days' AND CURRENT_DATE + INTERVAL '15 days'
ORDER BY ta.trial_ends_at ASC;

-- ============================================================
-- 8. Pipeline Health Check - Stale Members
-- ============================================================
-- Find pipeline members with no engagement in 90+ days
SELECT 
    pl.pipeline,
    pl.status,
    COUNT(*) AS member_count,
    MAX(pl.last_engagement_at) AS last_engagement
FROM people.pipelines pl
WHERE pl.last_engagement_at < NOW() - INTERVAL '90 days'
  AND pl.status IN ('suspect', 'prospect', 'customer')
GROUP BY pl.pipeline, pl.status
ORDER BY member_count DESC;

-- ============================================================
-- 9. Phone Coverage Analysis by Pipeline
-- ============================================================
-- Check phone availability for outreach planning
SELECT 
    pl.pipeline,
    COUNT(*) AS total_members,
    COUNT(ph.id) AS with_phone,
    ROUND(COUNT(ph.id)::numeric / COUNT(*) * 100, 1) AS phone_pct,
    COUNT(e.id) AS with_email,
    ROUND(COUNT(e.id)::numeric / COUNT(*) * 100, 1) AS email_pct
FROM people.pipelines pl
LEFT JOIN people.phones ph ON pl.phone_id = ph.id
LEFT JOIN people.emails e ON pl.email_id = e.id
WHERE pl.status IN ('suspect', 'prospect', 'customer')
GROUP BY pl.pipeline
ORDER BY total_members DESC;

-- ============================================================
-- 10. TrafficStreemz Trial Conversion Funnel
-- ============================================================
-- Track trial → paid conversion rates
SELECT 
    DATE_TRUNC('week', ta.trial_started_at) AS week,
    COUNT(*) AS trials_started,
    COUNT(ta.trial_converted_at) AS trials_converted,
    ROUND(COUNT(ta.trial_converted_at)::numeric / NULLIF(COUNT(*), 0) * 100, 1) AS conversion_pct,
    AVG(ta.leads_captured_during_trial) AS avg_leads,
    AVG(ta.webinars_attended_during_trial) AS avg_webinars,
    AVG(ta.crm_videos_processed) AS avg_videos
FROM blog_manager.trafficstreemz_target_audience ta
WHERE ta.trial_started_at IS NOT NULL
GROUP BY 1
ORDER BY 1 DESC;