# Forex RSS-to-DB validation reference

## Session pattern (2026-09-11)

When direct Reddit/X access is unavailable, use the skill's podcast-RSS fallback, then validate before writing. A search-term hit is only a lead candidate; it is not yet a prospect.

### Candidate gate

1. Require a real personal name, not a show title, handle, brand, or generic role address.
2. Require a public email from the feed owner/contact metadata or an official contact page.
3. Resolve the email domain with DNS; DNS success is necessary but not sufficient.
4. Inspect the feed title, description, and recent episode titles/descriptions. Confirm explicit trading relevance, preferably forex, currency pairs, market structure, order flow, risk management, or trading strategy.
5. Reject obvious false positives from entrepreneurship, self-improvement, audiobooks, comedy, or generic investing feeds.
6. Reject generic business inboxes when a personal owner name cannot be tied to the address.

### Deduplication gate

Query both email and name before insertion. `people.people` does not contain the `email` column; join `people.emails` to inspect addresses. Name-only matches are unsafe because the database contains many repeated common-name records. Prefer:

```sql
SELECT p.id, p.first_name, p.last_name, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE lower(e.email) = lower(:email);
```

Also check the exact first/last-name pair, but do not treat a name match as an email duplicate.

### Database write and verification

Use `psql -v ON_ERROR_STOP=1` so a failed insert stops the batch. Follow the user's requested three-step shape when supplied: insert the person, retrieve the generated ID, then insert the email with `ON CONFLICT DO NOTHING`. Do not invent an email column on `people.people`; if the schema supports `primary_email`, set it only when the user's requested shape allows it.

After writing, verify with a join and a count:

```sql
SELECT p.id, p.first_name, p.last_name, p.source, p.tags, p.status, e.email, e.source
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.id BETWEEN :first_id AND :last_id
ORDER BY p.id;

SELECT count(*)
FROM people.people
WHERE id BETWEEN :first_id AND :last_id
  AND source = 'forex-scout'
  AND tags @> ARRAY['forex']::text[]
  AND status = 'new';
```

### Source reporting

Report the actual fallback used and any inaccessible requested source separately. Do not imply that RSS prospects came from Reddit, X, or YouTube. A successful fallback is a valid result only when relevance, email, DNS, and deduplication checks all pass.
