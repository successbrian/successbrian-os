# Cycle Report — Aug 12, 2026

## Result
- **9 new leads** (8 with emails, 1 without)
- **2 emails added** to existing contacts (Brandon Barry, Kevin Fee)
- Yield: ~0.9% (9 leads from ~1,000 scanned across all sources) — best cycle in weeks

## Methods That Worked

| Source | Method | Authors Scanned | New Leads |
|--------|--------|----------------|-----------|
| HN email phrase search | "my email is" / "reach me at" | ~500 comments | 8 |
| HN bootstrapped/freelancer | intent + email in comment | ~200 comments | 0* |
| HN Ask HN | funding/seeking stories | ~50 stories | 0 |
| HN Show HN | recent launches | ~50 posts | 0 |
| Dev.to API | 6 tags (fresh + top) | ~110 articles | 1 |
| Dev.to freelancing tag | fresh articles | ~15 articles | 0** |

*One "Zhikun Dev" came from bootstrapped query, but the email was found via the "reach me at" pattern within the comment.
**"flat cash" was briefly inserted then deleted — brand name, missed by inline filter (no is_brand_name() check in that code path).

## Key Findings

### 1. Email phrase search IS the new primary method
Intent-based queries ("business credit", "need funding") produced ZERO leads this cycle. Every HN lead came from searching for the phrases people use when they want to be contacted. This is a fundamental shift from the approach documented in Aug 11.

### 2. Dev.to remains low-yield but not zero
"Shaojie Gong" came from Dev.to startup tag. No email found — tagged `needs_email`. Dev.to authors rarely have website_url or github_username set (most were None this cycle), making email discovery nearly impossible without those fields.

### 3. "fresh" vs "top" sort on Dev.to
The "entrepreneurship" tag returned 20 articles — 10 of them from the same author (Ido Barkan). Use "top" sort to diversify or accept duplicates.

### 4. Brand filtering must be applied consistently
The "flat cash" insertion happened because the code path for Dev.to freelancing didn't call `is_brand_name()` — it used a simpler inline check that missed all-lowercase multi-word names. Always route through the full brand filter.

### 5. GitHub name resolution edge case: "Dev" surname
`zhikun.dev@gmail.com` resolved to GitHub display name "Zhikun Dev" — likely "Zhikun (Developer)" truncated. The email is valid but the last name is suspect. Flag for manual review.

## New Leads (IDs 235919335–235919713)

| ID | Name | Email | Source |
|----|------|-------|--------|
| 235919335 | Ben Hylak | ben@raindrop.ai | HN: CTO of Raindrop |
| 235919336 | Alain Breidenbach | abreidenbach@alumni.stanford.edu | HN: Dr. Aaron Breidenbach |
| 235919337 | Andrew Boova | andrew@briefwell.ai | HN: reach me at |
| 235919345 | Johannes Spielmann | j@spielmannsolutions.com | HN: freelancer |
| 235919346 | Mar Kec | mark@merelyllc.com | HN: freelancer |
| 235919347 | Mahdi Pourismaiel | mpourismaiel@gmail.com | HN: freelancer |
| 235919348 | Eduardo Lemos | eduardo.lemos@adabeat.com | HN: consulting |
| 235919349 | Shaojie Gong | (no email) | Dev.to: startup |
| 235919713 | Zhikun Dev | zhikun.dev@gmail.com | HN: bootstrapped |

## Emails Added to Existing

| ID | Name | New Email |
|----|------|-----------|
| 229995242 | Brandon Barry | ben@bookdna.com |
| 235267378 | Kevin Fee | kevin@authoryze.ai |

## Pitfalls Hit

### 1. fetch_url() signature mismatch in execute_code
First script defined `fetch_url(url, timeout)` but later called `fetch_url(url, timeout=8, headers={...})`. Fixed by adding `headers=None` parameter. Each execute_code call is a fresh namespace — redefine the function fully each time.

### 2. Dev.to "fresh" returns duplicate authors
Same author can appear 8-10 times when they post a series. Either dedup by `user_id` or use "top" sort for variety.

### 3. SEARXNG still unavailable in cron
Confirmed: web_search and web_extract fail silently. All data came from direct urllib.request calls.
