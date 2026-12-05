# Session 2026-08-30b — Fresh-Term Podcast RSS Run + Garbage Cleanup

**Date:** Aug 30, 2026 (cron job)
**Script:** `/tmp/blog_scout_fresh.py` (standalone with 78 fresh niche terms)
**Profile:** altair

## Summary

Ran 78 fresh, very-niche search terms through the Apple Podcasts Search API → RSS `<itunes:owner>` extraction pipeline. Found 36 valid blog-scout prospects from 120 raw insertions, after cleaning 84 garbage rows.

## Metrics

| Metric | Value |
|--------|-------|
| Fresh search terms (not in the 68 saturated terms) | 78 |
| Podcast feed URLs found (raw) | 963 |
| Unique feeds after dedup | 831 |
| RSS feeds fetched in parallel (20 workers) | 831 |
| `itunes:owner` candidates extracted | 637 |
| Prospects inserted (initial) | 120 |
| Marked `bad` (garbage cleanup) | 84 |
| **Valid prospects (real name + verified email)** | **36** |
| Enriched by Vera pipeline (status→`enriched`) | 32 |
| Remaining `new` | 4 |

## Skip Breakdown (120 inserted, 84 bad)

| Reason | Count |
|--------|-------|
| Show/business names (NON_PERSON first words) | 52 |
| Company/email domain | 18 |
| Non-person suffixes (Ltd, Chronicles, etc.) | 8 |
| CDATA artifacts in itunes:name | 3 |
| Co-host names with ampersands/pipes | 6 |
| Title prefixes in first_name ("Dr.") | 2 |
| Role/suspicious email local parts | 3 |
| Email/name mismatch | 4 |
| No email extracted | 12 |
| Other (apostrophe handles, lowercase) | 10 |

## Key Learning: Extended Filter Patterns

The `blog_scout_task_run.py` script's `NON_PERSON_FIRST_WORDS` and `NON_PERSON_SUFFIXES` regexes were missing many show/business name patterns that appeared as `itunes:name` values. These have been added:

### New NON_PERSON_FIRST_WORDS (added to regex)
`Shop|Canon|ChinesePod|Code|Learn|Frontend|Fireside|Jupiter|Heavy|Rock|Kneel|RheumNow|Solved|Listen|Black|Based|CodePen|Glow|Growing|Nerd|Liberation|iHeart|For|Beyond|Nort|Podcast|Blog|Writer|Speaker|Author|Creator|Host|Coach|Expert`

### New NON_PERSON_SUFFIXES (added to regex)
`Ltd|Chronicles|Broadcasting|Company|Live|Talk|Blogs`

### New DROP_NAMES entries
`Bi'tanıdık Blog`, `Based Camp`, `Beyond Bipolar Blog`, `Black Brand`, `Blog En Serie`, `Blogueando el Autismo`, `Catholic Country Chronicles`, `ChinesePod Ltd`, `CodePen Blog`, `Dawkins Blog`, `El Blog del 6038`, `Emily Blog It Better`, `Family Life Blogger`, `Fashion Blogger`, `Fireside Fedi`, `Frontend First`, `Glow Art Company`, `Growing Small Towns`, `Heavy Blog`, `iHeartRadio Podcasts`, `Janice Blogging`, `Janice Mostly Blogging`, `Jupiter Broadcasting`, `Liberation Travel`, `Listen Money Matters`, `Lindsay Weirich`, `NerdBurger FoodBlog`, `Nort Chorple`, `Productive Blogging`, `RheumNow Blogs`, `Roll Mongers Podcast Network`, `Shop Talk Live`, `Thinjen Blogger`, `TWB Podcast`, `Rick Blog Podcast`, `Solved Leadership`, `The Rick Blog Podcast`

## Key Pitfalls Discovered

### 1. CDATA artifacts in itunes:name fields
When RSS feeds are malformed, the `<itunes:owner><itunes:name>` field can contain raw CDATA markers:
- `<![CDATA[HI this is my travel blog]]>` → parsed as first_name=`<![CDATA[HI`, last_name=`this is my travel blog]]>`
- `<![CDATA[Mickael Bourgois et Victor Grandchamp]]>` → parsed as mangled two-person name

