# Forex Scout Sep 18 2026 — Mature Niche Session (DB=3,593)

## Session Summary
All requested platforms (Reddit r/Forex, Twitter, YouTube) confirmed structurally dead. HN broad search with trading-specific terms yielded 350 unique founders. GitHub direct clone pipeline yielded 7 net-new quality prospects. iTunes confirmed dead-end for mature niche (name resolution failure).

## Platform Blocks (Confirmed Structural)
- Reddit r/Forex: 403 Cloudflare "network policy" block (HTML theme page, not JSON API)
- Twitter/X: 401 Unauthorized (login wall redirect)
- YouTube: 404/JS-walled (no static email data)

## HN Broad Search — Trading-Specific Queries (Proven Sep 18)
These 8 queries yielded 350 unique founders (vs 133 from generic forex queries). Run ALL 8 before declaring saturation. Deduplicate across all queries.

| Query | Founders |
|-------|----------|
| "show hn" currency | 19 |
| "show hn" broker | 39 |
| "show hn" exchange | 58 |
| "show hn" invest | 75 |
| "show hn" portfolio | 95 |
| "show hn" wealth | 112 |
| "show hn" trading platform | 131 |
| "show hn" financial | 150 |

## HN Founder GitHub Profiles (Name Discovery → Clone Pipeline)
Checked HN broad authors via GitHub User API (filter: 3+ repos, real names with 2+ word names). Cloned top 3 repos by stars at depth 50. Key sources:

- **AdamPayne238** (137 repos): Highest-yield HN founder. Clone top 5 by stars, extract ALL contributors via `git log --all --format='%an|%ae'`. Yielded Wilco Kruijer + multiple others. Repo names don't match story titles — always use API to get actual repo list first.
- **WilcoKruijer** (19 repos): bunq-mcp (14★) yielded Wilco Kruijer (fintech/banking prospect)
- **MichaelRo** (7 repos): nodegit fork — yielded various nodegit contributors
- **KhoomeiK** (47 repos): small personal repos, limited yield

## iTunes Broadening — Confirmed Dead End for Mature Niche
40 podcasts across 5 broadening terms → 22 owner emails → 5 personal Gmail addresses → 0 resolvable to real first+last names. Podcast owner names are corporate brands ("TheTraderPlan", "AkrabolsaTV") or incomplete. Skip iTunes entirely at mature scale.

## Final Inserts (7 net-new, 2% yield rate)
IDs 290733188-290733194: Wilco Kruijer, Ryan Hamblin, Luis Hernandez, Gabriel Cabrejas, Patrick Kennedy, Sean Chen, James Bibby. All verified via JOIN query. Source: forex-scout, tags: {forex, trading, show-hn, github}.

## Workflow Confirmed for Mature Niche (Sep 18 2026)
1. HN broad search (8 trading-specific queries) -> collect founder HN handles
2. GitHub User API filter (3+ repos, real names) -> identify HN founders with GitHub presence
3. Direct clone top repos at depth 50 (zero API cost) -> git log email extraction
4. Quality filter + DB dedup via WHERE lower(email) IN (...) batch query
5. DO-block batch insert with primary_email populated