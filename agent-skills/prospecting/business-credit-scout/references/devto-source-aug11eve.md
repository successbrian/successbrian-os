# Dev.to API — Working Source (Discovered Aug 11 Eve, 2026)

## Why Dev.to

Discovered when HN pool saturated to 0% yield. Dev.to REST API returns JSON with full author profiles — real names, website URLs, GitHub usernames, Twitter handles. No rate limit observed. No auth required. This is now the **second confirmed working source** alongside HN Algolia.

## API Endpoints

```
GET https://dev.to/api/articles?tag={tag}&per_page=20&state=fresh    # newest
GET https://dev.to/api/articles?tag={tag}&per_page=20&top=7          # top this week
```

## Working Tags (business/funding niche)

`business`, `startup`, `funding`, `finance`, `entrepreneurship`, `smallbusiness`, `saas`, `fintech`, `investing`, `freelancing`, `payments`, `accounting`

## Author Data Structure

Each article returns a `user` object:

```json
{
  "name": "Dean Lee",           // Real name (may be brand — filter)
  "username": "deanlee",        // Unique handle
  "twitter_username": null,     // Often available
  "github_username": "DeanLee01", // Cross-ref for real identity
  "website_url": "https://www.deanlee.info", // Scrape for email
  "user_id": 4032825
}
```

## Filtering Brands vs Real People

Dev.to has heavy brand/organization presence. Skip these words in `name`:

```python
skip_words = ['inc', 'ltd', 'llc', 'corp', 'studio', 'agency', 'team', 'group',
              'solutions', 'digital', 'official', 'app', 'news', 'magazine',
              'capital', 'partners', 'fund', 'searchrush', 'plus', 'lab', 'labs',
              'hub', 'network', 'cloud', 'data', 'tech']
```

Also skip: single-word names, non-capitalized names, names with "A.I" or protocol-sounding terms.

## Email Discovery

1. **Website scrape**: If `website_url` is set, scrape the homepage for email regex matches
2. **GitHub API**: If `github_username` is set, fetch `https://api.github.com/users/{username}` for `email` field
3. **GitHub blog**: If no email but `blog` is set on GitHub profile, scrape that

## DB Dedup

ALWAYS check `people.people` before inserting. The DB has ~203M entries. Dev.to yield is better than HN (~10-15% net-new vs <0.2%) but still expect many hits to already exist.

## Session Stats (Aug 11 Eve)

- Articles scanned: ~115 across 6 tags
- Unique authors: 97
- After brand filtering: ~50 real-person names
- Already in DB: 36
- Genuinely new: 14 (but 0 inserted after strict validation — many edge-case brand names)
- Emails found via website scrape: 4 out of ~20 attempts

## Session Stats (Aug 12)

- Articles scanned: ~110 across 7 tags (business, startup, funding, entrepreneurship, smallbusiness, saas, freelancing)
- Unique authors (after dedup): ~40 (heavy duplication)
- New leads: 1 (Shaojie Gong — no email, tagged needs_email)
- Yield: <1% — HN email phrase search vastly outperforms Dev.to

## Pitfalls (Aug 12)

### `state=fresh` returns duplicate authors
The "entrepreneurship" tag returned 20 articles — 10 from the same author (Ido Barkan). Dedup by `user_id` before processing, or use `top=7` sort for variety.

### Website/github fields often null
Most Dev.to authors in Aug 12 had `website_url: None` and `github_username: None`. Email discovery through Dev.to alone is extremely limited without these fields.

### Placeholder-email trap from website scrape (Aug 13, 2026 — freshpass)
`scrape_email()` pulls the FIRST regex-valid email off an author's website, but Dev.to author websites frequently contain SAMPLE/template emails, not the author's real address. Two slipped through and were marked junk post-insert:
- `you@fund.com` — local part `you` is a placeholder pronoun, `fund.com` is a generic domain.
- `ornek@isletmeniz.com` — Turkish for `example@yourbusiness.com` (`ornek` = example/sample, `isletmeniz` = your business). Classic template email on a Turkish author's site.

**Fix:** add non-English placeholder words to the junk check (`ornek`, `isletmeniz`, `beispiel`, `ejemplo`, `exemple`, `mailto`) and reject emails whose local part (after lowercasing, before `+`) is exactly a pronoun/template word (`you`, `your`, `me`, `my`, `test`, `example`, `ornek`, `mail`, `email`, `info`) UNLESS the domain itself clearly contains the author's first+last name (the `me@sanjayshankar.me` exemption).

### Brand filter bypass in inline code
One code path used a simpler inline check instead of the full `is_brand_name()` function, allowing "flat cash" (all-lowercase multi-word) through. Always route through the complete brand filter.
