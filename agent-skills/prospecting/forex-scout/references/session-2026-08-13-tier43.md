# Forex Scout — Session Aug 13, 2026 (Tier 43, cron #4, 14:20 CDT)

**Method:** BARE single-word GitHub query rotation, `created:>2026-08-12` (same-day rolling window). Rotated the Tier 42 next-cycle candidates + several fresh single-word terms. All `kaleemullahkhan786` farm repos filtered on sight.

**Prospects found: 9** (DB IDs 236666896–236666904)
**Total forex-scout DB: 396 (was 387)**

## Productive Repos

| Repo | Prospect | Email |
|------|----------|-------|
| `WasiliYusuf/VERTEX-FOREX-ACADEMY` | Wasili Yusuf | wasiliyusuf01@gmail.com |
| `gbmfortinho/MT5Advisors-Expert` | Gabriel De Melo | GBM13728@alesc.sc.gov.br |
| `Zero1140/quant-factory` | Guillermo Guerra | guillermoguerra0000@gmail.com |
| `ananyaranjan/Forex-Bottom-Detector` | Ananya Ranjan | ranjan.ananya5@gmail.com |
| `Mashudu05/TradingBot` | Mashudu Lambani | lambanimashudu8@gmail.com |
| `aurelefgh/bot-app` | Aurele Biscot | aurele.biscot@gmail.com |
| `fabenaliam/trading-bot` | Fabien Ledoux | fledoux@enaliam.fr |
| `MoisesRT/trading-bot` | Moises Rezonzew | moisesrt@gmail.com |
| `derschocker/Trading-Bot` | Emmanuel Bessong | emmanuelbessong@icloud.com |

## Dry Holes (Tier 43)

| Repo | Reason |
|------|--------|
| `crosbeen/mexc-scalper-bot` (+`-mr`) | Crypto (MEXC exchange), not forex |
| `real-billsheng/Polymarket-Taker-Trading-Bot` | Crypto/polymarket BTC, not forex |
| `xibusuper/data-feeder` | Profile "Albert Corum" vs commit email "chenghaijin" (Chinese) = NAME/EMAIL MISMATCH |
| `QuantDinger-Community/quantdinger` | "kisska-5047" handle unparseable, email "plocekmaxnowacki" ambiguous split |
| `anirudhatalmale6-alt/order-blocks-sr-indicator` | Profile "Anirudha Talmale" but only commit is "nirmaljit <noreply@users.noreply>" — no reachable email |
| `TUTUCrypto/tradingview-risk-position-calculator` | Handle + proton.me privacy email, no name |
| `shayan9689/stop-order-trading-bot` | Empty repo (no commits) |
| `Riyad-1/quant-trading-platform` | Empty repo (no commits) |
| `hamdy-dotcom/trading-bot` | Single name "Hamdy" + generic admin@mantoog.com |
| `facucasalanguida-dotcom/trading-bot` | Empty repo (no commits) |
| `MuhuseenB111/MX-PS-HUB-` | Web3 platform, not forex |

## Term Yield (created:>2026-08-12)

| Term | Repos | Productive |
|------|-------|-----------|
| `expert-advisor` | 18 | 1 (gbmfortinho) — rest = kaleemullahkhan786 farm |
| `forex-signal` | 3 | 1 (WasiliYusuf) |
| `scalper` | 5 | 0 (1 empty, 1 crypto, 3 already-cataloged) |
| `trading-bot` | 20 | 4 (Mashudu05, fabenaliam, MoisesRT, derschocker) — many crypto/generic |
| `order-block` | 3 | 0 (1 no-email, 1 farm, 1 non-forex PDF tool) |
| `gold-trading` | 9 | 0 (all overlap w/ Tiers 39-42) |
| `forex-bot` | 6 | 0 (all already cataloged) |
| `gold-ea`/`xauusd-ea`/`metatrader4`/`mql4-bot`/`smc-indicator`/`liquidity-sweep`/`fair-value-gap`/`pine-script`/`currency-bot`/`gold-scraper`/`forex-dashboard` | 0 | — |

**Dead terms this cycle (0 repos):** `gold-scraper`, `forex-dashboard`, `currency-bot`, `metatrader4`, `mql4-bot`, `smc-indicator`, `liquidity-sweep`, `fair-value-gap`, `pine-script`, `xauusd-ea`.

## Name Inference Patterns (Tier 43)

- `wasiliyusuf01@gmail.com` + CamelCase handle "WasiliYusuf" → "Wasili" "Yusuf" (handle is FirstLast)
- `lambanimashudu8@gmail.com` → "Mashudu" "Lambani" (Southern African surname-first: email = lambani+mashudu)
- `guillermoguerra0000@gmail.com` + handle "Zero1140" → "Guillermo" "Guerra" (email local-part authoritative over opaque handle)
- `ranjan.ananya5@gmail.com` → "Ananya" "Ranjan" (Indian: email = last.first, reverse for DB)
- `emmanuelbessong@icloud.com` + handle "derschocker" → "Emmanuel" "Bessong" (Nigerian first+last in email)
- `aurele.biscot@gmail.com` → "Aurele" "Biscot" (French first.last dot-separated)
- `fledoux@enaliam.fr` + git "Fabien Ledoux" → "Fabien" "Ledoux" (company-domain email, git name authoritative)
- `moisesrt@gmail.com` + git "Moises Rezonzew" → "Moises" "Rezonzew" (git name authoritative; DROP the slack-corp.com work email, use personal gmail)

## Key Findings

- **Same-day window still productive at 14:20 CDT** — Tier 41 (cron #2), Tier 42 (cron #3 12:27), and Tier 43 (cron #4 14:20) all found fresh prospects on `created:>2026-08-12`. New repos keep being created throughout Aug 13.
- **`trading-bot` is a high-volume generic term** (20 repos) but ~60% are crypto/generic — filter for forex/gold/fx/quant relevance. 4/20 productive.
- **`expert-advisor` term is now ~90% `kaleemullahkhan786` farm** — 16 of 18 repos. The farm is aggressively flooding EA terms.
- **Name/email MISMATCH rule extended to profile name vs commit email:** `xibusuper` profile "Albert Corum" but commit email maps to a Chinese name — same skip rule as the prior "audreyarchibald/hansonchan" case, just profile-name vs email (not handle vs email).

## Next-Cycle Term Rotation Candidates (fresh, untested)

`forex-scalping`, `forex-algo`, `forex-backtest`, `gold-scalper`, `currency-pair`, `forex-arbitrage`, `quant-forex`, `fx-bot-mt5`, `ea-mt5`, `indicator-mt5`, `xauusd-trading`, `forex-strategy`, `forex-ml`, `smc-trading`, `ict-indicator`, `forex-vps`, `pip-calculator`, `forex-journal`.
