# Cross-DB Outbox Routing (Sep 17 2026)

## The Trap
`ecosystem_central.public.successbrian_outbox` FAILS with `ERROR: cross-database references are not implemented` when queried from an altair psql session.

## The Fix
Connect directly: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`, then query without cross-DB qualifier.

## Affected Tables (in ecosystem_central, NOT altair)
- successbrian_outbox (public)
- marketplace_listings (public)
- marketplace_line_items (public)
- price_reference (public)
- dealsdesk.* (dealsdesk schema)

## Key Columns (verified Sep 17 2026)
- successbrian_outbox: message_text (NOT text), telegram_message_id, agent
- marketplace_listings: source has case variants (ebay AND eBay)
- marketplace_line_items: scraped_at (NOT created_at)
- price_reference: fetched_at (NOT created_at/updated_at)