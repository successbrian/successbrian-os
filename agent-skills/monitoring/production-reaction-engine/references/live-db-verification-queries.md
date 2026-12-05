# Live DB Verification Queries — Production Reactions

Session-specific SQL and shell queries used to verify production metrics before executing fixes.

## Usage
Run these queries when the production_reactions.py dry-run flags metrics but the production_alerts table is empty (common). Verifies each metric against actual data before running auto-fixes.

## Revenue Pipeline (ecosystem_central)
```sql
SELECT status, count(*) FROM deal_pipeline GROUP BY status;
SELECT count(*), coalesce(sum(profit),0) FROM flip_pipeline_deals;
SELECT count(*), coalesce(sum(revenue_usd),0) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days';
```

## Oliabo Leads (people_unified)
```sql
SELECT count(*) FROM people.pipelines WHERE pipeline LIKE 'oliabo_%' AND created_at > NOW() - INTERVAL '1 hour';
SELECT count(*) FROM people.pipelines WHERE pipeline IN ('oliabo_edina','oliabo_fresno','oliabo_atlanta','oliabo_chicago','oliabo_nashville') AND status IN ('prospect','enriched','hot','contacted');
```

## Vera Enricher (shell + ecosystem_central)
```bash
ps aux | grep vera_enrich | grep -v grep
systemctl status vera_enricher.service
kill -0 <PID> 2>&1; echo "ALIVE:$?"
```
```sql
-- ecosystem_central
SELECT metric_value FROM production_hourly WHERE metric_name='vera_throughput' ORDER BY recorded_at DESC LIMIT 1;
```

## Email Pipeline (people_unified + env)
```sql
SELECT count(*) FROM people.pipelines WHERE pipeline IN ('oliabo_edina','oliabo_fresno','oliabo_atlanta','oliabo_chicago','oliabo_nashville') AND status IN ('prospect','enriched','hot','contacted');
```
```bash
python3 -c "import os; print(len(os.environ.get('DEEPSEEK_API_KEY','')))"
grep -c "sk-" /home/successbrian/.hermes/profiles/altair/.env 2>/dev/null
```

## Cooldown Check (ecosystem_central)
```sql
SELECT COUNT(*) FROM successbrian_outbox
WHERE agent = 'altair'
  AND message_text LIKE '%{pipeline}%{metric}%'
  AND message_text LIKE '%PRODUCTION ALERT%{pipeline}.{metric}%'
  AND created_at > NOW() - INTERVAL '6 hours';
```

## Created: 2026-09-18 ~07:31 CDT — production reaction cycle
