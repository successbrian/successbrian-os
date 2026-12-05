# External-SQL Schema Verification — DealsDesk Audit (Aug 21 2026)

Concrete schema inventory from the DealsDesk audit. Used to prove that DealsDesk's
self-generated SQL referenced columns that do not exist. Keep this as the canonical
reference for the DealsDesk `dealsdesk` + `public` schema so future sessions don't
re-hallucinate column names.

## Key architectural fact

There is **no separate `dealsdesk` database**. DealsDesk's data lives in the
**`ecosystem_central`** database, split across a `dealsdesk` schema (42 tables),
the `public` schema (380 tables), plus `altair` (44), `pipeline` (10),
`infrastructure` (2).

## Table ownership matters (permission-denied root cause)

`sourcing_strategies`, `system_architecture`, `builds`, `build_decisions`,
`build_items` are owned by the **`altair`** DB role. Other tables
(`ram_price_trends`, `seller_metrics`, `daily_deal_metrics`, `seller_listing_history`,
`knowledge_entries`) are owned by **`postgres`**. `successbrian` is neither, so it
hits `permission denied` on the `altair`-owned tables.

Fix: run as OS superuser — `sudo -u postgres psql -d ecosystem_central -c "..."`.

## dealsdesk.sourcing_strategies — REAL columns (17)

```
id, category, subcategory, target_items (text[]),
local_price_range (varchar), resale_price_range (varchar), margin_pct (varchar),
source_platforms (text[]), source_location, flip_strategy,
physical_location_required (bool), shipping_possible (bool),
priority (int), status (varchar), notes, created_at, updated_at
```
Only unique index: `sourcing_strategies_pkey` on `id`. **There is no `name`
column and no unique constraint on `name`** — so `ON CONFLICT (name)` is impossible.

## dealsdesk.system_architecture — REAL columns (10)

```
id, question_id, category, question, answer, source, status, priority,
created_at, updated_at
```
No `name`, `description`, or `architecture_json` columns.

## dealsdesk.supplier_inventory — REAL columns (partial, most used)

`id, supplier_id, supplier_name, ebay_item_id, title, price, condition, category,
url, quantity_available, is_cpu, is_motherboard, is_ram, is_ssd, is_psu, is_chassis,
is_gpu, is_laptop, is_server, parsed_specs (jsonb), cpu_model, ram_capacity,
ram_speed, ssd_capacity, gpu_model, price_previous, price_dropped, price_drop_pct,
beats_our_best, active, first_seen, last_seen`

## dealsdesk.price_reference — REAL columns

`id, category, component_name, specification, condition, avg_price, min_price,
max_price, sample_count, source, source_url, weekly_update_id, fetched_at`
Unique: `(category, component_name, condition, source)`.

## dealsdesk.deal_pipeline — REAL columns (core)

`id, name, contact_id, amount (bigint), currency, stage, probability,
expected_close_date, actual_close_date, pipeline_category, linked_build_id,
linked_flip_id, notes, won_reason, lost_reason, created_at, updated_at`
stage CHECK: new/contacted/negotiating/won/lost.

## Correct insert pattern (validated, idempotent)

See the corrected sourcing_strategies insert in the session — it uses
`INSERT ... SELECT v.* FROM (VALUES (...)) AS v(...) WHERE NOT EXISTS (...)` keyed
on `(category, subcategory)`, because there is no `name` column to conflict on.

## Verification queries (run BEFORE trusting any external SQL)

```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema='dealsdesk' AND table_name='sourcing_strategies'
ORDER BY ordinal_position;

SELECT tablename, tableowner FROM pg_tables
WHERE schemaname='dealsdesk' ORDER BY tablename;

SELECT indexdef FROM pg_indexes
WHERE schemaname='dealsdesk' AND tablename='sourcing_strategies';
```
