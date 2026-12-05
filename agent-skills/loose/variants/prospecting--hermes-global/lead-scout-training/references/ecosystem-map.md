DATABASE ECOSYSTEM MAP
══════════════════════
Generated: June 12, 2026
Last updated: June 12

14 DATABASES IN postgresql://localhost:5432

  ecosystem_central (primary, 50+ tables) — LEGACY, being replaced
    lead_scraper (16 tables)
      ├── oliabo_leads    — master leads table, 1.18M+ records. Owned by postgres
      ├── people          — enriched identity records. Owned by memory_writer
      ├── people_discovery — MSV input queue. Insert with status='pending'
      ├── lead_dossiers   — MSV completed results. Owned by gamma_fleet. emails JSONB
      ├── emails          — 973K email records. THE email store. person_id UUID → people
      ├── lead_emails     — 571 records. Legacy. Don't rely on it.
      ├── obituary_raw    — raw scraped obituaries
      ├── scrape_raw      — raw scraped HTML
      ├── email_events    — tracking pixel events
      └── ...other tables
    pipeline (7 tables)
    public (30+ tables)

  people_unified (NEW — June 12, 2026) — REPLACEMENT unified database
    people (1 table) + emails, phones, addresses, urls, social_profiles, bios,
    connections, conversations, tasks, email_tracking (10 detail tables)
    See references/unified-schema.md for full schema.
    All agents should migrate to writing/reading here.

  leads_db — gamma agent data, campaign_leads
  business_intelligence — outreach_recipients, sends, campaigns
  email_analytics / contact_management — empty
  event_intel — events, event_people, tracked_cities
  intel_hub_prod — entity_intel, extracted_contacts, influencer_vault

DUPLICATION HOTSPOTS (to eliminate):
  Prospect → 6+ places: oliabo_leads / people / people_discovery / lead_dossiers /
                        leads_db.campaign_leads / emails / lead_emails / pipeline.leads
  Email → 4+ places: emails / lead_emails / people_discovery.email / people.email
  → Solution: ONE `people` table in `people_unified`, ONE `emails` table.

REDIS QUEUES (on node zero, 100.118.196.66:6379, pass=mavity-pipeline-2026):
  msv:pending:priority — 15K items (priority MN names)
  msv:pending — 580K+ items (main queue, growing)
  msv:relationships — 836K items
  msv:processing / msv:complete — keys don't exist (Gamma offline)
  → Migration plan: eliminate Redis queues. Use `tasks` table with `status='pending'` instead.
