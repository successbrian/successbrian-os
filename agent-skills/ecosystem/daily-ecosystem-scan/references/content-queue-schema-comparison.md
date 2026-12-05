# Content Queue Schema Comparison (2026-11-05)

Two databases both have a `content_queue` table with COMPLETELY DIFFERENT schemas. This caused repeated column-not-found errors on Sep 20 2026 and again on Nov 05 2026.

## `altair.altair.content_queue`

| Column | Type |
|--------|------|
| id | bigint |
| page_name | varchar |
| keyword | varchar |
| hook | varchar |
| capture_destination | varchar |
| headline | varchar |
| paragraph_1 | text |
| paragraph_2 | text |
| paragraph_3 | text |
| email_form_config | text |
| systeme_link | varchar |
| status | varchar |
| marked_for_review | boolean |
| rotation_schedule | varchar |
| created_at | timestamp |
| notes | text |

Statuses: `superseded`, `ready_for_review`, `stale_archived`

## `ecosystem_central.altair.content_queue`

| Column | Type |
|--------|------|
| id | bigint |
| page_type | varchar |
| title | varchar |
| slug | varchar |
| bait_keyword | varchar |
| switch_hook | varchar |
| headline | varchar |
| body_paragraphs | text |
| conversion_cta | varchar |
| email_capture_note | varchar |
| systemeio_link | varchar |
| playbook_module | varchar |
| target_ecosystem | varchar |
| status | varchar |
| priority | integer |
| review_for | varchar |
| created_at | timestamp |
| updated_at | timestamp |

Statuses: `for_blog_lead_review`, `drafted`, `archived_perma`, `archived_stale`, `deployed`

## Key Differences

- `altair` version uses `page_name`, `paragraph_1/2/3`, `marked_for_review`
- `ecosystem_central` version uses `title`, `body_paragraphs`, `priority`, `review_for`
- Status values differ: `ready_for_review` (altair) vs `for_blog_lead_review` (ecosystem_central)
- `ecosystem_central` has `updated_at`; `altair` does not
- Archive status: `stale_archived` (altair) vs `archived_stale` + `archived_perma` (ecosystem_central)

## Pattern

Always verify which DB you're querying BEFORE running SELECT/UPDATE on content_queue. The table name alone is NOT sufficient to determine schema.
