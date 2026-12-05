# Cycle 87 Notes — Aug 26/27, 2026

## Result
- **10 clean net-new** (DB people 1915 → 1925, emails 1898 → 1908, IDs 269339970–979).
  All 10 verified: primary_email set + emails row + tags @> ['options_trading'] (10/10/10).

## Method
Clone harvest (`--filter=blob:none --no-checkout` with `--depth 60` fallback) on cycle-86 "Next" angles,
fetching only UNMINED pages (skip page 1 — cycles 85/86 already swept it):
- Broker MCP/API p2-4: `fidelity mcp` p2 / `alpaca mcp` p2-4 / `etrade api` p2-4 / `tastytrade api` p2
- Continue: `gamma exposure` p5-6 / `option chain` p4-5 / `0dte options` p5
→ 365 unique repos → 45 cloned → 46 candidate emails → 18 curated → 3 email-dup → 10 inserted.

## Clean net-new (10)
Jens Olson (jens.olson@gmail.com, SPX-Gamma-Exposure), Phil Foster (phil@the-fosters.net,
option_screener), Laukik Avhad (laukik28avhad@gmail.com, alpaca-mcp), Jason Pullara
(lordkat@lordkat.com, tastytrade_api_thing), Victorio Berra (toryberra@gmail.com,
etrade-token-fetcher-cli), Kristofer Krause (kris.krause@gmail.com, TastyBot), Farzam Hejazi
(farzam.hejazi@gmail.com, claude-investment-assistant), Rihan Joshi (rihanjoshi832@gmail.com,
TickBytes), Tony Trevisan (anthonytrevisan@gmail.com, etrader R pkg), David Clevenger
(dclevenger00@gmail.com, broker-api).

## Reserves held for cycle 88 (clean, dedup'd, net-new)
Carlos Jimenez Diaz (carlos.jimenezdiaz@protonmail.com, GEX), Max Siguenza
(maxsiguenza2003@gmail.com, AI-Driven-Options-Trading), Hilal Arslan (hilal.arsslann@gmail.com
+ hilal.fbk@gmail.com → 1 person, ETradeWebAPI), Doğukan Göksu (dogugoksu07@gmail.com,
ETradeWebAPI), Saravanan Veeramani (sara.veera101@gmail.com — recovered from example.com
placeholder; real email in second commit, gamma-exposure-analysis).

## Exhausted/dead angles (returned 0 on deeper pages)
`webull mcp` p2+, `tradier mcp` p2+, `thinkorswim api` p2+, `vix options` p5+, `0dte options` p6+,
`etrade mcp` p3+, `tastytrade mcp` p3+, `options flow mcp` p3+, `dealer gamma` p4+.

## Key findings / pitfalls
- **`alpaca mcp` and `etrade api` still the richest pools** this cycle (108 and 90 repos on p2-4).
  Continue p4-6 on both next cycle.
- **NEW token collision: `gamma` collides with camera/display-gamma repos** — NikonZR-ELZONE-LUT
  (camera display-LUT gamma), HuolalaTech/huolala-figma-mcp (Figma/MCP, logistics co),
  iulianallroad-glitch/gamma (only `claude@anthropic.com` bot author). The bare `gamma` search
  token is now collision-heavy; always pair with a second token (`gamma exposure`+`mcp`,
  `gex`, `options`) and run repo-DESC keyword filter before insert.
- **NEW pitfall: bare `mcp` search token floods non-trading repos.** `etrade mcp`/`tastytrade mcp`/
  `options flow mcp` all returned 0 on the actual broker+options pairing — instead they surfaced
  generic MCP/agent repos (Gate-MCP, easy-notion-mcp, agent-memory). The MCP angle must rely on
  **options/trading/gex tokens, NOT a bare `mcp` whitelist entry** — see cycle-83 pitfall (skll ref).
- **NEW blocked domains:** @huolala.cn, @apple.com (Paul Makepeace — corp work email), @wustl.edu,
  @u.nus.edu, @example.com, @globalworks.site (throwaway .site TLD), @anthropic.com (bot accounts).
- **Email-dup caught (re-sweep overlap):** Joaquin Bejar Garcia, Austin Spencer, Brian Ostrovsky,
  Douglas Sterner — all already in DB, reappeared in fresh search results. Re-sweep overlap on
  broker angles is now ~15-20% — diminishing returns on shallow pages, prefer deeper pagination
  on fewer queries.
- **Handle/org-name recovery via email local-part (outranks camelCase git handle):** FarzamHejaziK
  → "Farzam Hejazi" (farzam.hejazi@gmail.com), QuantDev-stack → "Rihan Joshi"
  (rihanjoshi832@gmail.com), maxsiguenza2003-alt → "Max Siguenza",
  "Balance Ocean Inc" → "Carlos Jimenez Diaz" (carlos.jimenez.diaz@protonmail.com),
  "saraveera101" → "Saravanan Veeramani" (sara.veera101@gmail.com).

## Next cycle
- Drain 5 reserves first (zero clone cost).
- `alpaca mcp` p4-6, `etrade api` p4-6, `fidelity mcp` p3-4, `gamma exposure`+desc-filter p6-7,
  `option chain` p5-6.
- Fresh adjacent: `webull api` (NOT mcp), `tradier api` (NOT mcp), `tastytrade` p2+, `robinhood api
  options`, `ibkr api options`, `schwab api options`.
- awesome-quant / awesome-systematic-trading re-sweep (accrue contributors).
