# Forex Scout — Bare-Term Rotation Map (consolidated)

Consolidated verdicts for GitHub bare single-word search terms, accumulated across Tiers 39–53 (Aug 13–18, 2026). Use this to pick fresh terms each cycle WITHOUT re-reading tier history in SKILL.md.

## Rotation protocol (non-negotiable)

- Use `created:>YESTERDAY` for the "today" window. `created:>today` is EXCLUSIVE and always returns 0.
- Run 2–3 batches of bare SINGLE-WORD terms per cycle. Do NOT compound terms (compound = 0 results / 92%+ overlap).
- Filter hard: keep only repos with forex/gold/XAU/MT5/MQL5/SMC in name or description.
- Search API has its OWN 10/min bucket separate from core 60/hr — search exhaustion is NOT a blocker for the find→clone loop.
- **🔑 TODAY-WINDOW RESILIENCE (Aug 26):** Even after 6-8 sibling forex-scout runs/day saturate the canonical today-only window, `forex`/`mt5`/`xauusd`/`mql5`/`metatrader`/`smc`/`xau`/`gold`/`scalper` STILL yield 5-50 fresh repos each at 9am-3pm UTC. Repos are created continuously — the today-window never fully saturates until late evening. Expect ~50% sibling overlap on same-day 2nd+ runs, but email-dedup catches it. Do NOT skip the today-window even if siblings have run.
- **🔑 `*-cmd` AUTHOR HANDLES:** GitHub usernames ending in `-cmd` are Copilot coding agents. Their commits can still carry real human emails — do NOT skip these repos. Check the commit email; if personal gmail, it's valid.
- **🔑 CHINESE SPAM FARM on `xau` term:** `xaunjt`, `xaupzr` and similar random-5char repos under `xau`/`xauusd` now contain Chinese luxury-goods / heating-element spam comments, NOT forex. Filter on sight.

## Productive terms (have yielded real prospects)

| Term | Notes |
|------|-------|
| forex, mt5, metatrader, xauusd, eurusd | Canonical 5 — heavily mined, still ~0-2/day on a fresh window |
| gold | Productive, HIGH false-positive (jewelry/theme sites) |
| scalping / scalper | Productive (gold scalper EAs) |
| smc | Productive (ICT/SMC EAs); false-positive = school homework + "movimentação de chapa grossa" |
| mql5 / mql4 / mt4 | Productive |
| trading-bot | Productive; false-positive = crypto/stock bots |
| forex-signal / forex-bot / gold-ea / forex-trading | Productive (Tier 48 batch) |
| currency / xau / orderflow / price-action / ict | Productive (Tier 47); currency/ict/orderflow HIGH false-positive |
| liquidity / smart-money / prop-firm | Productive (Tier 53); liquidity+smart-money HIGH false-positive (DeFi/crypto); prop-firm cleaner (prop-challenge journals, XAUUSD prop EAs) |
| candlestick | Productive (Tier 49 — jeff-cline/Candlesticks → Jeff Cline) |
| backtest | Mixed — mostly quant/stock, occasionally forex |
| mt4 / mt5 | Productive (Tier 56 — hermes-trader DeepSeek MT4 agent; mt5 8 repos) |
| tradingview | Productive (Tier 56 — pine indicators + mt5-tradingview-mcp) |
| oanda | Productive, low count (Tier 56 — x-copy-trade-tool-demo) |
| mt5-bridge | Productive (Tier 79 — BEST vein: real devs w/ personal emails, 20 relevant) |
| prop-challenge / funded-account | Productive (Tier 79 — prop-firm journalling/simulator devs) |
| carry-trade / currency-hedge | Productive (Tier 79 — real FX quants, .edu/personal-domain emails) |

## Dead terms (0 results on fresh window — do not re-run)

`gbpusd`, `lotsize`, `gbpusd+trading`, `forex+telegram+bot`, `forex+scalping+bot`, `currency+trading+python`, `usdzar+trading`, `audusd+trading`, `nzdusd+trading`, `usdcad+bot`, `gbpjpy+trading`, `forex+pip+calculator`, `forex+trading+bot`, `mql4`, `forex-algo`, `forex-strategy`, `forex-journal`, `forex-vps`, `forex-arbitrage`, `forex-robot`, `fx-bot`, `forex-indicator`, `funded-trader`, `prop-trading`, `fxcm`, `icmarkets`, `forex-api`, `propfirm` (Tier 56), `forex-ml`, `currency-pair`, `gold-trading-bot`, `trade-copier`, `ea-mt4`, `mt5-bot`, `forex-dashboard`, `gold-ea-mt5` (Tier 57), `pinescript` (Tier 58), `swing-trading`, `oanda`, `expert-advisor`, `ctrader`, `forex-signal`, `gold-ea` (Tier 59), `mt5-expert`, `xauusd-ea` (Tier 60), `forex-ea`, `mt5-python`, `xauusd-bot`, `supertrend`, `bollinger`, `macd`, `rsi`, `martingale`, `grid-trading`, `signal-bot`, `fx-trading`, `metatrader5`, `forex-ai` (Tier 63 — all 0 fresh forex repos), `candlestick`, `prop-firm` (Tier 64 — 0 fresh). NOTE: `mt4` REMOVED from dead — yielded 1 (hermes-trader) on Tier 56 fresh window. **Tier 80 fresh-term batch ALL DEAD (0):** `mt5-python` (confirmed), `telegram-mt5`, `discord-mt5`, `mt5-api`, `fx-strategy`, `fx-backtest`, `fx-quant`, `currency-risk`, `fx-options`. `mt5-bridge` = mined out (Tier 80 re-run 0, was productive Tier 79).

