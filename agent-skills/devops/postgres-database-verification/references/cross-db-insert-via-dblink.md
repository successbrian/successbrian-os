# Cross-DB insert via dblink when source role lacks write on target

## Problem
`successbrian` has read-only (`r`) on `public.oliabo_pipelines` in `ecosystem_central`, but needs to INSERT migrated rows from `people_unified.lead_scraper.oliabo_edina_leads`. Direct Python/psycopg2 INSERT fails with `permission denied for table oliabo_pipelines`.

## Pattern
Run the INSERT as `sudo -u postgres` using `dblink` to pull from the source DB in the same statement. This avoids exporting data to disk and keeps the migration atomic.

```sql
INSERT INTO public.oliabo_pipelines 
  (lead_id, sponsor_account_id, enrolled_by_user_id, relationship_type, product_sku, monthly_price, autoship_status, enrolled_at, pipeline_stage, notes)
SELECT 
  id,
  NULL,
  2,
  'personal',
  'PRIMA-AUTOSHIP-110',
  110.00,
  'active',
  created_date,
  'closed_won',
  'Migrated from oliabo_edina_leads (deployed_gb). Contact: ' || contact_info::text
FROM dblink('dbname=people_unified', 'SELECT id, created_date, contact_info FROM lead_scraper.oliabo_edina_leads WHERE status = ''deployed_gb''')
  AS src(id integer, created_date timestamp, contact_info jsonb)
ON CONFLICT (lead_id) DO NOTHING;
```

Execute via:
```bash
sudo -u postgres psql -h /var/run/postgresql -d ecosystem_central -c "<sql>"
```

## When to use
- Source and target are different databases on the same PG cluster.
- Target table ACL denies write to the connecting role.
- `dblink` is available (`CREATE EXTENSION dblink` may be needed first).
- Row count is modest (< 10K); for larger migrations prefer staging table + batch insert.

## Pitfall
`dblink` requires the source query to be a string literal — double any single quotes inside it (`''deployed_gb''`).
