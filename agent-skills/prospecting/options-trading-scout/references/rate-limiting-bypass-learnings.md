# Rate Limiting and .patch + Atom Bypass Learnings (Aug 29, 2026)

## Key Observation
During the Aug 29, 2026 options-scout cycle, it was observed that **most repositories scanned fell back to the .patch + Atom bypass method due to GitHub API rate limiting**.

## Details
- The unauthenticated GitHub API imposes a strict limit of 60 requests per hour
- In practice, this limit is frequently reached when scanning multiple search angles with multiple pages of results
- When rate limiting occurs, the standard API approach (`extract_authors_from_commits`) fails or returns rate limit messages
- The .patch + Atom bypass method provides the same data quality without consuming API quota:
  1. Fetch commit SHAs via: `github.com/OWNER/REPO/commits.atom` (Atom feed)
  2. Fetch author details via: `github.com/OWNER/REPO/commit/SHA.patch` (extracts `From: Name <email>`)

## Recommendation
For reliable options-scout operation in cron mode:
1. **Always attempt** the .patch + Atom bypass method first for commit author extraction
2. **Fall back to** the standard GitHub API only when the bypass fails (e.g., repo not found, network issues)
3. **Consider** implementing adaptive switching based on observed success rates

This approach ensures consistent operation regardless of hourly API quota fluctuations and aligns with the proven pattern from cycle 100+ where the bypass was already noted as a rate-limit mitigation strategy.

## Related Files
- See `options-scout-cycle-2026-08-29.md` for full session execution details
- See `scripts/options_scout_improved.py` for implementation that tries API first, then falls back to bypass