# Daily Lead Reporting System

## Overview
The daily lead generation report provides comprehensive metrics on pipeline performance, enrichment status, and data quality across ALL campaigns.

## Script Location
`/home/successbrian/scripts/daily_lead_report.py`

## Schedule
- Runs daily at 6:30am via cron
- Can be run manually for ad-hoc reporting

## Output
- Console output (human-readable)
- JSON file: `/home/successbrian/daily_reports/report_YYYY-MM-DD.json`

## Campaigns Tracked

| Campaign | Description | Data Source |
|----------|-------------|-------------|
| Fresno Tax Lien Probate | Minnesota tax lien properties for probate leads | `fresno_growth` metric |
| Lidy's Edina Meetings | MLM distributor recruitment in Edina, MN | `olibo_edina_leads` table |
| BG Wealth | Wealth management lead generation | `campaign_progress` table |
| Mack Mills | Real estate lead generation | `campaign_progress` table |
| Legacy Builders | Real estate lead generation | `campaign_progress` table |
| Sipology | Direct sales lead generation | `campaign_progress` table |
| LiveGood | Health and wellness affiliate marketing | `campaign_progress` table |
| Dr. Jerry Zoom | Medical malpractice lead generation | `zoom_campaign_leads` metric |
| MunchEye Affiliate Marketing | Affiliate marketing campaign | `munchley_leads` metric |
| Got Backup Campaign | Newer lead generation campaign (post-Oliabo) | `got_backup_leads` metric |

## Database Queries Used

### Campaign Progress Table
```sql
SELECT campaign, leads_found, leads_contacted, status 
FROM campaign_progress 
ORDER BY leads_found DESC;
```

### Oliabo Edina Leads
```sql
SELECT COUNT(*) FROM oliabo_edina_leads;
```

### Raw Leads by Category
```sql
SELECT oliabo_category, COUNT(*) 
FROM leads_raw 
GROUP BY oliabo_category;
```

### Monitoring Metrics
```sql
SELECT system_name, metric_name, metric_value, recorded_at
FROM public.monitoring_pipeline_metrics
WHERE system_name = 'daily_report'
ORDER BY recorded_at DESC;
```

## Metrics Tracked

### Lead Generation
| Metric | Description | Source |
|--------|-------------|--------|
| `total_leads` | Sum of all campaign leads | Campaigns dict |
| `total_raw_leads` | Total raw leads in database | `leads_db.leads_raw` |
| `daily_growth` | New leads added today | `people_inserted + people_queued` |
| `people_queued` | People in insert queue | `pipeline_improver` |
| `people_inserted` | People inserted today | `pipeline_improver` |
| `tasks_harvested` | DeepSeek tasks harvested | `pipeline_improver` |

### Enrichment Status
| Metric | Description | Source |
|--------|-------------|--------|
| `msv_enriched` | MSV enrichment count | `monitoring_pipeline_metrics` |
| `msv_ratio` | % with MSV data | `msv_enriched / total_leads` |
| `with_primary_email` | People with email | `monitoring_pipeline_metrics` |
| `email_ratio` | Email enrichment rate | `with_email / total_leads` |

### Relationship Discovery
| Metric | Description | Source |
|--------|-------------|--------|
| `personal_connections` | Discovered relationships | `monitoring_pipeline_metrics` |
| `social_profiles` | Social profiles found | `monitoring_pipeline_metrics` |
| `mlm_affiliations` | MLM connections | `monitoring_pipeline_metrics` |

### Lead Scoring
| Metric | Description | Source |
|--------|-------------|--------|
| `total_lead_score` | People with scores | `queue_done` |
| `high_value_leads` | Leads >= 70 | `monitoring_pipeline_metrics` |
| `avg_lead_score` | Average score | `monitoring_pipeline_metrics` |

### Query Quality
| Metric | Description | Source |
|--------|-------------|--------|
| `deepseek_done` | DeepSeek completions | `pipeline_improver` |
| `qwen_done` | Qwen task completions | `pipeline_improver` |
| `unharvested_tasks` | Dead-end tasks | `pipeline_improver` |
| `dead_end_ratio` | % unharvested | `unharvested / qwen_done` |

## Usage Examples

### Run manually
```bash
python3 /home/successbrian/scripts/daily_lead_report.py
```

### View JSON report
```bash
cat /home/successbrian/daily_reports/report_$(date +%Y-%m-%d).json | jq .
```

### Query metrics from database
```sql
SELECT system_name, metric_name, metric_value, recorded_at
FROM public.monitoring_pipeline_metrics
WHERE system_name = 'daily_report'
ORDER BY recorded_at DESC;
```

## Cron Entry
```
30 6 * * * /usr/bin/python3 /home/successbrian/scripts/daily_lead_report.py >> /home/successbrian/logs/daily_lead_report.log 2>&1
```

## Alerts
- `dead_end_ratio > 0.70` triggers severity="alert"
- Pipeline status "degraded" or "critical" triggers warning
- All metrics logged with severity="info" by default