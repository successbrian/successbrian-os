# Cooldown Pattern Syntax Pitfall

## Problem
The `should_escalate_to_brian()` LIKE pattern format is CRITICAL. Hyphens in the pattern are literal characters that must match the actual message text format.

## Incorrect Pattern (with hyphens - WRONG)
```sql
message_text LIKE '%-{pipeline}-%{metric}%'
message_text LIKE '%-PRODUCTION ALERT%-{pipeline}.{metric}%'
```
This FAILS to match actual `PRODUCTION ALERT:` messages because:
- Messages use `PRODUCTION ALERT:` with a colon and space, not `PRODUCTION ALERT-` with a hyphen
- Message text doesn't contain literal hyphens around the pipeline name

## Correct Pattern (without hyphens - RIGHT)
```sql
message_text LIKE '%{pipeline}%{metric}%'
message_text LIKE '%PRODUCTION ALERT%{pipeline}.{metric}%'
```

## Example Message Format
```
PRODUCTION ALERT: revenue.revenue_hour = 0.0 (target 6.85)
```

Matching this with the correct pattern:
- `%revenue%revenue_hour%` → matches "revenue" and "revenue_hour" in order
- `%PRODUCTION ALERT%revenue.revenue_hour%` → matches the message format

## Verification Query
```sql
SELECT pipeline_name, metric_name,
       CASE WHEN COUNT(*) FILTER (
         WHERE created_at >= NOW() - INTERVAL '6 hours'
           AND message_text LIKE '%' || pipeline_name || '%' || metric_name || '%'
           AND message_text LIKE '%PRODUCTION ALERT%' || pipeline_name || '.' || metric_name || '%'
       ) > 0 THEN 'IN_COOLDOWN' ELSE 'EXPIRED' END as cooldown_status
FROM (SELECT DISTINCT ON (pipeline_name, metric_name) pipeline_name, metric_name
      FROM production_alerts WHERE acknowledged=true AND resolved=false
      ORDER BY pipeline_name, metric_name, triggered_at DESC) pairs
GROUP BY pipeline_name, metric_name;
```

## Key Takeaway
Always use the EXPLICIT pattern strings from `should_escalate_to_brian()` source code. The skill documentation may show variants with hyphens—verify against actual message format `PRODUCTION ALERT: {pipeline}.{metric} = value`.