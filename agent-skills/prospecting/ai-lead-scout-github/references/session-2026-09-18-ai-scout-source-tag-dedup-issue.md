# Sep 18, 2026 — AI Scout: Source-Tag Dedup Issue (5 Leads Missing Emails)

## Context
During the Sep 18 cron cycle, 5 people were inserted into `people.people` with `source='ai-scout'` but no email record in `people.emails` with `source='ai-scout'`.

## Affected Records
| ID | Name | primary_email | emails.email |
|----|------|---------------|--------------|
| 290702466 | Hemant Kushwaha | NULL | NULL |
| 290702467 | Umit Aksoylu | NULL | NULL |
| 290702468 | Gaspard Viel | NULL | NULL |
| 290702517 | Raj Vardhan | NULL | NULL |
| 290689385 | Lakshantha Dissanayake | NULL | NULL (but email exists under different source) |

## Root Cause
The backfill script: `UPDATE people.people SET primary_email = e.email FROM people.emails e WHERE ... AND e.source='ai-scout'` only matched emails WHERE source = 'ai-scout'. These people had emails in `people.emails` under different source tags (e.g., 'github', 'credit-scout') from prior insertions, which were then retagged to 'ai-scout' at the people level but emails retained original source.

## Fix Applied (Sep 18 session)
- Lakshantha Dissanayake: found email `lakshantha@ultralytics.com` under different source, retained as-is.
- Other 4: emails genuinely missing — need manual source-tag matching or re-insertion.

## Implication for Future Sessions
- When backfilling primary_email from people.emails, do NOT filter by `e.source='ai-scout'`. Use any email on the person record:
  ```sql
  UPDATE people.people SET primary_email = e.email
  FROM people.emails e WHERE people.id = e.person_id AND people.primary_email IS NULL;
  ```
- This catches emails regardless of which source originally inserted them.
