# Crypto direct-clone QA — Sep 10 2026

## Verified run shape

For a mature crypto niche, use direct clone instead of burning GitHub Search/Commits API quota:

```bash
git clone --quiet --filter=blob:none --no-checkout --depth=100 \
  https://github.com/OWNER/REPO.git /tmp/OWNER_REPO
git -C /tmp/OWNER_REPO log --all --format='%an|%ae'
```

Independent repos can be cloned in parallel. Extract author/email pairs from git history, normalize Unicode with NFKD and remove combining marks, then apply email and name filters before DB work.

## Dedup and insert

1. Build the candidate set in memory.
2. Query only the candidate emails in one indexed lookup:
   `SELECT lower(email) FROM people.emails WHERE lower(email) IN (...);`
3. Insert a new person with `RETURNING id`.
4. Insert the email with `ON CONFLICT DO NOTHING`.
5. Verify with a JOIN on `people.people.id = people.emails.person_id`.

Do not scan or dump the whole `people.emails` table, and do not rely on a person-count-only check: the person row can exist while the email insert silently conflicts or fails.

## QA lesson

A name parser admitted `Faimi the Legend Zufarov`; database QA caught it and it was corrected to `Faimi Zufarov`. Add a post-parse name-sanity gate before insertion. Reject phrase-like surname tokens and brand/role artifacts, including `the Legend`, `Crypto`, `Channel`, `Founder`, `Official`, and `Show`. Reject email-local-part-derived names unless the local part clearly represents a real first/last name.

## Reporting discipline

If a requested platform was not actually queried in the current run, report it as `not checked`. Do not turn a GitHub fallback into a claim that Reddit, X/Twitter, or YouTube was checked or produced zero yield.

## Verified outcome

Eight crypto repos produced 92 filtered candidates, 54 net-new emails, and 10 verified inserts. The inserted IDs were 288851253–288851262; all ten had matching person/email rows after JOIN verification. One name required the post-insert correction described above.
