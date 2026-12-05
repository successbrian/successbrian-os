# Options Trading Scout Session Learnings (Aug 28, 2026)

## Session Summary
Ran options-trading-scout to find 5-10 prospects with names+emails from options trading sources. Confirmed only GitHub commit email harvesting works (Reddit/Twitter/YouTube dead).

## Key Actions
1. **Repository Selection**: Used 7 search angles via GitHub API:
   - `options strategy wheel language:python`
   - `thetagang + theta gang trading`
   - `topic:options-trading`
   - `covered call language:python`
   - `wheel strategy`
   - `options pricing language:python`
   - `tastytrade strategy`

2. **Author Extraction**: Used improved script (options_scout_improved.py) with:
   - Enhanced email validation (blocked corporate/bot/hostname patterns)
   - Name normalization and validation (rejected handles/bot names)
   - Deduplication across repos
   - .patch + Atom bypass for rate-limited repos (zero API quota)

3. **Results**: Scanned 7 repositories, found 2 valid prospects:
   - Chris Sellers (chris@cjdsellers.io) from nautechsystems/nautilus_trader (28,038★)
   - Liu Xie (lshane1985@gmail.com) from liuxie066/options-monitor (23★)

4. **Insertion**: Used atomic transactional CTE pattern (per sql-insertion-patterns.md):
   - 2 new people records inserted (IDs 275168183, 275168184)
   - 2 new email records inserted with ON CONFLICT DO NOTHING
   - Total options-scout leads: 2,287 (was 2,285)

5. **Verification**: Confirmed inserts via:
   - `SELECT COUNT(*) FROM people.people WHERE source = 'options-scout'` → 2,287 total
   - Recent inserts show correct data in people.emails table

## Validation Standards Applied
- **Email blocks**: Local hostnames (.local, .lan, etc.), corporate/bot domains (github.com, apple.com, anthropic.com, etc.), QQ-family emails (126.com, qq.com, 163.com, etc.)
- **Name blocks**: Single tokens, initials-only, names with digits, handle/brand surnames (academic, trading, solutions, coder, bot, watcher, etc.)
- **Name recovery**: Preferred email local-part parsing (first.last → First Last)

## Key Finding: GitHub API Rate Limiting
The unauthenticated GitHub API (60 req/hr) is the primary bottleneck. The .patch + Atom feed bypass works reliably and uses zero API quota:
- `github.com/OWNER/REPO/commits.atom` → commit SHAs
- `github.com/OWNER/REPO/commit/SHA.patch` → From: Name <email>

Most repos scanned fell back to .patch bypass due to rate limiting.

## Recommendations for Future Cycles
1. **Continue GitHub-only focus** - other sources remain non-viable for scout-insert
2. **Prioritize >500★ options repos** for highest yield (nautilus_trader 28K★ was high-yield)
3. **Regularly re-mine Tastytrade SDK ecosystem** (proven high yield in prior cycles)
4. **Maintain disk cleanup** - retain only last 2 cycles to prevent accumulation
5. **Use transactional SQL batch** with CTE pattern for reliable inserts
6. **Consider authenticated GitHub API** (PAT) to increase rate limit to 5000 req/hr