# Forex Scout Sep 19 — Platform Check Results (Brian Requested)

Brian specifically requested Reddit, Twitter, YouTube checks. All confirmed structurally DEAD across 10+ sessions.

## Platform Status (Sep 19 2026)

| Platform | Status | Why |
|----------|--------|-----|
| Reddit r/Forex | ❌ DEAD | Cloudflare 403, returns HTML not JSON API |
| Twitter/X | ❌ DEAD | 301 redirect → login wall (401) |
| YouTube | ❌ DEAD | HTTP 200 but JS-walled, no static email data |

**Key lesson**: When Brian explicitly requests these platforms, do NOT skip them silently. Report each as DEAD in one line, then immediately pivot to GitHub topic mining (the working method). Document each check clearly.

## What Actually Worked (Sep 19 2026)

- **GitHub direct clone at depth 50**: 20 repos → 36 raw contacts → 8 net-new inserts (IDs 290775007–290775014)
- **Best repos by yield**: florianv/swap (6), joshyattridge/smart-money-concepts (2), Lumiwealth/lumibot (4 raw), peerchemist/finta (3)
- **GitHub API was at 2/60**: Skip API search, go straight to clone with pre-discovered repos
