# Forex Scout — Tier 79 (Aug 25, 2026 cron #2, ~07:36 UTC)

Second run Aug 25 (~2h after Tier 78). Followed Tier 78 next-run guidance: widened window to
`created:>2026-07-10` (Jul 10–20 gap) and rotated FRESH prop-firm / funded-account / bridge /
carry-trade / economic-calendar terms.

## Terms and outcome

| Term | Raw | Relevant | Notes |
|------|-----|----------|-------|
| mt5-bridge | 30 | ~20 | BEST vein — real individual devs, personal emails. kayasolomon, tkshukla, pawanbudati, Albidev1, PTHAICAP (Pham), jacobsitumiseng, Danoweb, jayadevrana, Parallax247, mrskyy19, konkovev, muditgupta, TheoLepTL, StuartWickoff, tshegofatso |
| prop-challenge | 30 | ~12 | ujjawal2003, hafizzatrusli, Abassid0, lhenriet, dq35, GithinjiHans, Herdham, Shahmiruuu, alejandropalo, jalv92(FVGFlow/FundedPath futures) |
| funded-account | 30 | ~8 | ceyre-boop, zain892, shankarmishra (name/email mismatch — skipped), mostly futures (Topstep/NinjaTrader) + bank/DeFi noise |
| carry-trade | 30 | ~6 | BenyaminSuicmez, malikaverma, samu-spl, trishatjokro, EErnandes05, nateemma (fx-strategy-framework) — real FX quants |
| economic-calendar | 30 | ~4 | dadak-hue, LoanXfer, gitfath, vex-quantdev — mixed, some handle-only |
| xauusd-bot (re-run) | 30 | ~12 | nazhmi12(noreply), ijarija(tokokita — no name), kurmikrotegalboto(.local), zalexei79(handle-only) — LOW yield, mostly noreply/burner |
| order-flow | 30 | ~2 | milocaetano/quantick (Camilo Caetano), twowaymind/orderflow-metrics (handle-only) — quant repos only; rest ~100% e-commerce order-processing |
| fvg | 30 | ~2 | foeed/FvgGold-EA (noreply-only), PanditDivyansh/FVGscalping (Divyansh Pandit) — ~90% spam farms continue |
| ctrader-ea | 1 | 1 | StuartWickoff/EA_MQL5_CBOT_CTRADER (git name "david" + handle "StuartWickoff" + email "boitiebl" MISMATCH — skipped) |
| gold-signal (re-run) | 30 | ~1 | mostly brand/bot/noreply farms (targetgroup1, teachdiagram, GoldLifeXAUUSD, ludwigwilliiams) |
| forex-news | 30 | ~2 | M-Ahsan-Takmeel(noreply), mideajayi(bot-only), willa8m(noreply), yiannisdoul (Yiannis D / yiannis@idoul.dev — surname unclear, skipped) |
| currency-hedge | 30 | ~1 | anshikaaa29/fx-hedging-monte-carlo (did not clone — deprioritized) |
| alpha-capital | 30 | ~1 | tshegofatsodidibeng-jpg/DIDO-ALPHA-CAPITAL (CODING MT5 → Tshegofatso Didibeng); rest = VC/DeFi/equity noise |
| mffx | 1 | 0 | empty |
| funderpro | 1 | 0 | empty |
| central-bank / interest-rate | ~6 | ~0 | academic NLP/thesis repos |

