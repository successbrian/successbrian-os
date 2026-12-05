# Cycle 86 Notes — Aug 26, 2026

## Result
- **69 clean net-new** (DB people 1846 → 1915, emails 1829 → 1898, IDs 269253137–205).
  All 69 verified: primary_email set + emails row + tags @> ['options_trading'] (69/69).

## Method
Clone harvest (`--depth 60`) on cycle-85 "Next" angles:
Broker-MCP p2 (`schwab mcp` p2 / `robinhood mcp` p2 / `ibkr mcp` p2 / `market data mcp options` p2) +
new broker/tooling (`fidelity mcp` / `webull mcp` / `alpaca mcp` / `tradier mcp` / `tastytrade api` /
`thinkorswim api` / `etrade api`) + `gamma exposure` p4 / `option chain` p3 / `max pain` p3 /
`vix options` p4 / `0dte options` p4 + awesome-quant re-sweep
→ 379 unique repos → 241 curated candidates → 143 net-new → **69 clean after post-review (~48% acceptance)**.

Note: several cycle-85 "Next" angles returned 0 on p2 (tastytrade/thinkorswim/etrade/options-flow/
unusual-whales MCP p2, schwab-py p2, dealer-gamma p3, unusual-options-activity p3) — those pages are exhausted.

## Clean net-new (69) — broker MCP/API + GEX/VIX/0DTE/option-chain devs
Shane Sherman, Jacob Swary, Daniel Yeoman, Jesse Cooper, Satyam Das, Mike Vuolo, Douglas Sterner,
Vikalp Singh, Chris Lam, Jair Parra, Joseph Platta, Selvakumar Esra, Zhiyuan Song, Robert Zacchigna,
Vikas Bhatia, Krishna Murali, Shayak Banerjee, Seth Zapata, Marcel Carr, Patrick Paumier,
Henry Souchien, Ashwin Bhaskar, Ammar Khalid, Mehdi Tabti, Orestis Stefanou, Viktoras Agejevas,
Carson Burke, Amol Javheri, David Valor, Marvin Perez, Daniel Kristofik, Mohammed Andyhardy,
Matt Allen, Adwiteey Mauriya, Quentin Kakuda, Arjun Divecha, Ioan Hirjaba, Krishna Peesapaty,
Elle Roberts, Isha Negi, Giani Brussich, Prajit Madan, Preston Hunt, Murat Can, Kartik Gajjar,
Khiri Jenkins, Harsh Patel, Calvin Chan, Arunesh Roy, Ford Heacock, Balwani Prem, Mohamad Arsya,
Joshua Merritt, Louis Schirra, Zhang Rong, Sebastian Egebjerg, Nuno Pereira, Brian Han, Jojo Song,
Christos Pappas, Daniel Dornhardt, Chris Holcombe, Ragu Karuturi, David Armendariz, Jeremy Salsburg,
Gesino Tomas, Joey Fife, Muzaffar Ihsaan, Liam Steiner.

## Post-review rejected (~74 of 143)
- **Token collisions (NOT options):** generic MCP/agent repos (Gate-MCP context-compressor,
  easy-notion-mcp, spotify-mcp, agent-memory, greengeniusai corp, ag-bash shell, Little-Green-Light CRM,
  Aeriadne marketplace, lc-site-kit Figma-WP), THCP "Fidelity" conversation monitor (Fidelity≠broker),
  kiyas design-fidelity, notebooklm-mcp, content-i18n translation, Google-Ads scripts, supply-chain ML,
  MAXSCRIPT skin-painter ("max pain" collision), consilium-principis advisory, harnt.nvim.
