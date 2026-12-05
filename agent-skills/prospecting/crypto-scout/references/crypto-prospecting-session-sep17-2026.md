# Crypto Scout Session — Sep 17, 2026

## Platform Status
- Reddit (r/CryptoCurrency, r/Bitcoin): ❌ DEAD (HTTP 403)
- Twitter/X: ❌ DEAD (HTTP 401/404)
- YouTube about pages: 200 but all known channels already in DB (saturated)
- **GitHub clone: ONLY viable method**

## Pipeline
Cloned 8 repos at depth 50: chainlink, web3.py, bitcoin, solana, aave, lifinance, zeta-chain, goquote

## Results
- 26 raw contacts from 3 fresh repos (lifinance, zeta-chain, goquote)
- 10 quality inserts after DB dedup (DB was already at 3,027 people)
- 2 of 10 already status=enriched (pipeline active)

### Fresh Repo Yields
| Repo | Source | Raw | Fresh | Notes |
|------|--------|-----|-------|-------|
| zeta-chain/node | ZetaChain | 8 | 6 | Cross-chain, 203★ |
| go-quote | GoQuote | 11 | 5 | Quote engine, 347★ |
| lifinance/contracts | LifeFinance | 4 | 0 | Already in DB |

### 10 Inserted Prospects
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

## Failed Repo Clones (404)
- compound-finance/protocol → 404 (repo moved or renamed)
- curve/curve-contract → 404 (repo moved or renamed)

## Key Lessons
1. **Verify repo URLs before cloning** — 2/5 attempted repos 404'd. Check existence first.
2. All psql for people_unified must use `-h localhost` NOT `-h /var/run/postgresql` (socket mismatch on 6432).
3. DB saturation at 3,000+ people means email-based dedup is critical — name-based lookups time out.
