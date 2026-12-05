# Role-Email Curation — Sep 10 2026

## Why this exists

The licensing-board insert path accepted person names paired with organization/contact-role mailboxes. Gross insert count was 30; post-insert review removed 4 role-address rows. Net qualified count: 26.

## Role aliases found

- `events@icdreaming.com`
- `dispatch@peacecravesdeliveries.com`
- `certifications@logisticalresources.com`
- `cdcboardofdirectors@polkstreet.org`

The fourth is a compound local part, so a filter that checks only `local.split('.')[0]` can miss it.

## Safe cleanup pattern

Use the table owner, `memory_writer`, and an explicit ID allowlist. Do not delete by a broad source/time predicate.

```sql
BEGIN;
DELETE FROM lead_scraper.oliabo_leads
WHERE id IN (1009675199, 1009675213, 1009675221, 1009675239)
  AND source = 'general-scout:licensing-board'
  AND created_at >= TIMESTAMP '2026-09-10 02:29:00';
COMMIT;
```

## Final verification

After cleanup, query the same source/time window and confirm:

- complete `full_name` and `email` values;
- zero business-name-pattern rows;
- zero duplicate emails within the fresh batch;
- final count equals the reported qualified count.

This run verified 26 rows, 0 incomplete rows, 0 business-name leaks, and 0 duplicate emails.

## Durable rule

Treat role/contact mailboxes as a post-insert curation gate for licensing datasets. Expand the role-token list when a fresh batch exposes a new compound alias, then verify the final net count before reporting.
