# Query Patterns — Proven Effective (Aug 11, 2026)

## HN Algolia Queries That Produced Leads

### Intent-focused queries (ask_hn, story, show_hn + comment)
These queries found people actively seeking funding/building businesses:

```python
queries = [
    "how to get business credit",
    "building business credit",
    "business credit card recommendations",  
    "need business loan",
    "funding my startup",
    "raise capital small business",
    "llc business credit",
    "eidl loan business",
    "nav business credit",
    "divvy business credit",
]
```

### Email-in-comment queries (HIGHEST yield per hit)

These found comments containing emails + business/funding context:

```python
queries = [
    "business credit email",
    "funding my startup contact",
    "business loan reach out",
    "seed funding email me",
    "small business help contact",
    "startup funding reach",
]
```

### Email Phrase Search — #1 OVERALL YIELD (Discovered Aug 12, 2026)

**Run these FIRST every cycle.** Searching for exact phrases people use when they WANT to be contacted outperforms all intent-based queries combined. Aug 12: 8/9 leads from this method.

```python
phrase_queries = [
    "my email is",       # #1 producer — cleanest signal
    "reach me at",       # Very strong — people inviting contact  
    "email me at",       # Common in freelance/solo founder posts
    "contact me at",     # Moderate — filter USERNAME@example.com
]
```

Always `tags=comment`, `numericFilters=created_at_i>1700000000`. Filter `hn@ycombinator.com` and corporate domains (`@amd.com`, `@adyen.com`).

### Bootstrapped/Freelancer Queries (Moderate Yield)

```python
queries = [
    "bootstrapped founder email",
    "indie hacker contact",
    "freelance developer email me",
    "consulting services contact",
]
```

## What DIDN'T Work

- `restrictSearchableAttributes=comment_text` — produced mostly irrelevant old comments mentioning business credit in passing. Omit this parameter.
- Generic queries like "business credit" with no intent signal — too broad, pulled in financial news commentary.
- `numericFilters=created_at_i>1735689600` (2025 cutoff) — too restrictive, missed good 2024 leads.

## Best `numericFilters`
Use `created_at_i>1672531200` (2023-01-01) — captures the sweet spot of post-pandemic entrepreneurs without pulling ancient 2010-2015 content.

## GitHub Cross-Reference Results (Aug 11)

| HN Username | GitHub Name | Email Found | Method |
|---|---|---|---|
| ziyadparekh | Ziyad Parekh | ziyad@paylias.xyz | HN comment |
| Ritwq | Ritwik Punjwani | workritwikpunjwani@gmail.com | HN comment |
| johnwheeler | John Wheeler | john@demo.fun | HN comment |
| vinodvarma24 | Vinod Varma | vinod@talktodata.ai | HN comment |
| muragekibicho | Murage Kibicho | murage.kibicho@leetarxiv.com | HN about |
| Surpagos | Kevin (last name unknown) | kevin@cocopago.app | HN comment |
| BrentOeyen-CA | Brent Oeyen | info@creditanalytics.org | Website scrape |
| traceimpact1 | Jonathan Rosado | info@traceimpactconsulting.com | Website scrape |
| Kevan12 | Baptiste Kevan | baptistekevan2@gmail.com | HN comment |

## Web Scrape Pattern

```python
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=10) as resp:
    html = resp.read().decode('utf-8', errors='ignore')
    emails = set(EMAIL_RE.findall(html))
```

Fall back to HTTP if HTTPS fails with TLS errors (e.g., cocopago.app had TLS internal error but HTTP was unreachable too).

## DB Insert Pattern (working)

```python
# No 'notes' column! Use only: first_name, last_name, source, tags, status
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('Fn', 'Ln', 'credit-scout', ARRAY['business_credit','entrepreneur','founder'], 'new') 
RETURNING id;

# Get the ID
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' ORDER BY id DESC LIMIT 1;

> **psql `-c` RETURNING pitfall (Aug 27):** `psql -t -A -c "INSERT ... RETURNING id"`
> prints BOTH the id AND the `INSERT 0 1` command tag to stdout (the `-t` tuples-only
> flag does NOT suppress the command tag). Capturing that output gives a value like
> `"270043801\nINSERT 0 1"` which silently corrupts the downstream email INSERT
> (person row inserted, email never linked). **Fix: add `-q`** — `psql -t -A -q -c` —
> or parse only the leading integer / first line. Always re-verify with a
> `LEFT JOIN people.emails` after insert to confirm the email actually linked.

# Insert email
INSERT INTO people.emails (person_id, email, source) 
VALUES (ID, 'email', 'credit-scout') ON CONFLICT DO NOTHING;
```

## Session Stats

### Aug 11
- Raw hits scanned: ~500 across 16 query variants
- Unique authors: ~365
- Emails found: 9 (from comments + web scrape)
- New prospects added to DB: 7
- Yield: ~1.4%

### Aug 12 (Email Phrase Method)
- Raw hits scanned: ~500 across email phrase searches
- Emails found: 10 (8 from HN phrase search, 1 from Dev.to, 1 from bootstrapped)
- New prospects added to DB: 9
- Emails added to existing: 2
- Yield: ~1.8% (best cycle in weeks)
- **Key insight:** Intent queries produced ZERO; all HN leads came from "my email is" / "reach me at" phrase search
