# Cycle 84 Notes — Aug 26, 2026

## Result
- **29 clean net-new** (DB people 1787 → 1816, emails 1769 → 1798, IDs 269044949–977).
  All 29 verified: primary_email set + emails row (29/29).

## Method
Clone harvest (`--depth 60`) on cycle-83 "Next" angles:
`option chain mcp` (30) / `unusual options mcp` (5) / `broker mcp options` (8) /
`dealer gamma` p2 (29) / `options flow` p2 (30) / `vix options` p2 (30) /
`0dte options` p2 (30) / `vanna charm` p2 (0, dead) + awesome-quant re-sweep
→ 161 unique repos → 123 candidates pre-dedup → 58 net-new → **29 clean after post-review**.

## Clean net-new (29) — all options/trading MCP + greeks/vol/VIX/0DTE projects
Sassi Mauro, Julien Loutre, Douglas Higa, Arystan Ardakuly, Asraf Ali,
Hari Lakshmanan, Ian Melnyk, Vlad Durdeu, Dev Agarwalla, Clément Massabo,
Kanwar Kohli, Maurice Stephens, Jarvis Wang, Xander Arias, Aayush Arora,
Brittan Anderson, Charles Delvalle, Saksham Arora, Sai Vamshi, Utpal Sapre,
Vaasu Agadkar, Muzi Charles, Devansh Shukla, Hyungtae Kim, Anel Baikhanova,
Dilyara Kurmangazykyzy, Jai Rajput, Nikhil Sharma, Orlando Koh.

## Post-review rejected (29 of 58)
- **Token collisions:** "option"=settings/withdraw/encryption/color-grade (ioannisa/KSafe,
  dev47929/EPAM banking, stellafultz/photo_grade, vola-trebla/tsconfig flattener),
  geology OPM (`cssr-tools/pycopm` — "grid refinement options"), IBM security group
  (`terraform-ibm-modules`), CasperFlow macOS dictation (`arsalan-saaslabs`, "Ctrl+Option"),
  Flower-Bouquet Java GUI, PrintFlow RIP printing, tsconfig inheritance.
- **Org/handle names ≠ people:** Kripta Studios, Foundry Net (x2), Disclosed Capitol,
  Central Operations, Bharat Mcp, Steam Gamesrindia, Rock Flow Bobby, Death Gamer,
  Jatt Moosewala.
- **Corp/gov non-finance emails:** @datavant.com (healthcare), @tecorb.co, @saaslabs.co,
  @ibm.com, @docusign.com, @rockflow.ai, @lbl.gov (Berkeley Lab), @norceresearch.no,
  @utexas.edu, @foundrynet.io, @finmanagerai.com.
- **Name/email mismatch / title-as-name:** Haji Ryoto ("Haji"=title).

## Key findings / pitfalls
- **MCP angle is a GOLDMINE** — `option chain mcp`/`broker mcp options`/`unusual options mcp`
  surface real individual devs building options-data MCP servers (alpaca-mcp, unusualwhales-mcp,
  schwab ToS mcp, Indian-Option-MCP, upstox mcp, thinchain, groww-mcp, yfinance-mcp,
  robinhood-mcp-daily-options-strategy). **11 of 29 clean came from options-MCP repos.** This is
  a 2026-native pattern — continue rotating: `option chain mcp` p2, `options flow mcp`,
  `unusual whales mcp`, `schwab mcp`, `tastytrade mcp`, `thinkorswim mcp`, `etrade mcp`,
  `robinhood mcp`, `ibkr mcp`, `brokerage mcp`, `market data mcp options`.
- **`vanna charm` p2 = 0 repos (dead angle)** — confirm; do not re-run.
- **`dealer gamma`/`options flow`/`vix options`/`0dte options` p2 all rich** (29-30 repos each).
- **country-TLD + initials-surname filters** (added cycle 83) worked: no `Tw`/`HW` garbage slipped through.
- **Name recoveries this cycle:** baikhanova.anel → Anel Baikhanova (last.first); Jia Yi +
  orlando_koh@ → Orlando Koh (github user orlandokohjy + email local-part outrank git name);
  Jai Kumar (=Jai Rajput @tecorb.co, same groww-mcp author) → Jai Rajput w/ personal email;
  Aayush- Arora → Aayush Arora; sai vamshi → Sai Vamshi; vaasu agadkar → Vaasu Agadkar.
- **@mail.ru kept as personal** (Russian personal provider, not corp) — baikhanova.anel@mail.ru clean.
- **@optionpit.com kept** — Charles Delvalle is an options-education founder (finance-adjacent corp,
  not non-finance) per cycle-80 rule.

## Next cycle
- MCP angle p2: `option chain mcp` p2, `options flow mcp`, `unusual whales mcp`, `schwab mcp`,
  `tastytrade mcp`, `thinkorswim mcp`, `etrade mcp`, `robinhood mcp`, `ibkr mcp`, `market data mcp options`.
- Continue clone harvest: `dealer gamma` p3, `options flow` p3, `vix options` p3, `0dte options` p3,
  `gamma exposure` p3, `unusual options activity` p3, `option chain` p3, `max pain` p2.
- Re-sweep `awesome-quant` (yield now ~0 — only title/handle names left).
