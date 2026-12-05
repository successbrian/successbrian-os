# Email Phrase Search — Highest-Yield HN Pattern (Discovered Aug 12, 2026)

## Discovery

After months of near-zero yield from intent-based HN queries ("business credit", "need funding", "raise capital"), a new approach was tested: searching HN comments for explicit email-offering phrases. Result: **8 leads in one cycle** vs 0-1 from intent queries alone.

## The Pattern

People who are ACTIVELY soliciting contact in HN comments use predictable phrases. These phrases are the signal — the surrounding context provides the business/funding relevance:

| Phrase | Yield (Aug 12) | Notes |
|--------|---------------|-------|
| `"my email is"` | 2 leads | Cleanest — usually followed directly by email |
| `"reach me at"` | 4 leads | Very strong — people inviting contact |
| `"email me at"` | 2 leads | Common in freelance/solo founder posts |
| `"contact me at"` | mixed | Watch for `USERNAME@example.com` placeholders |

## Query Construction

```python
# Use exact phrase matching in HN Algolia search
queries = [
    "my email is",
    "reach me at", 
    "email me at",
    "contact me at",
]

# Full URL pattern
url = f"https://hn.algolia.com/api/v1/search?query={urllib.parse.quote(phrase)}&tags=comment&hitsPerPage=10&numericFilters=created_at_i>1700000000"
```

**Critical:** Use `tags=comment` — story text rarely contains these phrases. Use a wide date filter (`1700000000` = Nov 2023) to catch all recent content.

## Filtering False Positives

Many hits are job postings or YC announcements. Filter these emails:

```python
skip_domains = {'hn@ycombinator.com', 'username@example.com', 'USERNAME@example.com',
                'example@example.com'}
# Also skip: @amd.com, @adyen.com, @stanford.edu — these are corporate/university
# employees, not business owners seeking credit
```

Corporate emails (`@amd.com`, `@adyen.com`) indicate job postings, not founders. Personal domains, Gmail, and startup domains are the targets.

## Adding Business Context Filtering (Key Enhancement)

To increase yield from email phrase searches, always filter for business/funding context in the comment text. People who include contact information in HN comments about business topics are far more likely to be founders/seeking credit.

```python
# Add this filter after extracting emails from comment text
business_keywords = [
    'startup', 'founder', 'business', 'company', 'funding', 'credit', 
    'loan', 'entrepreneur', 'revenue', 'sba', 'capital', 'investor', 
    'venture', 'seed', 'series', 'pitch', 'demo day', 'incorporation',
    'llc', 'sole proprietor', 'freelance', 'consultant', 'client',
    'product', 'saas', 'app', 'platform', 'mvp', 'beta', 'launch',
    'bootstrapped', 'side hustle', 'passive income', 'equity', 'valuation'
]

# Only keep emails from comments that contain business context
if not any(keyword in comment_text.lower() for keyword in business_keywords):
    continue  # Skip this comment - likely not a business owner seeking credit
```

This filtering technique was validated in Aug 2026 and significantly improves the signal-to-noise ratio when combined with email phrase searches.

## Reverse Name Inference Fallback

When GitHub API returns no name for a username, try inferring from the email:

```python
# PREFERRED: GitHub name resolution
name, gh_email, blog = resolve_github_name(username)

# FALLBACK: parse from email local part
if not name:
    email_local = email.split('@')[0]
    if '.' in email_local:
        parts = email_local.split('.')
        first = parts[0].capitalize()
        last = parts[-1].capitalize()
        name = f"{first} {last}"
```

**Warning:** This produces false positives. "Dev" as a surname (e.g., `zhikun.dev@gmail.com` → "Zhikun Dev") may be a truncated display name like "Zhikun (Developer)". Flag these for review.

## Aug 12 Cycle Results

- 8 leads from email phrase search (HN)
- 1 lead from Dev.to API
- 2 emails added to existing DB contacts
- Total: 9 new, 2 enriched

See `references/cycle-aug12.md` for full breakdown.

## Aug 28 Validation — Expanded Phrase Set & Scale

The phrase set was expanded to 8 phrases and run at scale (50 hits/phrase, recent content filter):

| Phrase | Hits/50 | Notes |
|--------|---------|-------|
| `\"my email is\"` | ~20 | Cleanest — direct email follows |
| `\"reach me at\"` | ~20 | Very strong — active contact solicitation |
| `\"email me at\"` | ~20 | Freelance/solo founder posts |
| `\"contact me at\"` | ~20 | Mixed — watch for placeholders |
| `\"ping me at\"` | ~20 | Technical founders |
| `\"shoot me an email\"` | ~20 | Casual but intentional |
| `\"drop me an email\"` | ~20 | Similar to above |
| `\"happy to chat\"` | ~20 | Open to conversation |

**Combined yield:** 166 unique prospects with valid emails from 400 comments scanned.

**Validated API pattern (use this):**
```python
url = f"https://hn.algolia.com/api/v1/search?query={urllib.parse.quote(phrase)}&tags=comment&hitsPerPage=50&numericFilters=created_at_i>1722000000"
# 1722000000 = Aug 2024 — adjust forward for recency
```

**Obfuscated email patterns handled:**
- `"username at domain dot com"` → `username@domain.com`
- `"my username at 'pm' dot 'me'"` → `username@pm.me`
- `"work @ bharatoff DOT NET"` → `work@bharatoff.net`

**Aug 28 Cycle Results:**
- 9 new inserts (all founder/entrepreneur tier)
- 9 deduped (already in DB from prior cycles)
- Total credit-scout prospects in DB: 8,122

## DB Insert Pattern (working)

> **Tip:** Before inserting a new person, check if the email already exists in `people.emails` (any source) to avoid creating duplicate person records. If found, consider updating the person's tags instead of inserting a new record.

```python
# No 'notes' column! Use only: first_name, last_name, source, tags, status
# Check if email already exists; if so, skip inserting new person (or update tags).
# Example using psql:
#   EXISTS=$(psql -t -A -c "SELECT 1 FROM people.emails WHERE email='$$email$$'");
#   if [ -n "$EXISTS" ]; then
#       echo "Email exists, skipping"
#       # optionally update tags
#       continue
#   fi

INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('Fn', 'Ln', 'credit-scout', ARRAY['business_credit','entrepreneur','founder'], 'new') 
RETURNING id;

# Get the ID
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' ORDER BY id DESC LIMIT 1;

# Insert email
INSERT INTO people.emails (person_id, email, source) 
VALUES (ID, 'email', 'credit-scout') ON CONFLICT DO NOTHING;
```
