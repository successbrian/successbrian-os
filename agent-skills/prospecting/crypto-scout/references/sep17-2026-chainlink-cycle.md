# Sep 17, 2026 — Crypto Scout Chainlink Cycle

## Context
Mature niche (3,015 existing). Reddit/Twitter/YouTube all dead. GitHub commit extraction only.

## Results: 8 Inserts (IDs 290641816-290641823)
All from smartcontractkit/chainlink — @smartcontract.com emails.
Yos Riady, Xueyuan Zhao, Willy Romao, Vasco Figueira, Valerii Kabisov, Utsav Roy, Tim Funnell, Thomas Kaliakos.

## Key Findings
1. smartcontractkit/chainlink = highest-yield crypto repo (632 raw at depth 50). Go-to when Bitcoin Core yields pseudonyms.
2. Bitcoin Core pseudonym problem — require space-separated 2+ word names for quality filter.
3. Mature niche: 482 raw → 8 inserts = 1.7%. Typical for 3000+ saturation.
4. DB dedup via psql IN literals works; psycopg2 parameterized IN fails silently — use literal values.
5. Depth 50 sufficient for high-yield repos at this maturity.

Tags: crypto,ethereum,defi. 1 SKIP (Vladimir Shchukin existing), 8 INSERTED, verified via JOIN.
