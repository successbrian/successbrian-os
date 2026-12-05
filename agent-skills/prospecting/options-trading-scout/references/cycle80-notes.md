# Cycle 80 Notes — Aug 26, 2026

## Result
- **65 clean net-new** (DB people 1628 → 1693, emails 1608 → 1673). IDs 267303875–267303939.
- Every person has primary_email + emails row (verified: 65/65 email rows for inserted person_ids).

## Method
15 spread-strategy / higher-order-greek / ticker angles (cycle-79 "next" recs):
`poor man's covered call`, `pmcc`, `0dte`, `vanna charm`, `volatility skew`,
`volatility smile`, `volatility term structure`, `vix options`, `spx 0dte`,
`iron butterfly`, `calendar spread options`, `diagonal spread`, `spy options`,
`nvda options`, `qqq options` → 353 unique repos → cloned (~1 repo hung on
`anahatsingh-ui/options-dataset-hist` — large dataset repo, killed the clone to
unblock) → 153 curated → 94 net-new after email/name dedup → **65 clean after
post-review** (29 rejected).

## Post-review rejection patterns (token collisions, ~31% of net-new)
- **`pmcc` collides with "Peter MacCallum Cancer Centre"** — `PMCC-CancerGenomicsTRC`
  repos, `EGC-PMCC2.1`, supercomputer-hostname emails (`@setonix-07...pawsey.org.au`).
- **`nvda` collides with NVDA screen-reader** (NonVisual Desktop Access) — MetaTrader
  add-ons, TerminalMenuNav, browserOptions, terminal menu navigation.
- **`diagonal`/`spread` collide with spreadsheets** — `SpreadJS_Cell_Diagonal` (GrapeCity),
  cell-diagonal UI repos.
- **`iron butterfly` collides with iron-metal** — construction ERP "Bald-Man-s-Iron-Butterfly".
- **Org/brand handles ≠ people:** `Center For Deep Imaging`, `Marketing Xa`
  (@grapecity.com), `Raghu Softcons` (@softcons.net), `Cyber Link` (@xganon.com),
  `Yarn Financial`, `Kach Products` (@kachattireshop.com), `Dark Horse` (trading brand —
  recovered real name "Travis Cralle" from email local-part `traviscralle26`).
- **Junk names:** `King Enderdragon`, `Navy Jackdaw Gap`, `Mathisv Coursmaths`
  ("Coursmaths"=French "math course" placeholder), `Ru Flo`, `Zduvall Benesch`
  (@beneschlaw.com = law-firm surname, `Zduvall` is a handle).
- **Name fixes applied:** `Seanadams Work`→"Sean Adams", `Chenqi- Wu`→"Chenqi Wu",
  `Tw Yucheng`→"Yucheng Chang", `Weiqi Wang Math`→"Weiqi Wang" (drop dept tag),
  `Dark Horse`→"Travis Cralle" (email recovery), `Nared Fsk`+`Nared Fu`(dup same
  person) → single "Nared Fu" w/ personal gmail.
- **Skipped corporate-but-named (kept instead — strong options signal):**
  Chris Frewin @solve.ch, Matthew Peters @seda.xyz, Rob Kwok @genfin.ai,
  Xiang Fei @leyantech.com. These are clearly options practitioners (not the
  unrelated-corp pattern from cycle 70).

## Notable prospects
- Travis Cralle (DarkHorseTrading/dealer-gamma-precision) — 1,090-session SPY/SPX/QQQ/NDX
  dealer-gamma research. High-value retail researcher.
- Weiqi Wang (flat_flyer) — Option Alpha Flat Flyer SPX 0DTE iron butterfly analysis.
- Emmanuel Adutwum (skewdesk) — C++20 index options market-making engine.
- Jay Wolberg (options-scanner) — GEX/vol-structure/skew/dealer-positioning dashboard.

## Next cycle
Spread/greek/ticker angles still fresh (only p1 mined, 0-1 dup seen). Continue:
`option screener`, `ratio spread`, `long straddle`, `strangle`, `butterfly spread`,
`risk reversal`, `covered strangle`, `condor`, ticker p2 (`spy options`/`nvda options`/
`qqq options` page 2), `vix futures`, `vix options` p2, `gama flip`, `delta hedging`,
`vol arb`. Also re-sweep `awesome-quant` (accrues contributors).
