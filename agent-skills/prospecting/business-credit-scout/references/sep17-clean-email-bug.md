# Sep 17 2026 — Clean Email Bug & HN Comment Search Yield

## Bug: clean_email() BAD_TLD_PATTERNS

**Sep 17 bug**: `BAD_TLD_PATTERNS = ['\\.', ...]` used backslash-dot string instead of period char.
This caused `clean_email()` to fail to strip trailing periods from emails like `vinay@loom.com.`
→ all inserts failed with "err" on first run.

**Fix**: Change to `BAD_TLD_PATTERNS = ['.', ',', ';', ')', '(', '"', "'", ' ', '\n']`

## Bug: tags format for text[] columns

**Sep 17 bug**: Using `'business_credit,founder,entrepreneur,show-hn'` (string) instead of
`ARRAY['business_credit','founder','entrepreneur','show-hn']` (array) for PostgreSQL text[] columns.
→ SQL errors on insert.

**Fix**: Always use `ARRAY['tag1','tag2']` format for text[] column values in psql -c commands.

## HN Comment Email Search — Most Productive Method

**Sep 17 results**: HN comment email phrase search yielded 9 inserts from 15 clean emails (60% conversion).
HN about-field name extraction: 0 inserts (names too generic: "Founder", "CEO", "AI").
Show HN + GitHub commit: 0 inserts from 50 founders (HN usernames don't match GitHub).

**Recommended approach**: HN comment email search with multiple query phrases:
- "my email is" founder/startup/business/saas/entrepreneur
- "reach me at" startup/founder
- "contact me" business
- "my email" saas
- "email at" entrepreneur

Clean emails with trailing periods, check duplicates, insert with proper ARRAY tags format.

## DB State (Sep 17)
- Total credit-scout people: 9,691
- Total credit-scout emails: 9,491
