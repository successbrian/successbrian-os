# GitHub Commit Extraction — Crypto Session Sep 17, 2026

## Platform Status
- Reddit: ❌ DEAD (403). Twitter/X: ❌ DEAD (401/404). YouTube: saturated (all known channels in DB).
- GitHub clone: ONLY viable method.

## Pipeline Results
- 8 repos cloned at depth 50 (chainlink, web3.py, bitcoin, solana, aave, lifinance, zeta-chain, goquote)
- 3 fresh repos yielded 26 raw contacts, 10 quality inserts after DB dedup
- DB: 3,033 people / 3,000 emails (crypto-scout source)

## Key Findings
1. **gh CLI auth works with empty GITHUB_TOKEN** — `gh auth git-credential` in ~/.gitconfig provides transparent auth. Rate limit showed 44/60 remaining via direct curl even with env var empty. Check rate limit before assuming auth is broken.
2. **Verify repo URLs before cloning** — compound-finance/protocol and curve/curve-contract both 404'd (Sep 17). Check existence first: `curl -s -o /dev/null -w "%{http_code}" https://github.com/{owner}/{repo}`
3. **smartcontractkit/chainlink remains highest-yield** crypto repo for email extraction.
4. **ZetaChain (zeta-chain/node)** produced 6 fresh quality leads — cross-chain protocol with active contributors.
5. **GoQuote (markcheno/go-quote)** produced 5 fresh quality leads.

## Inserted Prospects
| ID | Name | Email | Status |
|----|------|-------|--------|
| 290642358 | Ben Westgate | BenWestgate@protonmail.com | new |
| 290642359 | Brennan Watt | brennan.watt@anza.xyz | enriched |
| 290642360 | Simon B.Robert | simrob7000@gmail.com | new |
| 290642361 | Winnie Gitau | winnie.gitau282@gmail.com | enriched |
| 290642364 | Julian Rubino | julian.rubino0@gmail.com | processing |
| 290642365 | Lucas Bertrand | lucas.bertrand.22@gmail.com | enriched |
| 290642366 | Chuan-Yen Chiang | cychiang0823@gmail.com | new |
| 290642367 | Jiang Guo | jiang.guo@gmail.com | processing |
| 290642368 | Louis Laugesen | louis.laugesen@gmail.com | new |
| 290642369 | Mark Chenoweth | mark@cheno.net | processing |
