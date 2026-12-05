# Working Queries — Sep 1/2 2026 Midnight CT Scan

## Connection
```bash
psql -h 100.118.53.47 -U successbrian -d ecosystem_central
```
No password needed; pgpass trust via Tailscale.

## marketplace_listings (new flips)
```sql
SELECT id, source, title, price, market_value, discount_pct, flip_score, deal_tier, high_value_parts, created_at
FROM marketplace_listings
WHERE created_at > now() - interval '4 hours'
  AND (flip_score > 2.0 OR discount_pct > 40 OR high_value_parts::text ILIKE ANY (ARRAY['%MI50%','%V100%','%A2000%','%A100%','%L40%','%3090%','%4090%']))
ORDER BY flip_score DESC NULLS LAST
LIMIT 15;
```

## flip_pipeline_deals (new DISCOVERED)
```sql
SELECT id, title, score, purchase_price, market_value, profit, margin_pct, source, found_at
FROM flip_pipeline_deals
WHERE found_at > now() - interval '4 hours'
ORDER BY score DESC
LIMIT 15;
```

## crypto_intel_log (actionable only)
```sql
SELECT id, source_name, project_name, influencer_name, intel_type, severity, summary, discovered_at
FROM crypto_intel_log
WHERE discovered_at > now() - interval '4 hours'
  AND intel_type NOT IN ('social_signal','general','info')
  AND severity IN ('critical','high')
ORDER BY discovered_at DESC
LIMIT 15;
```

## crypto_projects / crypto_influencers (changes)
```sql
SELECT id, name, token, status, trust_score, collapsed_date, updated_at
FROM crypto_projects
WHERE updated_at > now() - interval '4 hours'
ORDER BY updated_at DESC
LIMIT 10;
```

## altair.content_ideas (new high-volume)
```sql
SELECT id, title, angle, category, priority, status, created_at
FROM altair.content_ideas
WHERE created_at > now() - interval '4 hours'
  AND volume > 5000
ORDER BY volume DESC
LIMIT 20;
```

## knowledge_bridge push (THIS session used ecosystem_central.altair.knowledge_bridge)
```sql
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair', 'brian', 'SUBJECT', 'BODY', 'critical')
RETURNING id;
```
Verified columns: `id, sender, target, subject, body, urgency, created_at`.
Schema: `ecosystem_central` DB, `altair` schema.

## Permission note
`surplus_pipeline` and `sale_intelligence` (altair schema) throw `permission denied for table` for `successbrian` TCP user.
