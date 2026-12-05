# Campaign Database Queries

## Overview
This reference documents the database queries used to track each campaign in the daily lead generation report.

## Campaign Progress Table
Main table for tracking lead counts per campaign:

```sql
-- Get all campaigns
SELECT campaign, leads_found, leads_contacted, status 
FROM campaign_progress 
ORDER BY leads_found DESC;

-- Get specific campaign
SELECT campaign, leads_found, leads_contacted, status 
FROM campaign_progress 
WHERE campaign = 'olibo_edina';
```

## Campaign-Specific Queries

### Fresno Tax Lien Probate
```sql
-- Fresno leads tracked via monitoring metric
SELECT metric_value 
FROM public.monitoring_pipeline_metrics 
WHERE system_name = 'pipeline_watchdog_v2' 
AND metric_name = 'fresno_growth'
ORDER BY recorded_at DESC LIMIT 1;
```

### Lidy's Edina Meetings (MLM)
```sql
-- Direct table count
SELECT COUNT(*) FROM oliabo_edina_leads;

-- With basic info
SELECT COUNT(*), COUNT(CASE WHEN role ILIKE '%manager%' THEN 1 END) as managers
FROM oliabo_edina_leads;
```

### BG Wealth / Mack Mills / Legacy Builders / Sipology
```sql
-- From campaign_progress table
SELECT campaign, leads_found, status
FROM campaign_progress
WHERE campaign IN ('BG Wealth', 'Mack Mills', 'Legacy Builders', 'Sipology');
```

### Dr. Jerry Zoom (Medical Malpractice)
```sql
-- Tracked via metric
SELECT metric_value 
FROM public.monitoring_pipeline_metrics 
WHERE system_name = 'pipeline_watchdog_v2' 
AND metric_name = 'zoom_campaign_leads'
ORDER BY recorded_at DESC LIMIT 1;
```

### MunchEye Affiliate Marketing
```sql
-- From monitoring metrics
SELECT metric_value 
FROM public.monitoring_pipeline_metrics 
WHERE system_name = 'daily_report' 
AND metric_name = 'munchley_leads'
ORDER BY recorded_at DESC LIMIT 1;
```

### Got Backup Campaign
```sql
-- From monitoring metrics
SELECT metric_value 
FROM public.monitoring_pipeline_metrics 
WHERE system_name = 'daily_report' 
AND metric_name = 'got_backup_leads'
ORDER BY recorded_at DESC LIMIT 1;
```

## Raw Leads Analysis

### By Category
```sql
SELECT oliabo_category, COUNT(*) as cnt 
FROM leads_raw 
GROUP BY oliabo_category 
ORDER BY cnt DESC;
```

### By Source
```sql
SELECT data->>'source' as source, COUNT(*) 
FROM leads_raw 
WHERE data->>'source' IS NOT NULL
GROUP BY data->>'source' 
ORDER BY COUNT(*) DESC;
```

## Enrichment Queries

### MSV Results Count
```sql
SELECT COUNT(*) FROM msv_results;
```

### Email Enrichment Status
```sql
SELECT COUNT(*) as total, 
       COUNT(CASE WHEN primary_email IS NOT NULL THEN 1 END) as with_email
FROM people_unified.olibo_edina_leads;
```

## Pipeline Health Queries

### Queue Status
```sql
SELECT 
  COUNT(*) as total_pending,
  COUNT(CASE WHEN priority = 'high' THEN 1 END) as high_priority
FROM pipeline.insert_queue 
WHERE status = 'pending';
```

### Task Completion Rate
```sql
SELECT 
  COUNT(*) as total_tasks,
  COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed,
  COUNT(CASE WHEN status = 'failed' THEN 1 END) as failed
FROM pipeline.tasks;
```