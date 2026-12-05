# Pipeline Checkpoint — June 12, 2026

This marks the completion of the `people_unified` database migration and the transition to flag-driven processing.

## New Database: people_unified

| Table | Records | Purpose |
|-------|---------|---------|
| people | 1,638,049 | Identity — all leads |
| emails | 709,031 | Email addresses (holehe-verified per row) |
| phones | 2,969,585 | Phone numbers |
| addresses | 1,293,893 | Physical addresses |
| personal_connections | 353,679 | Relatives, survivors |
| social_profiles | 62 | Maigret/holehe social results |
| mlm_affiliations | 56 | Company history |
| pipelines | 607 | Per-opportunity status |
| tasks | 138 | Work items |
| email_tracking | 161 | June 11 sends tracked |

## Architecture Change

**OLD:** 14 databases, 80+ tables, Redis queues, multiple status systems
**NEW:** `people_unified`, 14 tables, flag-driven, no Redis

## Key Principles Going Forward

1. **One database, 14 tables** — never create a new table
2. **Flag-driven** — set status, do work, post results, move flag
3. **No Redis** — status columns replace queues
4. **Check before processing** — never redo what's been tried
5. **Scraper output → `people_unified`** — not `ecosystem_central`

## Scout Fleet Status

| Scout | Leads | Emails | Status |
|-------|-------|--------|--------|
| Edina | ~37K+ MN | 885 qualified | Scraping + sending |
| Chicago | ~3,600 | Needs Gmail | Waiting on credentials |
| Nashville | ~10,400 | Needs enrichment | Tennessean data loaded |
| Atlanta | ~6,970 | Needs enrichment | Frazer CMS data loaded |
