# Session 2026-08-25 — Forums / Fediverse / Search / Email repos

## Result
34 net-new prospects (people + emails) from 7 fresh repos. All personal/named emails, 0 dupes, 0 orphans after recovery.

## Repos harvested (fresh, untapped categories)

| Repo | Category | Commits | Qualified (post-filter) | Notes |
|------|----------|---------|--------------------------|-------|
| discourse/discourse | Forum (community/readership) | 1600 (deepened) | 9 | Very active; `--depth=100` gives only ~1 day of history. Deepen to 1500+ for real yield. |
| mastodon/mastodon | Fediverse microblog (content publishing) | 1600 (deepened) | 13 | Same shallow-history issue. Deepen. Founder Eugen Rochko skipped (zeonfederated.com). |
| meilisearch/meilisearch | Blog search/discovery | 1838 | 4 | Drop @meilisearch.com company emails + `.local` hostname junk + @apache.org org emails. |
| postalserver/postal | Self-hosted email/newsletter | 107 | 3 | Small team. Founder Adam Cooke has personal (adam@adam.ac) + work (adam@krystal.io) — keep personal only. |
| phpbb/phpbb | Forum | 2225 | 4 | Drop @google.com corporate email. |
| mybb/mybb | Forum | 5878 | 32 | **Best find this session.** Rich contributor pool. |
| typesense/typesense | Search | 124 | 1 | Small core team, drop @typesense.org/@typesense.com. |
| vanilla/vanilla | Forum | — | FAIL | auth-gated ("could not read Username"). |
| vanillaforums/vanilla | Forum | — | FAIL | also auth-gated. Skip permanently. |

## PITFALL (CRITICAL): `currval()` is SESSION-scoped

`SELECT currval('people.people_id_seq')` in a **separate `psql -c` subprocess call** opens a NEW Postgres session where the sequence was never advanced — so `currval()` fails with `ERROR: currval of sequence "people_id_seq" is not yet defined in this session`.

The insert loop `psql -c "INSERT..."` then `psql -c "SELECT currval(...)"` (two subprocess invocations) inserts the person but fails to fetch the ID, silently skipping the email insert. Result: orphan people rows with no email.

**Correct patterns:**
1. `INSERT INTO people.people (...) VALUES ((SELECT nextval('people.people_id_seq')), ...) RETURNING id;` — parse the LAST numeric line (the `INSERT 0 1` line leaks to line 1 even with `-t -A`).
2. Or two-pass: insert people, then match back `SELECT id FROM people.people WHERE first_name=... AND last_name=... AND source='blog-scout' ORDER BY id DESC;` and insert emails in a separate pass.

**Recovery (orphans already created):** people rows exist without emails. Match by (name, source='blog-scout'), SELECT id, INSERT email. Verify with:
```sql
SELECT COUNT(*) FROM people.people p
LEFT JOIN people.emails e ON e.person_id = p.id
WHERE p.source='blog-scout' AND p.id > START_ID AND e.id IS NULL;  -- should be 0
```

## New junk/institutional domains dropped this session
- University/student: `@tecnico.ulisboa.pt`, `@ds.study.iitm.ac.in` (student-ID local part `24f1000637`)
- Org: `@apache.org`, `@broadcom.com` (kept actually), `@google.com`, `@zeonfederated.com` (Mastodon founder), `@krystal.io` (founder work)
- Junk local-part / hostname: `@anants-mac-mini.local` (mDNS, not routable)
- Pseudonym: "Socks the Fox" `<jade@socksthefox.net>` (fursona)
- Quote artifact in name: `Yu 'noyle' Liu` → clean to `Yu Liu`

## DB IDs
265230403–265230436 (34 rows).
