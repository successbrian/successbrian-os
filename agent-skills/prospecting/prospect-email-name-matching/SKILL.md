---
name: prospect-email-name-matching
description: "Name-matching email filter for database prospect dedup."
version: 1.0.0
author: Altair
created_by: agent
category: prospecting
tags: [dedup, email-validation, name-matching, got-backup, database-query]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Strict Name-Matching Email Filter for Database Prospects

## Purpose
When prospecting from large database tables (e.g., `people.people` with 405M+ rows), raw `COUNT(*)` of records with `primary_email IS NOT NULL` gives misleadingly large reserve pool numbers. The strict name-matching algorithm filters to only records where BOTH the first name AND last name appear in the email local-part — the quality gate for deployable Got Backup leads.

## The Critical Filter

```sql
SELECT first_name, last_name, occupation, primary_email, city, state
FROM people.people
WHERE source = 'fresno_search'
AND lower(occupation) LIKE '%<profession>%'
AND primary_email IS NOT NULL
AND primary_email != ''
AND lower(first_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
AND lower(last_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
AND lower(primary_email) NOT IN (<deployed_emails_list>)
LIMIT 20;
```

### How it works
1. `SPLIT_PART(primary_email, '@', 1)` extracts the local-part (before @)
2. `string_to_array(..., '.')` splits the local-part on `.` (e.g., `erika.ireland` → `['erika', 'ireland']`)
3. `lower(first_name) = ANY(...)` checks if the first name appears as a segment
4. `lower(last_name) = ANY(...)` checks if the last name appears as a segment
5. Both conditions must be true — this is why counts drop dramatically

## Common Pitfall (Learned Cycle #608)

**DO:** Query with the name-matching filter FIRST, then report counts.
```sql
-- Correct approach
SELECT COUNT(*) FROM people.people
WHERE source = 'fresno_search' AND lower(occupation) LIKE '%dietitian%'
AND primary_email IS NOT NULL
AND lower(first_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
AND lower(last_name) = ANY(string_to_array(lower(SPLIT_PART(primary_email, '@', 1)), '.'))
-- Result: 3 fresh dietitians (not 108)
```

**DON'T:** Report raw email-bearing counts as reserve pool.
```sql
-- Wrong approach (overcounts 36x)
SELECT COUNT(*) FROM people.people
WHERE source = 'fresno_search' AND lower(occupation) LIKE '%dietitian%'
AND primary_email IS NOT NULL
-- Result: 140 (includes emails like "reception@dietitian.com", "info@clinic.com")
```

## Deployed Emails Dedup

Always extract deployed emails before querying to avoid re-deploying:

```bash
grep -oP '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b' \
  /home/successbrian/gotbackup-agent-output/leads-found.md | \
  sort -u > /tmp/deployed_emails.txt
```

Load into a temp table:
```sql
CREATE TEMP TABLE deployed_emails (email text PRIMARY KEY);
\copy deployed_emails FROM '/tmp/deployed_emails.txt'
```

Then exclude:
```sql
AND lower(primary_email) NOT IN (SELECT lower(email) FROM deployed_emails)
```

## Name-Level Dedup

Also deduplicate at the name level — the same person may appear with different email rows:
```sql
-- Check for duplicate names already deployed
SELECT first_name, last_name FROM leads_found_table
WHERE lower(first_name || ' ' || last_name) = lower(%new_first || ' ' || %new_last)
```

## Impact by Profession (Cycle #608 Verified)

| Profession | Raw Email Count | Name-Matched Count | Reduction |
|------------|----------------|-------------------|-----------|
| Dietitians (fresno_search) | 140 | 3 | 97.9% |
| Optometrists (fresno_search) | 99 | 5 | 94.9% |
| PA-C (fresno_search) | 5 | 1 | 80.0% |
| Chiropractors (fresno_search) | 113 | 7 | 93.8% |
| Counselors/SW (fresno_search) | 579 | 8 | 98.6% |

## Email Validation for Scraped Sources

When extracting emails from non-traditional sources (HN profiles, blog website contact pages, comment sections), the raw regex output contains many false positives. Apply these filters BEFORE any DB lookup:

```python
def extract_valid_emails(text):
    raw = re.findall(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', text)
    valid = []
    for e in raw:
        if '..' in e:                    # wght@100..900 (CSS font value)
            continue
        domain = e.split('@')[-1]
        if re.match(r'^[\d.]+$', domain):  # wght@999.999
            continue
        if 'css' in domain:               # CSS property values
            continue
        if any(b in e.lower() for b in [   # generic non-personal contact
            'noreply@', 'bounce@', 'support@', 'admin@', 'info@',
            'webmaster@', 'hostmaster@', 'postmaster@', 'web@',
            'hello@', 'kontakt@',          # kontakt@marginalia.nu = generic
            'comments@'                   # comments@paulstamatiou.com = blog-comment mail
        ]):
            continue
        if e.split('@')[-1].endswith('.social'):  # rcarmo@mastodon.social
            continue
        valid.append(e)
    return valid
```

