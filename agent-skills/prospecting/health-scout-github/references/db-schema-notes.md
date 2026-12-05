# people_unified — Schema Notes (verified Aug 14, 2026)

Shared `people_unified` DB facts that affect scout INSERTs. Verified this cycle via `information_schema.columns` + `pg_constraint`.

## `people.people.id` now HAS a DEFAULT sequence

`id` column: `integer NOT NULL DEFAULT nextval('people.people_id_seq'::regclass)`.

- A plain `INSERT INTO people.people (first_name, last_name, source, tags, status) VALUES (...)` **works** — no explicit `id` or `NEXTVAL` needed.
- `INSERT ... RETURNING id` **works** and returns the new id — BUT when driven from Python `subprocess` (`psql -c "INSERT ... RETURNING id"`), stdout contains the id **and** the `INSERT 0 1` command tag on separate lines. Reusing the raw string as a FK in a follow-up query injects `INSERT 0 1` → syntax error (confirmed Aug 14: person rows inserted but all email rows failed, needed a second pass). Fix: parse only the digit line before reuse, e.g. `pid = [x for x in out.split() if x.isdigit()][0]`. Same trap applies to bash-loop `SELECT id ... LIMIT 1` reuse — `tr -d ' '` is not enough; strip non-digit tokens too.
- The old "id has NO DEFAULT sequence value" pitfall (June 27 2026) is **resolved**. Do not waste a cycle on explicit-NEXTVAL workarounds.

Still true / keep doing:
- After mass deletions the sequence can drift below `max(id)`; fix with `SELECT setval('people.people_id_seq', (SELECT MAX(id) FROM people.people) + 1, true);`.
- `currval()` only resolves within the SAME psql session. If you need person_id for an email row, do person INSERT + email INSERT in one `psql -f` transaction (or use `RETURNING id`), not separate `psql -c` calls.

## `people.emails` has a composite UNIQUE on `(person_id, email)`

Constraint name `emails_person_id_email_key` (UNIQUE on person_id + email).

- `INSERT ... ON CONFLICT DO NOTHING` **does** prevent inserting the same `(person_id, email)` pair twice.
- It does **NOT** prevent the same email address landing under a *different* `person_id` — the classic health-scout failure mode where a re-harvest splits a multi-part name differently ("Sushree Sonali Patra" → different first/last split) and creates a new person row for the same human.
- **Dedup by email address, not by name.** Pre-query `SELECT email FROM people.emails` before inserting; skip any lead whose email already exists regardless of name match.

## Source column convention

Use `source='health-scout'` for both `people.people.source` and `people.emails.source` so runs are attributable. When re-querying a person_id after a plain INSERT, filter `AND source='health-scout'` — first/last name is not unique.
