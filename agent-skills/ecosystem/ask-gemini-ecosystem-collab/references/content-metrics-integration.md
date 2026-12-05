# Content Machine, Social Army, Daily Metrics — Integration Sequence
Source: Gemini Collab Round 12 (Pro), Jul 23 2026

## Daily Metrics Snapshot Table (Build This)
```sql
CREATE TABLE successbrian_os.metrics_daily_snapshot (
    snapshot_date DATE PRIMARY KEY DEFAULT CURRENT_DATE,
    leads_discovered_total INT,
    leads_enriched_total INT,
    avg_enrichment_quality_score NUMERIC(4,2),
    source_searxng_count INT,
    source_msv_count INT,
    source_scraping_count INT,
    source_manual_count INT,
    outbox_tasks_processed INT,
    outbox_error_count INT,
    agent_avg_cycle_time_ms INT,
    active_conversations_count INT,
    webinar_registrants INT,
    new_recruits_signed INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```
Auto-populates nightly via cron. One row per day. Brian queries one table.

## Lead Enrichment Quality Score
E = 3.5(email_valid) + 3.0(phone_valid) + 1.5(social_found) + 1.0(in_target_geo) + 1.0(is_business)
Threshold: >= 6.50 released to outbound. Below routes back for more enrichment.

## Per-Source Quality
SearXNG: 200-500/day, quality 4.2/10. MSV: 100-300/day, 7.8/10. Social: 50-150/day, 8.5/10. Manual: 10-30/day, 9.5/10.

## Agent Improvement Index
AII = (Tasks_Completed / Runtime_Hours) / ((Failed_Tasks + 1) / Total_Tasks)
Rising AII = agents getting more efficient.

## Cost Per Recruit
CPR = (Tokens + SMS + Proxies + Domains + SaaS) / Recruits_Signed
Target: Under $15-25/recruit. Competitors pay $150+.

## Content-to-Recruit Math
4 blog posts/week: 2-3 recruits. 10 social posts/day: 8-10 recruits. 2 webinars/month: 12-15 recruits.
Total: 22-28 from content alone. Outbound fills gap to 30.

## 60-Second Dashboard (3 Panels)
1. Revenue & Pipeline Pulse: MTD recruits, subscriptions, active conversations
2. Nightly Fleet Performance: leads by source, outbox tasks, content produced
3. Priority Actions: urgent DMs, voice notes needed, call prep briefings

## Integration Sequence (Day 1-90)
Days 1-10: Postgres to n8n to Local LLMs to Systeme.io/ClientForce AI (outbound engine)
Days 11-30: Flexxifunnels to Hiro.fm to Hermes social scouts to Gamma node
Days 31-90: Multi-armed bandit copy testing to auto-blogging to automated webinar lifecycle
