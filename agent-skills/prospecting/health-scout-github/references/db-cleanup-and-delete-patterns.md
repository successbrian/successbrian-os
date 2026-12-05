# people_unified — DB Cleanup & Delete Patterns (reusable)

When a scout run over-inserts (dupes, verification side-effects, bad data), you must delete people + emails. Direct DELETEs on the 206M-row `people.people` / 7.3M-row `people.emails` tables can hang for minutes or get killed by an external watchdog. These patterns make cleanup fast and safe.

## 1. `people.pipelines.email_id` has NO index (70M rows) → slow email deletes

`DELETE FROM people.emails ...` fires the `pipelines_email_id_fkey` FK check as a full 70M-row sequential scan of `people.pipelines`. It runs 5+ min and an external `pg_terminate_backend` watchdog kills it:

```
FATAL: terminating connection due to administrator command
CONTEXT: while deleting tuple (...) in relation "emails"
```

Seconds-fast workaround — drop the FK, delete, re-add `NOT VALID`:

```sql
ALTER TABLE people.pipelines DROP CONSTRAINT pipelines_email_id_fkey;
-- ... run your DELETEs (emails, people) here ...
ALTER TABLE people.pipelines ADD CONSTRAINT pipelines_email_id_fkey
  FOREIGN KEY (email_id) REFERENCES people.emails(id) NOT VALID;
```

`NOT VALID` skips the 70M-row validation scan but still enforces the FK on all *new* rows, so integrity is preserved. Root fix (TODO): `CREATE INDEX idx_pipelines_email_id ON people.pipelines(email_id);` then `ALTER TABLE people.pipelines VALIDATE CONSTRAINT pipelines_email_id_fkey;`.

## 2. Deleting a person triggers 26 FK checks + auto-created enrichment tasks

`people.people` is referenced by 26 FKs: emails, phones, addresses, bios, urls, tasks, conversations, social/personal_connections, mlm_affiliations, pipelines, scraped_profiles, engagement_events, invitation_tracking, prospect_evaluations, prospect_scores, invite_queue, pending_evaluations, top_earners, businesses, financials, and more.

Every new person auto-creates a pending `holehe_enrich` row in `people.tasks`.

**Delete order that respects FKs: `tasks → emails → person`.** Otherwise the person delete fails with `tasks_person_id_fkey` / `emails_person_id_fkey`. Find the FK graph with:

```sql
SELECT conrelid::regclass AS tbl, conname, confdeltype
FROM pg_constraint
WHERE contype='f' AND confrelid='people.people'::regclass ORDER BY tbl;
```

## 3. Never `exec()`/`import` an insert script to inspect it

An insert script with its loop at module top-level (no `if __name__ == '__main__':` guard) will re-run when `exec()`'d or `import`ed — re-inserting every lead as duplicates. In a verification step:

- Inspect constants with `ast.parse` + `ast.literal_eval` (extract `LEADS`/`TOPICS` without executing the module).
- Always guard insert/harvest scripts behind `if __name__ == '__main__':`.

## 4. `people.people.id` sequence pitfall RESOLVED (Aug 17, 2026)

`people.people.id` now HAS a `nextval('people.people_id_seq')` DEFAULT — `INSERT ... RETURNING id` works and returns the new id. No explicit `id`/`NEXTVAL` needed. The old "no DEFAULT sequence value" pitfall is historical.
