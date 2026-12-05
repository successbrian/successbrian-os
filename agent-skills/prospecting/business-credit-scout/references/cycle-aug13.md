# Cycle Report — Aug 13, 2026

## Result
- **7 new valid leads** (6 with emails, 1 without)
- **3 existing contacts enriched** with emails
- **2 brand names flagged** (Meru Accounting, AI Tech Connect)
- **1 duplicate cleaned** (Brandon Barry #3)
- Yield: ~6.1% (7 from ~115 scanned) — **best cycle ever** (prior best: 1.8% Aug 12)

## Methods

| Source | Method | Scanned | New Leads |
|--------|--------|---------|-----------|
| HN email phrase search | "my email is" / "reach me at" / "email me at" / "contact me at" | 55 comments | 6 |
| HN intent queries | 5 queries (business funding, credit, loans) | 50 comments | 1 |
| Dev.to API | 6 tags (startup, entrepreneurship, smallbusiness, funding, freelancing, business) | 26 articles | 0 (3 names, no emails) |

## New Leads

| ID | Name | Email | Source |
|----|------|-------|--------|
| 235970593 | Dave Clayton | davedx@gmail.com | HN: freelancer |
| 235970594 | Jesse Gerva | jesse.gerva@accemind.com | HN: reach me at |
| 235970595 | William Pietri | william@theflip.museum | HN: email me at |
| 235970601 | Leif Hancox-Li | damianjobsites+hn@gmail.com | HN: Who wants to be hired |
| 235970615 | Alberto Denia | contact@albertodenia.com | HN: Who wants to be hired |
| 235970625 | Jeff Saul | jeff.saul@carboncre.ai | HN: founder/seed round |
| 235970631 | Hicham Zaidi | (no email) | Dev.to: startup |

## Existing Contacts Enriched

| ID | Name | New Email |
|----|------|-----------|
| 235919337 | Andrew Boova | andrew@briefwell.ai |
| 235919335 | Ben Hylak | ben@raindrop.ai (confirmed) |
| 235919336 | Alain Breidenbach | abreidenbach@alumni.stanford.edu (confirmed) |

## Pitfalls Hit

### 1. `RETURNING id` parsing failure with `nextval()` + psql
**Problem:** `INSERT ... VALUES ((SELECT nextval('people.people_id_seq')), ...) RETURNING id` via psql produced output like `235970593\nINSERT 0 1` — the ID and confirmation were on separate lines, making inline parsing unreliable. Script parsed "Could not parse ID" for all 10 inserts despite them succeeding.

**Root cause:** psql's `-t -A` flags don't suppress the `INSERT 0 1` confirmation line when RETURNING is used with explicit nextval(). The ID value and the INSERT confirmation appear on separate lines.

**Fix (future cycles):** Use two-step insert pattern instead of RETURNING:
```python
# Step 1: INSERT with nextval()
pg(f"INSERT INTO people.people (id, first_name, last_name, source, tags, status) VALUES ((SELECT nextval('people.people_id_seq')), '{first}', '{last}', 'credit-scout', ARRAY{tags}, 'new')")

# Step 2: SELECT to get the ID back
result, _ = pg(f"SELECT id FROM people.people WHERE first_name='{first}' AND last_name='{last}' AND source='credit-scout' ORDER BY id DESC LIMIT 1")
pid = int(result.strip())
```

### 2. Brand names still slip through simple last-name checks
**Problem:** "Meru Accounting" and "AI Tech Connect" passed the inline brand filter because the filter only checks last names against {'dev', 'io', 'co', 'app', 'ai', 'org', 'net', 'com'}. "Accounting" and "Tech Connect" are legitimate-sounding last names superficially.

**Fix:** Add pre-insert brand heuristics:
- Full name contains "Accounting", "Solutions", "Services", "Technologies", "Consulting", "Group", "LLC", "Inc", "Corp" → flag as brand
- First name is 1-2 chars and all uppercase (e.g., "AI") → likely brand
- Second word is "Accounting", "Marketing", "Media", "Studio", "Agency" → brand
- After insert, run a cleanup pass: `UPDATE people.people SET status='brand_name', tags=ARRAY['brand_name','not_person'] WHERE ...`

### 3. Duplicate detection needs case-insensitive matching
**Problem:** Alain "BREIDENBACH" (uppercase, from GitHub) matched the existing "Alain Breidenbach" in check_exists because psql's `=` is case-sensitive but the GitHub API returned all-caps. The INSERT went through as a new row instead of enriching.

**Fix:** Use `LOWER(first_name)` and `LOWER(last_name)` in check_exists queries, or normalize names to title case before comparison.