## False-positive-heavy bare terms (near-100% noise — skip or filter hard)

| Term | Dominant noise |
|------|----------------|
| pip | pipeline / pip-install |
| robot | robotics |
| volume | Docker volume / audio volume |
| swing | Java Swing GUI (student projects) |
| fibonacci | math homework |
| indicator | generic (KPI, LED, fitness, threat) |
| breakout | games / PMOD hardware |
| hedging | stock/options/crypto (not forex) |
| copier | photocopiers / games |
| propfirm | mostly empty shells |
| daytrader | alpaca (US stocks, not forex) |
| exness | mixed noise |
| ict | ~100% school ICT homework (Tugas ICT/ICT312/ICT40120/rwanda-ict-hub) — SKIP |
| currency | ~100% currency-converter tutorial apps — SKIP |
| orderflow | e-commerce order-processing pipelines — SKIP (only quant/microstructure repos like milocaetano/twowaymind are forex-relevant) |
| xauusd-bot | LOW yield re-run (Tier 79 — mostly noreply/.local/@container burners) |
| gold-signal | ~100% brand/bot farms (Tier 79 — targetgroup1, GoldLifeXAUUSD, ludwigwilliiams) |
| alpha-capital | ~100% VC/DeFi/equity noise (Tier 79 — skip; only tshegofatsodidibeng "CODING MT5" was real) |
| funded-account | ~60% futures (Topstep/NinjaTrader ES-NQ) or bank/DeFi — not forex (Tier 79) |
| ea | matches "e-a" substrings: easy*/earth*/eating* + Azure CFN synthetic repos (1217 results, ~100% noise) |
| mt5 (NLP collision) | `google-mT5` / `cross-lingual-absa` = multilingual-T5 **language model** repos (mBERT/XLM-R/transformer/ABSA desc) — NOT MetaTrader. Filter on sight (Tier 80). |

## Known content farms / filter-on-sight accounts

- `ischhfd83@rambler.ru` sockpuppet network (Aug 25) — FIVE handles share one burner email, all MT5/forex indicator repos Jul 22–23: Quorvathz, ZovraT, NulveKN, Valtorim, Avenmoqe. Filter email on sight.
- `fvg` bare term ≈90% spam farm (random-handle + random-5char repo names, same signature as Tier 65 `fx` farms).
- `fbs` bare term = 100% Firstbit Solution Institute homework ("FBS all activities").
- `atr` bare term = 100% noise (Adaptive Teacher Routing / ATRAC9 audio / Atrium / Atris).
- `kaleemullahkhan786` — 15 MT5 EA template repos, all empty clones
- `@jmp9.com` accounts: `Evangeline668`, `Clementinemaster`, `Anastasiamaster`
- `nantongojollin-web` — "Automated mt5 trading platform" template farm
- `getdata-finance` — org data-dump account
- Any repo with description "Automated mt5 trading platform"
- `fiemoulawvet-commits` — 3 repos "It is an forex bot", handle-only author (Aug 17)
- `lovable` AI-generated repos — `noreply@lovable.dev` (Aug 17)
- Deriv App Builder templates — "Trading app generated by Deriv App Builder" (Gillmanm, Deez-bot, Riskie123, Pinchesmpatiz, davianrico20, Cmungai2, vision-bot-ops) (Aug 17)
- `mql` bare term → ~80% spam handles (mqlwhx, mqljti, mqluzo, mqlcul...) (Aug 17)
- `liquiditywatch` → 14+ identical "LiquidityWatch — Tracks liquidity pool changes" repos (rahat27042025/mdd27392/gitgreen-dev/mdkingboss52/mdrocky467588/naammd517/maroof6287/mnur87268/partha27042025/rockyvai3565) (Aug 22)
- `static-web-apps-testing-org` + `devhub-blue-sea-*` — Azure CFN synthetic repos ("Empty Repository created by CFN", `synthetics-swa-*` traffic/secrets/appsettings tests) (Aug 18)
- **`*-cmd` author handles** — `vicqigemini-cmd`, etc. GitHub Copilot AI coding agents. NOT spam — check the commit email; if it's a real personal gmail, the repo is valid.

## Burner / fake-email signals (skip on sight)

- Local-part contains "notname" / "noname"
- Fake local domains: `bot@trading.local`, `codex@local.invalid`, `@*.local`
- `@example.com`, `@replit.com`, `assistant@example.com`
- Anthropic noreply (`noreply@anthropic.com`), Apple private relay (`privaterelay.appleid.com`)
- Phone-as-email (`15156264985@163.com`), QQ/126/163 burner domains without a parseable name
