# Forex Scout Session — Aug 14, 2026 (forex page 6)

## Summary
- Strategy: Browser-scraped `github.com/topics/forex?page=6` for uncataloged repos
- 10 repos tested (from 20 on page), 5 already cataloged company/org, 5 company/org skipped
- 7 new prospects found from 5 productive repos
- DB IDs: 234987950–234987956
- 84 repos cataloged (79 prior + 5 new productive)
- Total forex-scout prospects: 211

## Repos Tested

### Productive
| Repo | Stars | Language | Yield | Notes |
|------|-------|----------|-------|-------|
| `Bilovodskyi/ai-trading-journal` | 67 | TypeScript | 1 email | Bohdan Bilovodskyi, solo dev |
| `peterszombati/xapi-node` | 63 | TypeScript | 1 email | Peter Szombati, solo dev |
| `igoropaniuk/stonks-cli` | 57 | Python | 1 email | Igor Opaniuk, solo dev |
| `andrevlima/economic-calendar-api` | 57 | PHP | 1 email | Andre Lima, solo dev |
| `Gbox4/forx` | 59 | Python | 2 emails | Gabe Banks + Josh Skidmore |
| `mdn522/binaryapi` | 57 | Python | 1 email | Abdullah Mallik, solo dev |

### Dry Holes
| Repo | Stars | Reason |
|------|-------|--------|
| `Mo-Khalifa96/Forex-Trading-Bot` | 58 | Empty clone (no commits) |
| `5ymph0en1x/Heptet` | 64 | Empty clone (no commits) |
| `raracraz/Golden-Strategist-EA` | 65 | Handle-only git name "raynac", can't parse last name |
| `mazmazz/Mql4ToMql5` | 57 | "Marco Z" — 1-char last name, below threshold |

### Already Cataloged (skipped)
| Repo | Stars | Reason |
|------|-------|--------|
| `KVignesh122/MT5-SMC-trading-bot` | 69 | Tier 5 — dry hole (empty) |
| `EarnForex/Trailing-Stop-on-Profit` | 66 | Company account, already cataloged |
| `EarnForex/News-Trader` | 52 | Company account, already cataloged |

### Company/Org (not tested)
`SaxoBank/openapi-samples-js` (67★), `spotware/cTraderFixPy` (60★), `CTradeExchange/free-forex-market-data` (53★), `fortesenselabs/trade_flow` (57★), `Tim55667757/PriceGenerator` (53★), `niiisho/TradingView-MT5-Bridge` (55★), `alm0ra/paper_trading_view` (62★)

## Prospects Inserted (7 people, 7 emails)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 234987950 | Bohdan Bilovodskyi | bilovodskyi@gmail.com | Bilovodskyi/ai-trading-journal |
| 234987951 | Peter Szombati | szombatipeti7@gmail.com | peterszombati/xapi-node |
| 234987952 | Igor Opaniuk | igor.opaniuk@gmail.com | igoropaniuk/stonks-cli |
| 234987953 | Andre Lima | andrelimamail@gmail.com | andrevlima/economic-calendar-api |
| 234987954 | Gabe Banks | gabe@gabebanks.net | Gbox4/forx |
| 234987955 | Josh Skidmore | josh@josh.sc | Gbox4/forx |
| 234987956 | Abdullah Mallik | mdn522@gmail.com | mdn522/binaryapi |

## dev.to Attempt
- 7 profiles checked (matthieu_david, anrodriguez, kalos889, kels180, aditimishra02, austin_oketch, shridhargv)
- 2 emails found but BOTH already exist in DB: An Rodriguez (id=234959202) and Aditi Mishra (id=234957483)
- Matthieu David: no GitHub profile found under `matthieudavid`, no email on dev.to
- austin_oketch, shridhargv: previously checked, no emails

## Key Insights

1. **Page 6 better than expected** — 7 prospects from 5 productive repos, matching page 5 (9) and beating page 4 (4)
2. **Empty clone rate rising** — 2 of 10 repos (Mo-Khalifa96, 5ymph0en1x) were empty. At this star level (<70), repos are frequently abandoned or never had real code.
3. **84 repos now cataloged** — page 7 (stars <52) expected to be near-100% dry with high empty clone rate
4. **Total prospects: 211** — steady growth from GitHub as primary source
5. **Two multi-contributor repos in low-star band** — Gbox4/forx yielded 2 (Gabe Banks + Josh Skidmore), surprising for 59★ repo

## Next Run Priority

**Page 7 is NOT worth it** — stars <52, empty clone rate likely >50%. Instead pivot to:
1. **TradingView author profiles** — browser-based, find authors with personal sites
2. **ForexFactory.com forums** — profile pages with trader bios
3. **Fresh GitHub search** — repos created in last 6 months with "forex" + "python" that haven't appeared in topic pages
4. **Cross-scout pipeline** — Greg Porter and William Studer (from page 5) relevant to options-scout
