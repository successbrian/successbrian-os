# Network-Specific Source Failures (Aug 29, 2026)

## Reddit
- **Issue**: API returns HTML instead of JSON
- **Evidence**: `curl -s "https://www.reddit.com/r/CryptoCurrency/top.json?limit=10"` returns `<body class=theme-beta><div><style>` (HTML)
- **Cause**: Likely blocked by network restrictions or requiring authentication
- **Workaround**: None viable - GitHub commit mining is preferred

## Twitter/X
- **Issue**: HTTP 301 redirect (moved permanently)
- **Evidence**: `curl -s -o /dev/null -w "%{http_code}" "https://twitter.com/i/search/top?q=crypto"` returns `301`
- **Cause**: API endpoint changes or network blocking
- **Workaround**: None viable - GitHub commit mining is preferred**

## YouTube
- **Issue**: Only yields business/contact emails, not personal crypto enthusiast emails
- **Evidence**: Channel "About" pages yield:
  - contactdatadash@gmail.com (DataDash)
  - contact@boxmining.com (Boxmining)
  - CryptoAtlasInquiries@gmail.com (CryptoAtlas)
  - hello@coingecko.com (CoinGecko)
- **Cause**: YouTube channels primarily list business inquiry addresses
- **Workaround**: These are valid leads for business development but not for individual crypto investor prospecting

## Proven Working Approach
- **Method**: GitHub direct clone + commit history extraction
- **Why it works**: 
  - GitHub API is accessible (anon rate-limited but functional)
  - Commit history contains real developers with verifiable emails
  - Skills include rigorous validation (email format, pseudonym filtering, collision detection)
  - Produces high-quality, actionable leads