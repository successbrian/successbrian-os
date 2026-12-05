- date: 2026-09-19
  topic: Pipeline health check — 7 CRITICAL issues
  facts:
    - Revenue pipeline DEAD 8+ days (all 4 streams at $0.00)
    - Pipeline_health cron stalled since Sep 11 (no cron entry, 46 hours)
    - Velocity_events table dropped from altair DB (stale 70 days)
    - A2A hub empty (agents={}) — KB is sole escalation channel
    - MSV lookup stalled at 44/hr (target 1250/hr)
    - Vera_enricher running manual (PIDs 62097/65086), will die on reboot
    - Thatsthem_scraper running manual (PIDs 34530-32), systemd disabled
    - pgbouncer.service MASKED for 48h+ (unix socket conflict, blocks cron)
  verified: true
  source: manual health check 2026-09-19 05:17 CDT
  confidence: high
  expires_at: 2026-09-26
