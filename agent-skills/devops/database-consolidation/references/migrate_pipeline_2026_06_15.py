"""
Pipeline migration script used Jun 15 2026.
Migrates ecosystem_central → people_unified: pipeline.leads, altair_inbox, intel.
Key patterns:
  - Two-tier permission fallback (memory_writer → sudo postgres)
  - Per-source tracking table (people.migration_pipeline)
  - OFFSET‑Filter batching (fetch + in-memory dedup)
  - ON CONFLICT DO NOTHING on emails/phones (safe replay)
  - Batch DELETE at end of each batch

See the full script at:
  ~/.hermes/profiles/altair/scripts/migrate_pipeline.py
"""
