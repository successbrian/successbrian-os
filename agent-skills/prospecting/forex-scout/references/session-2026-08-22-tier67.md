# Forex Scout — Tier 67 (Aug 22, 2026 cron #2, ~15:21 UTC)

**Window:** `created:>2026-08-21`. Second run of the Aug 22 day.

## Result

10 prospects inserted (IDs 250732404–250732413).

| Repo | Prospect | Email | Source term |
|------|----------|-------|-------------|
| DamianAcri/mt5-algorithmic-trading-research | Damian Acri | damianacridev@gmail.com | metatrader |
| miguelangelo78/tickerall-nt-community | Miguel Santos | santosmiguel25@gmail.com | metatrader |
| param7399/TRADEXPARAM | Param Chavada | paramchavada.dev@gmail.com | forex |
| admininfokoding/mql5-xauusd-trailing-stop | Rusmawan Abdullah Sani | admin@infokoding.com | metatrader |
| ahmaddour-dev/A.D | Ahmad Dour | ahmad.dour@gmail.com | mt5 |
| mrmql5developer/MQL5-2D-Cairo-Style-Graphical-Library | Alex Azaria | mralexazaria@gmail.com | metatrader |
| akoredebolarinwa5-arch/Forex-market-bot | Akorede Bolarinwa | akoredebolarinwa5@gmail.com | forex |
| borhanhadad35-alt/BORHAN-TRADING-BOT | Borhan Hadad | borhanhadad35@gmail.com | trading-bot |
| Soad297/trading-signal-bot | Munjur Alam Khan | munjuralamkhan1@gmail.com | trading-bot |
| ekimmayong/Forex-platform | Ernest James | ekimmayong@gmail.com | forex |

## Findings

- **Search API rate limit (10/min) hit mid-batch.** Canonical terms (forex/mt5/xauusd/gold/xau/
  metatrader/eurusd/mt4/trading-bot) ran, but gold-ea/forex-signal/forex-trading/scalping/smc/
  liquidity/price-action/mql5/exness were rate-limited. Space out >10 searches or drop to 2 batches.
- **`mt4` bare term = ~90% Render template spam.** "created from render-examples/* template" repos
  (mysql-mt4*/tailscale-mt4*/hermes-render-mt4*/browser-use-mt4*/n8n-mt4*/opencode-on-render-mt4*/
  full-stack-fastapi-template-mt4*/php-laravel-docker-mt4*/baby-lovable-mt4*). ~27 of 30 `mt4`
  results were these auto-test repos. Filter `render-examples`/`-mt4`+random-suffix on sight.
- **New name patterns:** `mralexazaria@gmail.com` → drop "Mr" → "Alex Azaria"; `munjuralamkhan1@`
  → "Munjur Alam Khan" (3-part, keep "Alam Khan" surname); `akoredebolarinwa5@` → "Akorede
  Bolarinwa" (Yoruba); `borhanhadad35@` → "Borhan Hadad"; `ahmad.dour@` → "Ahmad Dour".
- **Profile-name fallback works:** `ekimmayong` git-name is handle-only, but Users API name =
  "Ernest James" — use profile name as authoritative even when email local-part = handle.
- **admin@infokoding.com = real owner email.** `admininfokoding/mql5-xauusd-trailing-stop` (★1)
  committer "Rusmawan Abdullah Sani" uses `admin@infokoding.com` (personal blog domain). Kept —
  role-prefix rule waived when the domain is clearly a single-person blog and the git name is a
  real full name.

## High-value repos worth re-mining deeper later

- `a7abn36-wq/gold-ai-ea` — xgboost ONNX trainer for XAU/USD MT5 (committer "Wolf" single-name, skip now)
- `Gotji253/xauusd-multi-agent-trading` — multi-agent AI trading for XAUUSD ("Athipan" single-name, skip)
- `khnmanswy-lang/xauusd-dashboard` — real-time multi-timeframe quant analytics (handle-only, skip)
- `sobrjonvv1/gold-fundamental-master` — XAU/USD via ForexFactory/Fed/DXY (email `legatwins@` no name correlation, skip)
