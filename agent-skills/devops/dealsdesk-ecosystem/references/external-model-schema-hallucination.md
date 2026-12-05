# External-Model Schema Hallucination (verified Aug 21 2026)

## The pattern

Gemini Pro, Nemotron 3 Ultra, and DealsDesk running a large model WITHOUT live DB access will
invent schema: columns, index names, and host assignments that don't exist. They never query
`information_schema`, so they guess — confidently. They get domain data right (TOPS, TDP, PCIe
lanes, market prices, AVX-512/VNNI flags) but get local ground truth wrong.

## Concrete cases this session

1. **DealsDesk (Nemotron 3 Ultra) `sourcing_strategies` INSERT** referenced 9 nonexistent columns:
   `name, description, target_price_min, target_price_max, active, price_alert_threshold_pct,
   search_keywords, parsed_specs, created_by`. The real columns are:
   `category, subcategory, target_items, local_price_range, resale_price_range, margin_pct,
   source_platforms, source_location, flip_strategy, physical_location_required,
   shipping_possible, priority, status, notes`.
   Its `ON CONFLICT (name)` was impossible — the only unique index is `pkey` on `id`, there is
   no `name` column. Every statement would have errored.

2. **Gemini Pro claimed `people_unified` is "on the MACO (24GB RAM)"** — actually a 245 GB
   database on K11-Alpha (90 GB RAM). It also claimed a Supermicro 2027TR Twin² node takes
   "4× T4 16GB" when that chassis has NO GPU slots (MicroLP form factor).

3. **`DROP INDEX IF EXISTS people.created_date`** — silently no-ops because the real name is
   `people.idx_people_created_date`. The `IF EXISTS` guard masks the hallucination.

## Verification discipline (MUST, before executing external-model output)

1. `\d schema.table` (or `information_schema.columns`) — confirm every column/index name the
   model referenced actually exists.
2. Verify host/role claims: `hostname`, `free -h`, `ip neigh`, `systemctl list-units`.
3. Dry-run DML in `BEGIN; ... ROLLBACK;` before committing.
4. When the model's SQL is wrong but its *data* (specs, prices) is right, fold the good data
   into the CORRECT schema rather than discarding it.

## Division of labor that works

External model = broad architectural knowledge + spec data. Altair = ground-truth verifier
with DB access. Never let the model touch the DB directly. This is the same division that
caught both hallucinations in one pass.
