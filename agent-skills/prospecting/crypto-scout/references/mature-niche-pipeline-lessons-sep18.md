# Mature Niche Pipeline Lessons — Sep 18, 2026

## GitHub API Search Inefficiency in Saturated Niches

When a niche has 3000+ existing leads from GitHub commit harvesting, the GitHub Search API returns almost exclusively already-mapped repos. Search queries that yield fresh repos in fresh niches (5-10 repos per query, 30-40% new email overlap) return 0-2 fresh repos in saturated niches.

**Implication**: Do not burn GitHub API rate limit (60/hr) on search queries for mature niches. Go straight to clone-based full-contributor sweeps.

## --filter=blob:none --no-checkout Full Contributor Sweep

The `--filter=blob:none --no-checkout` git clone option fetches all commit metadata (every committer email in history) without downloading file content. This is:
- **Fast**: 10-30 seconds per repo even for large repos (vs. minutes for `--depth 500` shallow clone)
- **Complete**: Surfaces 50-70 committers per mega-repo vs. 5-10 from shallow depth-50
- **Zero API**: No GitHub API calls consumed

**Failure fallback**: If server rejects partial clone, retry with `--depth 300` (full depth shallow clone).

## Corporate Email Domain Scoring

In crypto prospecting, @smartcontract.com (SmartContract Labs / Chainlink) emerged as a high-quality corporate domain yielding 10+ quality leads per sweep. Other high-value crypto corporate domains to prioritize: @okx.com (OKX), @chain.link, @aave.org, @uniswap.org. Score corporate domains higher than personal Gmail/Proton for outreach priority.
