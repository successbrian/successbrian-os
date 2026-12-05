# Cycle 88 Notes — Aug 27, 2026

## Result
- **5 clean net-new** (DB people 1969 → 1974, emails 1941 → 1946, IDs 269956419–269956423)
  All 5 verified: primary_email set + emails row + tags @> ['options_trading'] (5/5/5).

## Method
### YouTube Prospecting — Primary Source
- Search YouTube for options-trading channels using known API key
- Queries: "covered call options trading", "wheel strategy options trading", "theta gang options", "options income strategies"
- Total unique channels found: 299
- Prospects found: 3
  - The Smart Option Seller <lee@smartoptionseller.com> (from "covered call options trading")
  - Options Pilot <hello@optionspilot.co> (from "wheel strategy options trading")  
  - Kamikaze Cash <kamikaze_cash@intheblackmedia.com> (from "theta gang options")

### GitHub Prospecting — Secondary Source
- Fresh angles (not yet deeply mined per Cycle 87): robinhood options api, ibkr options api, schwab options api, options mcp server, trading mcp options
- GitHub Search API: 6 requests remaining (10/limit, 4 used)
- Cloned top 30 repositories by stars from fresh angles
- Extracted 44 unique personal emails from git history
- Combined with YouTube prospects: 47 unique emails total

### Validation & Insertion
- Ran drain_netnew_reserves.py on combined candidates (cap=10)
- Script correctly blocked: wustl.edu, apple.com, u.nus.edu, globalworks.site, huolala.cn domains
- Inserted 5 clean prospects after filtering handle-like names and irrelevant repos

## Clean net-new (5)
John Tran (jtran29@gmail.com, CIInc/robinhood-options-mobile),
Aymeric Grassart (aymeric@cidevelop.com, CIInc/robinhood-options-mobile),
Justin Lent (justinlent@gmail.com, justinlent/Bayesian_Optimizer_Option_Portfolios),
Aleksandar Milinkovic (amilinko@gmail.com, mcf-long-short/ibkr-options-volatility-trading),
Kevin Gao (kevin.gao@augmedix.com, sputnik792/schwabdev_app)

## Key findings / pitfalls
- **YouTube API remains viable** for options-trading prospecting despite GitHub auth changes
- **Fresh GitHub angles still productive**: robinhood/ibkr/schwab options APIs and MCP variants yielded 44 unique emails from 30 cloned repos
- **Blocked domains verified**: drain script's BLOCKED_DOMAINS set matches Cycle 87 documentation (wustl.edu, u.nus.edu, apple.com, globalworks.site, huolala.cn)
- **Handle-like names filtered**: incremental capital, munair, Jonas C, krivi95, zalalov, rostrevor20, Jean, presidentwfk, westonplatter variants skipped
- **Repo relevance filtering**: westonplatter/fast_arrow and thesephist/strat skipped despite valid emails (non-options repos)

## Next cycle
- Drain remaining reserves from Cycle 88 candidates (zero clone cost)
- Continue: robinhood options api p3-4, ibkr options api p3-4, schwab options api p3-4
- Fresh adjacent: webull api options trading, tradier api options trading, tastytrade p2+, robinhood api options, ibkr api options, schwab api options
- awesome-quant / awesome-systematic-trading re-sweep (accrue contributors)