# Ecosystem Databases and Schemas

## Databases
- `altair`: Contains MLM companies, distributors, sources, content_queue, etc.
- `ecosystem_central`: Core ecosystem data: marketplace_listings, deal_pipeline, crypto_intel_log, content_ideas, etc.
- `enrichment`: Enrichment service data.
- `leads_db`: Legacy leads database (being phased out).
- `people_unified`: Unified people data, content_ideas (older schema), knowledge_bridge, etc.
- `anythingllm`: AnythingLLM workspace data.
- `business_intelligence`: Business intelligence data.
- `cryptostreemz`: Crypto Streemz MLM skin data.

## Common Schemas
- `public`: Default schema in most databases.
- `altair`: Used in the `altair` database for MLM-related tables.
- `gamma_fleet`: Used in `ecosystem_central` for MSV-related tables.
- `memory_writer`: Used in several databases for internal tables.

## Cross-Database Querying
Use `dblink` or federated queries if needed, but prefer joining within the same database when possible.