## Inserted (21, IDs 265230437–265230457)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 265230437 | Camilo Caetano | camilo.s.caetano@gmail.com | milocaetano/quantick (order-flow bars, Rust) |
| 265230438 | Divyansh Pandit | furanthiopene@gmail.com | PanditDivyansh/FVGscalping |
| 265230439 | Hafizzat Rusli | fizat6989@gmail.com | hafizzatrusli/risk-dashboard (MT5 prop telemetry) |
| 265230440 | Sherifat Buhari | sherifatbuhari609@gmail.com | Abassid0/qmp-forex-bot |
| 265230441 | Lucien Henriet | hlucien555@gmail.com | lhenriet-bit/prop-odds |
| 265230442 | Hanson Mwangi | hanson4e@gmail.com | GithinjiHans/PropFirmEval |
| 265230443 | Musa Babatunde | musaadambabatunde@gmail.com | Herdham/propsafe |
| 265230444 | Alejandro Palombizio | aa.palombizio@gmail.com | alejandropalo/prop-firm-monte-carlo |
| 265230445 | Colin Eyre | colineyre222@gmail.com | ceyre-boop/passing-funded-account-1- |
| 265230446 | Muhammad Zain Shah | zs5504054@gmail.com | zain892/FDA-funded-accounts-risk-lodger- |
| 265230447 | Kaya Solomon | kaya.solomon24@gmail.com | kayasolomon/mt5-bridge |
| 265230448 | Pavan Budati | pawan1122143@gmail.com | pawanbudati/mt5-local-bridge |
| 265230449 | Jacob Situmiseng | jacobsitumiseng52@gmail.com | jacobsitumiseng52-cpu/Quantumprobot-mt5-bridge |
| 265230450 | Daniel Reed | danreed1986@gmail.com | Danoweb/mt5-bridge-webull |
| 265230451 | Mudit Gupta | mudit@voxvaani.com | muditgupta-codez/ai-trading-bot |
| 265230452 | Tshegofatso Didibeng | tshegofatsodidibeng@gmail.com | tshegofatsodidibeng-jpg/DIDO-ALPHA-CAPITAL |
| 265230453 | Benyamin Suicmez | b.suicmez@gmx.de | BenyaminSuicmez/FX_Carry_Trade_Backtest |
| 265230454 | Malika Verma | malikaverma@outlook.com | malikaverma/FX-Carry-Trade-Analysis |
| 265230455 | Samuel Sprauel | samuel@sprauel.org | samu-spl/Yen-Carry-Trade-Backtest |
| 265230456 | Enrique Ernandes | enriqueernandes1505@gmail.com | EErnandes05/Trainee-project-FGV-Quant---FX-Carry-Trade |
| 265230457 | Philip Price | philprice95@gmail.com | nateemma/fx-strategy-framework |

## Dupes (5, sibling-inserted)
Ujjawal Singh, Shahmeer Subhani, Thai Pham (pnhongthai — Vietnamese), Jayadev Rana, Trisha Tjokrosapoetro.

## Dry holes / skip-on-sight (new this tier)
- `mt5-bridge` = BEST new vein. But filter: tronnew/mt5bridge = our own OpenClaw Chile (skip),
  kaleemullahkhan786 farm, kingmafa-ai (handle-only), nshah20 (pine test), meghalcoding,
  FinhubKh, SiddhuShkya, qileqile97, DemonHunter01, RapperTapper (handle-only/no-name).
- `order-flow` bare term ≈95% e-commerce order-processing (DiogoRocha07/PedroGeneroso/CamilaQS/
  DRM2001/Saad2618/vaishnavipatil978 etc). Only quant/microstructure repos (milocaetano,
  twowaymind) are forex-relevant.
- `xauusd-bot` re-run LOW yield — mostly noreply/burner (.local, @container, bot@). 
- `funded-account` ≈60% futures (Topstep/NinjaTrader ES-NQ) or bank/DeFi — not forex.
- `gold-signal` re-run ≈100% brand/bot farms (targetgroup1, GoldLifeXAUUSD, ludwigwilliiams).
- `alpha-capital` ≈100% VC/DeFi/equity noise (api-evangelist, varun-vijayanand bank, polymarket).
- `forexcom` confirmed DEAD (0) again. `mffx`/`funderpro` empty. `central-bank`/`interest-rate`
  = academic NLP/thesis repos.

## Name inference patterns (new)
- **surname-first handle (Indonesian):** jacobsitumiseng52 → Jacob Situmiseng.
- **personal-domain = surname:** samuel@sprauel.org (git "Samuel" only) → Samuel Sprauel.
- **git-name=surname + email-gives-given (Nigerian):** "Buhari" + sherifatbuhari609@ → Sherifat Buhari.
- **drop-middle (Nigerian):** "Musa Adam Babatunde" → Musa Babatunde.
- **compound Muslim given + surname:** "Muhammad Zain Shah" → Muhammad Zain / Shah.
- **Vietnamese full name:** "Pham Nguyen Hong Thai" → first=Thai last=Pham (family-first order).
- **name/email MISMATCH skips:** shankarmishra (git "Shankar" vs naveen@vizilare.com),
  StuartWickoff (git "david" + handle "StuartWickoff" vs boitiebl@gmail.com).

## Next-run guidance
- `mt5-bridge` is the fresh high-yield vein — re-run with wider window for next-day repos,
  but it's now partially mined (Jul 10–20 gap). Also untapped siblings: `mt5-python`,
  `telegram-mt5`, `tradingview-webhook`, `discord-mt5`, `mt5-api`, `mt5-rest`.
- `prop-challenge`/`prop-firm`/`funded-account` + `carry-trade`/`fx-hedging` quant repos are rich —
  try `fx-strategy`, `fx-backtest`, `fx-quant`, `currency-risk`, `fx-options`.
- `economic-calendar`/`forex-news` mostly handle-only/bot — deprioritize.
- Do NOT compound terms.