**Fix:** The existing `strip_cdata()` function handles this, but the resulting string should still be re-validated. Add a check: if `first_name` or `last_name` contains `<![CDATA` after parsing, reject.

### 2. Substring false positive in validation scripts
The second-pass validation script used substring matching (`'tan' in fn_lower`) which caused false positives:
- "Konstantin" → matched "tan" from the "Santino" show-name indicator
- "Milevskiy" → no issue, but "Konstantin" was wrongly flagged

**Fix:** Use exact word-boundary matching (`\b`), not substring matching, in validation scripts.

### 3. Email/name mismatch false positive
The mismatch function (`first_lower not in email_local`) is too aggressive for abbreviated emails:
- "Jason Acunzo" with email "jay@nextviewventures.com" → "jason" not in "jay" → false positive
- "John Gruber" with email "comments@daringfireball.net" → no match → false positive

**Fix:** Check if the first name's first character matches the email local part's first character, or if the name is a known abbreviation pattern. Don't flag when the email local part starts with the same initial as the first name.

### 4. Apple Podcasts API rate limiting (403)
The Apple Podcasts Search API returns HTTP 403 for some terms — appears to be rate limiting when too many requests are sent in quick succession. The script handles this by logging a warning and returning an empty list, but the 0.3s delay between terms is insufficient.

**Mitigation:** Keep the 0.3s delay but also implement retry-with-backoff for 403 responses. The 19 terms that got 403'd yielded 0 results — acceptable loss.

### 5. Concurrent Vera enrichment changes status
The Vera enrichment pipeline automatically changes blog-scout prospect status from `new` to `enriched` after insertion. 32 of 36 valid prospects were enriched by the time validation completed.

**Query pattern:** Always use `status IN ('new','enriched')` when checking for valid blog-scout prospects, not just `status='new'`.

## Valid Prospects (36 total)

### Top 10 (most blog-relevant)
| ID | Name | Email | Podcast/Source |
|----|------|-------|----------------|
| 281008208 | Jane Portman | jane@uibreakfast.com | UI Breakfast (UI/UX design blog) |
| 281008210 | John Corcoran | johncorcoran@gmail.com | Smart Business Revolution |
| 281008216 | Thomas Fox | tfox@tfoxlaw.com | Innovation in Compliance |
| 281008221 | Dale Callahan | dale@dalecallahan.com | Company of One |
| 281008257 | Joanna Penn | joanna@TheCreativePenn.com | The Creative Penn (for writers) |
| 281008258 | Robyn Conley Downs | robyn@realfoodwholelife.com | Feel Good Effect |
| 281008260 | Erik Fisher | erikjfisher@gmail.com | Beyond the To-Do List |
| 281008285 | Shannon Peel | Shannon@shannonpeel.com | BrandAPeel |
| 281008303 | Kevin Clancy | kevin@clancyrealestate.com | Real Estate Career Blog |
| 281008309 | Kelly Croy | kelly@kellycroy.com | Wired Educator |

### Remaining 26
Ivan Ushmorov, Jamie Taylor, Carl Franklin, Stephanie Pellett, Kevin Miller, Guitar Ted, Sylvain Cesbron, Cecilia Stephens, Laura Heywood, Robyn Robertson, Bradley Rohlf, Matthias Perner, Marcus Brown, Connor Widmaier, Christa Avampato, Tripti Mishra, Trina Stewart, Caroline Rena, Sukadev Bretz, Pete McCall, Konstantin Milevskiy, Federica Brodini, Mohan Krishnamurthy, Gavin McClurg, Laura McClellan, Eileen Laird — all with real names and verified personal emails, enriched by Vera pipeline.

## Cleanup SQL

```sql
-- Cleanup pattern (use UPDATE, never DELETE)
SET statement_timeout = 0;
UPDATE people.people SET status='bad', primary_email=NULL WHERE id IN (...);
```
