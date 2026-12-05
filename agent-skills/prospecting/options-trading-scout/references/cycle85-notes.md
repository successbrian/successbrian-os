# Cycle 85 Notes — Aug 26, 2026

## Result
- **30 clean net-new** (DB people 1816 → 1846, emails 1798 → 1829, IDs 269251231–260).
  All 30 verified: primary_email set + emails row (30/30). +1 secondary email (Nitay Rabinovich
  nitay@rabi.me attached to primary nitayrabi@gmail.com).

## Method
Clone harvest (`--depth 60`) on cycle-84 "Next" angles:
MCP p2 (`schwab mcp`/`tastytrade mcp`/`thinkorswim mcp`/`etrade mcp`/`robinhood mcp`/
`ibkr mcp`/`options flow mcp`/`unusual whales mcp`/`market data mcp options`) +
`dealer gamma` p3 / `options flow` p3 / `vix options` p3 / `0dte options` p3 /
`max pain` p2 / `gamma exposure` p3 + awesome-quant re-sweep
→ 312 unique repos → 126 net-new candidates → **30 clean after post-review (~76% rejection)**.

## Clean net-new (30) — broker MCP servers + GEX/VIX/0DTE/options-flow devs
Utshav Khatiwada, Ali Daftarian, Alexander Biemann, Seferino Fernandez, Stephane Menard,
Isaac Rowntree, Raghunath Nayak, Dylan Christopher, Nitay Rabinovich, Wilson Ng,
Lonnie VanZandt, Mario Cao, Varun Nair, Sandi Ridwan, Vanderson Torres, Kevin Tang,
Oskar Niburski, Bart Prokop, Brian Ostrovsky, Kerry Jiang, David Hellekalek, Chris Preuss,
Roy Meshulam, Mark Isham, Aravind Bharathy, Omar Crosby, Karan Seroy, Jad Alattar,
Aryan Prasad, Dhruv Rambhia.

## Post-review rejected (~96 of 126)
- **Token collisions (largest source):** `max pain` → PaintersMax / max-term paint company
  (Cyrillic "Макстерм ООД" website redesign), `options`=settings/keyboard-key (local-whisper-flow
  macOS "Option" dictation, better-options MX Master remap), `options`=generic MERN task app,
  heart-disease/cardiac-risk "options" (health ML), industrial-bag-filter "options" (filtration),
  FIFAFlow (World Cup), housing-recommendation "synthetic option profiles" (Miami housing ML),
  PowerBI Fabric workshop (Schwab client), GDPR contact form, smullyan "Option" FP type.
- **Org/handle names ≠ people:** Vdarak Infinity, Bharat Mcp, Traco Dev, Steam Gamesrindia,
  Cheesecake Mafia, Foundry Net (recurring), Lux Algo, Stock Market Scan, Quantech Innovation,
  Disclosed Capitol, Haji Ryoto (recurring title-as-name), Gamma Molt, Data Blank, Sir Nosh,
  Agent Flow, Me Mikko, Info Maxxpaints.
- **Corp/gov non-finance emails:** @pagedip.com, @polygon.io, @familysearch.org,
  @microsoft.com (x2), @novix.com, @robinhood.com (employee), @seda.xyz, @cortex.dev,
  @luxalgo.com, @shipogre.com, @erp-access.com, @toyotaconnected.co.in.
- **Name/email mismatch / initials-surname:** Sb Jerome, Sreenivasan Ac, Marvin Liu
  (git "Marvin Liu" vs email liuyang1520), Odey Don (ambiguous).
- **Crypto-not-options:** crypto-signals-mcp (whale/pump detection), hoodgrow-mcp
  (Robinhood Chain DeFi stock-tokens), pegcheck-mcp (stock-token price verify).

## Key findings / pitfalls
- **Broker-MCP repos are the current richest pool** — `schwab mcp`/`etrade mcp`/`ibkr mcp`
  surface individual devs building personal brokerage MCP servers (Claude Code / AI trading),
  ~90% with personal gmail/icloud/proton emails. Continue p2+ on all broker MCP angles.
- **`dealer gamma` p3 / `options flow` p3 / `gamma exposure` p3 all still yielded clean authors**.
- **Name recoveries:** The Whisper → Jad Alattar (jad.alattar88@), Buttery Paws → Dhruv Rambhia
  (dhruv_rambhia@), Aryan Prasad- → Aryan Prasad (trailing hyphen). Nitay "Nova" = Nitay
  Rabinovich (nitayrabi@gmail.com primary + nitay@rabi.me secondary, code-rabi/IBKR MCP).
- **Recurring garbage (already-known, re-skipped):** Foundry Net (FoundryNet/market-data-mcp),
  Haji Ryoto + Disclosed Capitol (awesome-quant re-sweep) — these keep reappearing in re-sweeps;
  consider adding to BLOCKED_DOMAINS / a name blocklist in the harvest script.

## Next cycle
- Broker MCP p2: `schwab mcp` p2, `tastytrade mcp` p2, `thinkorswim mcp` p2, `etrade mcp` p2,
  `robinhood mcp` p2, `ibkr mcp` p2, `options flow mcp` p2, `unusual whales mcp` p2,
  `market data mcp options` p2.
- New adjacent: `fidelity mcp`, `webull mcp`, `alpaca mcp`, `tradier mcp`, `tastytrade api`,
  `thinkorswim api`, `etrade api`, `schwab-py` p2.
- Continue: `dealer gamma` p3 (mostly mined), `gamma exposure` p4, `unusual options activity` p3,
  `option chain` p3, `max pain` p3, `vix options` p4, `0dte options` p4.