- **Org/handle names:** Hiss Finance, Open Flare, Green Ai Solution, Options Vamp, The Options Guru,
  Quantum Snowball, Heyits Stylez, daeron (Trey, Pricing Frontier, Knl Bhg, Shydow Lee.
- **Corp/gov emails:** @salesforce.com, @restoration1.com, @akamai.com, @peak6.com, @ebonex.cc,
  @prove.com.au, @ascendion.com, @scottshipsolutions.com, @worldly.io, @pugcode.works,
  @hermes-labs.ai, @maxex.com, @somnus.systems, @greyiris.ai, @greengeniusai.com, @hiss.finance,
  @veltrix.ceo, @flanders.co.nz.
- **Edu emails:** @asu.edu, @northeastern.edu, @uab.cat, @mmu.edu.my, @utoronto.ca, @edu.devinci.fr,
  @sjsu.edu.
- **Malformed emails:** devakumarb18@.com, moseskirango@.com.
- **Name/email mismatch:** John Lam/jwebster, Nicolas Xu/xu.shenxin, Rick Tienson/ricklubin92,
  Rohith Krishna/rgopi2, Kumar Suraj (salesforce).

## Key findings / pitfalls
- **Broker-MCP/API angle still the richest pool** — `fidelity mcp`/`webull mcp`/`alpaca mcp`/
  `tradier mcp`/`tastytrade api`/`thinkorswim api`/`etrade api` all yielded clean personal-email devs
  building personal brokerage MCP servers/API wrappers. Continue p2 on these.
- **`gamma exposure` p4 / `option chain` p3 / `vix options` p4 / `0dte options` p4 all still fresh.**
- **Name recoveries/fixes:** Hair Parra → Jair Parra (jair.parra@), Robert- Zacchigna → Robert Zacchigna
  (trailing hyphen), Elle Nicole → Elle Roberts (elle.nicole.roberts@ — git name dropped surname),
  quentin kakuda → Quentin Kakuda (title-case), zhang rong → Zhang Rong (title-case).
- **Same-repo multi-contributor pools are productive:** jessecooper/pyetrade (Jesse Cooper, Robert
  Zacchigna, Preston Hunt), DanielDornhardt/ibkr-mcp-server (Daniel Dornhardt, Arjun Divecha),
  JairParra/Risk_Management_European_Options (Jair Parra, Ioan Hirjaba), LouisSch/Two_Factor_Bergomi
  (Louis Schirra — gmail primary, dropped the @edu.devinci.fr dup of same person).
- **Dropped official tastytrade/tastytrade-api-js contributors entirely** (org repo, ambiguous
  employee-vs-community) — prefer personal-repo authors for retail-options demographic.
- **Recurring garbage blocked at harvest via new `BLOCKED_NAMES` set** (Foundry Net, Haji Ryoto,
  Disclosed Capitol, Lux Algo, Stock Market Scan, Quantech Innovation, Gamma Molt, Data Blank, etc.).
- **All cycle-86 post-review corp/edu domains added to `BLOCKED_DOMAINS`** for cycle 87
  (@salesforce.com, @restoration1.com, @akamai.com, @peak6.com, @ebonex.cc, @prove.com.au,
  @ascendion.com, @scottshipsolutions.com, @worldly.io, @pugcode.works, @hermes-labs.ai, @maxex.com,
  @somnus.systems, @greyiris.ai, @greengeniusai.com, @hiss.finance, @veltrix.ceo, @flanders.co.nz;
  edu: @asu.edu, @northeastern.edu, @uab.cat, @mmu.edu.my, @utoronto.ca, @edu.devinci.fr, @sjsu.edu).

## Next cycle
- Broker MCP/API p2: `fidelity mcp` p2, `webull mcp` p2, `alpaca mcp` p2, `tradier mcp` p2,
  `tastytrade api` p2, `thinkorswim api` p2, `etrade api` p2, `schwab mcp` p3, `robinhood mcp` p3,
  `ibkr mcp` p3.
- Continue: `gamma exposure` p5, `option chain` p4, `vix options` p5, `0dte options` p5,
  `max pain` p4, `market data mcp options` p3.
- Fresh adjacent: `etrade mcp` p3, `tastytrade mcp` p3, `options flow mcp` p3, `dealer gamma` p4.
- awesome-quant / awesome-systematic-trading / awesome-deep-trading re-sweep (accrue contributors).