### False Positives to Watch For

| Pattern | Example | Why It's Wrong | Fix |
|---------|---------|---------------|-----|
| CSS font values | `wght@100..900` | Regex matches `wght@100..900` from `font-weight: 100 900` | Filter: `..` in email, domain is numeric |
| External domain leak | `weblog@aaronsw.com` | Found on a contact page that *links* to Aaron Swartz's site, not the blogger's own domain | Verify email domain matches the blogger's own website domain |
| Generic contact | `kontakt@marginalia.nu` | "kontakt" = generic contact form address, not personal | Filter: `kontakt@`, `comments@`, `hello@` are generic |
| Social network | `rcarmo@mastodon.social` | Mastodon username@instance, not a personal email | Filter: `.social` TLD or known Mastodon instances |
| Blog comment email | `comments@paulstamatiou.com` | Valid email but used for blog comments, may auto-respond | Acceptable for contact scouting, but flag as lower priority |

### Name Extraction Patterns for Non-Traditional Sources

```python
def extract_name(about, html=None):
    # 1. "Hi, I'm FirstName LastName" pattern
    m = re.match(r'.*[Hh]i[,\s]+I\'?m\s+(\w+)\s+(\w+)', about)
    # 2. "Name: FirstName LastName" pattern
    m = re.search(r'[Nn]ame:?\s*([A-Z][a-z]+)\s+([A-Z][a-z]+)', about)
    # 3. "FirstName LastName -" at start of about
    m = re.match(r'^([A-Z][a-z]+)\s+([A-Z][a-z]+)\s+[-–]', about)
    # 4. From website JSON-LD <script type="application/ld+json">
    m = re.search(r'"name":\s*"([A-Z][a-z]+ [A-Z][a-z]+)"', html or '')
    # 5. From <title> tag: "FirstName LastName | blog"
    m = re.match(r'^([A-Z][a-z]+)\s+([A-Z][a-z]+)\s*[|–-]', title_text)
    # 6. Derive from domain: eatonphil.com → Phil Eaton
    m = re.match(r'^([a-z]+)([A-Z][a-z]+)$', domain_name)  # camelCase split
    # 7. Derive from domain: alinpanaitiu.com → Alin Panaitiu
    #    Check if email local part contains the first segment
```

### HN Blog Scouting Specific Patterns

When mining HN "Ask HN: share your personal blog" posts (e.g. id=36575081, ~1,810 comments):

1. **Algolia API caps at ~1,000 results** — pages beyond 1000 return 0 hits. Use Firebase `item/{id}` API for comments beyond the Algolia limit.
2. **Firebase API rate limit** — ~80 req/min. Use `time.sleep(0.2)` between sequential requests, `max_workers=15` for concurrent.
3. **Blog URL extraction** — HN comment text uses HTML with `<a href="...">` tags. Extract `href` values and decode `&#x2F;` → `/`. Also extract bare URLs with regex.
4. **Homepage vs blog post URLs** — URLs without `/blog`, `/post`, `/article`, `/202x/` paths are more likely homepage. Check `/contact` and `/about` paths on those.
5. **Name from website** — Many bloggers have `<h1>` or `<title>` tags with their name. JSON-LD `author.name` is most reliable.

See `references/hn-blog-scouting-validation.md` for the full technique reference and `references/hn-blog-prospects-found.md` for the session's verified prospect list.

## Email Handling Notes

To maintain high-quality email data and prevent noise:
- The enrichment pipeline validates each email with a regex that rejects obvious false positives (CSS font values like `wght@100..900`, numeric domains, generic contacts such as `info@` or `support@`, and `.social` TLDs).
- After validation and deduplication, only the first five distinct email addresses per person are stored in `people.emails` (`MAX_EMAILS_PER_PERSON = 5`). The full list remains available in the `extra_data → msv_emails` JSONB array for debugging.
- When querying for deployable leads, always combine the name‑match email filter with the deployed‑email exclusion to avoid re‑contacting already‑mailed addresses.


## See Also
- `gotbackup-prospecting` — main heartbeat skill (references/cycle-608-name-matching-pitfall.md)
- `gotbackup-leads-file-safety` — file safety rules for leads-found.md
- `blog-lead-scouting` — umbrella skill for blog prospecting pipeline