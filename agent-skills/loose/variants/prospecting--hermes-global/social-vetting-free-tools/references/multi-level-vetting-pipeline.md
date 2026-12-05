# Multi-Level Vetting Pipeline (June 10, 2026)

## Level 0: Name Discovery
Sources: obituaries, pipeline.leads, leads_db, SearXNG
→ stored as `status='pending_export'`, `enricher_status='pending'`

## Level 1: Social Vetter (holehe)
Runs every 30 min via `oliabo-social-vetter` cron.
Script: `~/.hermes/scripts/vet-emails.py`
Batch: 20 Edina-area emails per cycle
Filter: `WHERE metadata->>'holehe_checked' IS NULL OR metadata->>'holehe_checked' != 'yes'`
Results stored in `metadata` jsonb as `social_links` object.
Marks `metadata->>'holehe_checked' = 'yes'` after completion.

## Level 2: Deep Dive
Runs every 30 min via `oliabo-deep-dive` cron.
Script: `~/.hermes/scripts/deep-dive.py`
Batch: 3 leads per cycle (slower due to multiple profile checks)
Trigger: `WHERE metadata->>'holehe_checked' = 'yes' AND (metadata->>'deep_dived' IS NULL OR metadata->>'deep_dived' != 'yes')`

Checked platforms per lead:
1. **Twitter** — nitter.net handle guessing (email local, firstlast, first_last)
2. **Instagram** — API profile check via same handles
3. **LinkedIn** — SearXNG search for "Name linkedin City State"
4. **Gravatar/WordPress blog** — Extract blog name from gravatar URL

## Level 3: Enrichment (Meghan's System)
Meghan queries `lead_scraper.people WHERE enricher_status = 'pending'`
Updates to `enricher_status='processing'` → `enricher_status='enriched'` when done
Fills in emails, phones, social_profiles jsonb.
Lead then becomes `status='ready_to_send'` for email campaigns.

## Cron Summary
| Cron | Every | Batch | What |
|------|-------|-------|------|
| oliabo-vault-check | 30 min | N/A | Reads vault for Brian/Meghan |
| oliabo-inbox-check | 30 min | N/A | Detects email replies |
| oliabo-social-vetter | 30 min | 20 emails | holehe on Edina leads |
| oliabo-deep-dive | 30 min | 3 leads | Twitter/IG/LinkedIn/blog checks |
