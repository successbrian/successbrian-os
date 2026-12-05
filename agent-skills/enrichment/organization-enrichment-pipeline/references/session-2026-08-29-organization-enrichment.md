# Session 2026-08-29: Organization Enrichment Pipeline Notes

## Context
This session focused on enhancing lead intelligence from Qwen 3.6 task extractions. The Qwen daemon was successfully processing tasks using `poolside/laguna-s-2.1:free` model, extracting structured JSON with person_name, company, city, state from raw lead text.

## Key Learnings
1. Qwen 3.6 task processing was healthy: pending count dropped from 108 to 70 after sequential testing.
2. Extracted data was clean and usable for further enrichment:
   - Task 15110222: Extracted "AMOROSI", "BRICKELL REALTY GROUP INTERNATIONAL LLC", "Doral", "FL", "realtor"
   - Task 15110221: Extracted "ALONSO", "ALONSO REALTORS CORP.", "Miami", "FL", "realtor"
3. The model consistently extracted person_name, company, city, state, title when available.

## Proposed Pipeline
Based on user direction, we need to take the company names from Qwen results and:
1. Seed SearXNG searches for each unique company
2. Process those searches to find:
   - Company website
   - Industry/business type
   - Social media profiles (LinkedIn, Facebook, Twitter)
   - News mentions
   - Employee count estimates
   - Stock/ticker information
   - Potential business opportunities (are they in news, location distribution, etc.)
3. Store results in `people.organizations` table
4. Link people to organizations via tags or direct relationship

## Technical Details
- The `searxng_search_queue` table already exists and is used by the searxng processor daemon
- The `people.organizations` table exists with columns for name, website, industry, description, city, state, source, lead_score, tags, extra_data (JSONB)
- Need to modify `searxng_processor_v4.py` or create a separate organization processor to handle `search_type='organization'`
- The seeding script should query completed qwen3.6_task results from the last 4 hours
- Use `ON CONFLICT DO NOTHING` when inserting into searxng_search_queue to avoid duplicates

## Next Steps Implemented
1. Created this organization-enrichment-pipeline skill
2. Added reference file (this document)
3. Added template for search queries
4. Added seeding script

## To Do
- Modify searxng processor to handle organization search type
- Create organization enrichment updater function
- Set up cron job for seeding script (every 20-30 minutes)
- Set up optional follow-up enrichment cron (hourly)