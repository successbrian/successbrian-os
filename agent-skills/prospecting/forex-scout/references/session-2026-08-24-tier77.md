# Forex Scout — Tier 77 (Aug 24, 2026 cron #9)

Ninth same-day run. Window widened to 28 days (`created:>2026-07-27`) to tap the Jul 27–Aug 3 gap
(Tier 76 used a 21-day `>2026-08-03` window; Tier 75 used 14-day).

## Terms (25) and outcome

| Term | Raw | Relevant | Notes |
|------|-----|----------|-------|
| usdchf | 6 | 1 real | Evan Arthurs mean-reversion (Jul 28 gap) — rest getdata-finance dumps |
| eurjpy | 9 | 0 real | 100% getdata-finance OHLCV dump org |
| usdcad | 11 | 0 real | 100% getdata-finance dumps |
| audjpy | 1 | 1 | rathodkaran2000 ARIMA (Karan Rathod) |
| nzdjpy / eurnzd / xtb / xm | 0 | 0 | DEAD (0 results on 28-day window) |
| fundingpips | 2 | 1 | Shahmiruuu Prop-Firm-Simulator (Shahmeer Subhani) |
| topstep | 9 | ~5 | Hick3129 (noreply), abdulxahmed (Abdul Ahmed), others noisy |
| fundednext | 4 | ~2 | mostly brand/empty |
| darwinex | 2 | 2 | perrierjulien (Julien Perrier), sodiasm (noreply) |
| ichimoku | 19 | ~6 real | micheleblasi (Michele Blasi), BrentInventions (single-name), qaderizadeh (replit noreply), speaktothewind (business email) |
| stochastic | 40 | ~0 | 100% noise (math/ML papers, non-trading) |
| order-block | 22 | ~8 real | manjunu-prog, Dika1485, Shubhamlandge, rehanqx (hacker handle), koredeve (mismatch), philasandeinnocent, Khaymat (mismatch), TheSecretlifeOfX (Wisdom Val) |
| supply-demand | 4 | ~1 | MahdiMasoumian (crypto/ML, not forex) |
| elliott-wave | 12 | ~6 real | basoooly999 (handle-only), phillipklh (Phillip Koelsche), soumyabandi (Soumya Bandi), khuzaimazip (Muhammad Khuzaima), noahnan-max (company email), SCopier899 (noreply) |
| mt5-ea | 40 | ~15 real | damian-kolakowski (Damian Kołakowski), histvan86 (single name Istvan), goldminerai (brand), NadirAliOfficial (dupe), Rhett-Q (QQ burner), moontariq (noreply), cosi12 (company), etc. |
| mt5-indicator | 12 | ~4 real | rabiumuhdjalo (apple relay), vedkanani (.local), TradingCoder45 (handle-only), lalindusha-bit (Lalindu Shalika — dupe) |
| forex/mt5/xauusd/gold/scalping/smc/trading-bot | 40 each | ~50 real total | canonical re-run caught Jul 28–Aug 3 gap repos |

## Inserted (13, IDs 263535749–263535761)

| ID | Name | Email | Repo |
|----|------|-------|------|
| 263535749 | Evan Arthurs | evan82130@gmail.com | Ibuildsystems/usdchf-mean-reversion |
| 263535750 | Damian Kolakowski | kolakowski.damian@gmail.com | damian-kolakowski/bossafx-voodoo |
| 263535751 | Michele Blasi | micheleblasi03081963@gmail.com | micheleblasi03081963-ops/ICHIMOKU |
| 263535752 | Shahmeer Subhani | shahmeer.a.subhani@gmail.com | Shahmiruuu/Prop-Firm-Simulator- |
| 263535753 | Abdul Ahmed | ahmedabdulk10@gmail.com | abdulxahmed/futures-broker-copytrader |
| 263535754 | Julien Perrier | perrierjulien.1403@gmail.com | perrierjulien1403-spec/EA-MT5-multi-symbole |
| 263535755 | Priandika Anugrah | ptiandika@gmail.com | Dika1485/order_blocks_smc |
| 263535756 | Philasande Innocent | philasandeinnocent215@gmail.com | philasandeinnocent215-svg/reclaimed-order-block-ict-mt5 |
| 263535757 | Wisdom Val | wisdomval45@gmail.com | TheSecretlifeOfX/fx-desk |
| 263535758 | Soumya Bandi | soumyabandi252@gmail.com | soumyabandi252/elliott-wave-dashboard |
| 263535759 | Phillip Koelsche | pkoelsche@gmail.com | phillipklh/ew |
| 263535760 | Muhammad Khuzaima | khuzaimarajj313@gmail.com | khuzaimazip/AURIC-Order-flow-Wave-intelligence |
| 263535761 | Karan Rathod | rathodkaran2000@gmail.com | rathodkaran2000/AUD-JPY-Exchange-Rate-Volatility-Forecasting |

## Dupes (3, sibling-inserted)
- Shubham Landge (landgeshubham1834@gmail.com)
- Nadir Khan (nadiralikhanofficial1@gmail.com) — Nadir Ali Khan
- Lalindu Shalika (lalindu.sha@gmail.com)

## Dry holes / skip-on-sight (new this tier)
- `getdata-finance` — org data-dump, one repo per OHLCV timeframe per pair (eurjpy/usdchf/usdcad × 1m/3m/5m/15m/30m/1h/4h/12h/1d/1w). FILTER.
- `smc` bare term ~70% false-positive on wide window: Super Mario Club FCNS mock server, Simplified MIPS CPU, Sattor Medical Center, SMCAgent (system monitor), "Simplified MIPS". Keep forex/gold/XAU filter hard.
- `trading-bot` = polymarket crypto bots (alfabrandao324, Rzombie345, erkahz, DiegoBermud65, thxthanxwe, snpsnp21, iceleen — all Polymarket BTC Up/Down AI bot spam).
- `stochastic` = 100% noise (statistics/ML papers, no trading).
- @jmp9.com farms reappeared under `xauusd`: Evangeline668, Clementinemaster, Anastasiamaster (MT4 strategy template repos).
- Noreply-only accounts (skip): skykuler, Samet-stack, moontariq, SCopier899, Nyaaany, gallantichi (t.me only), Hick3129, sodiasm, Sanujan12, qaderizadeh (@users.noreply.replit.com).
- Apple private relay: rabiumuhdjalo (rggnjy54d9@privaterelay.appleid.com) — real name "Rabiu Muhd Jalo" but unusable email.
- QQ burner: Rhett-Q (1716814539@qq.com).
- `.local` fake: vedkanani (veds-Laptop.local), lalindusha (icbtcampus.local).
- Company emails (skip): cosi12 (midland.com.cn), noahnan-max (vijimgroup.com), speaktothewind (elementalhealthandnutrition.com.au).
- Handle-only single names (skip): basoooly999, goldminerai, BrentInventions, zalexei79, Sanujan12, histvan86 (Istvan single name).
- Younes Berehizadeh (Elyounesinho/XAUUSD_AIRoom_Git) — already in DB (Tier 63).

## Name inference patterns (new)
- **handle-gives-first + email-gives-surname:** `phillipklh` (handle) + `pkoelsche@gmail.com` → Phillip Koelsche.
- **surname-first French email:** `perrierjulien.1403@gmail.com` → Julien Perrier.
- **surname-first + initial email:** `ahmedabdulk10@gmail.com` → Abdul Ahmed (owner profile name authoritative).
- **drop-middle (Indonesian):** "Priandika Ratmadani Anugrah" → Priandika Anugrah (drop "Ratmadani").
- **drop-middle (South Asian):** "Karan Naresh Rathod" → Karan Rathod; "Nadir Ali Khan" → Nadir Khan.

## Next-run guidance (10th run)
- Window: widen to ~35 days (`created:>2026-07-20`) — Tier 69's 2-day gap was Jul 22-24 (after Aug 22 run), Jul 20-27 still partially untapped.
- Fresh terms to try: `harmonic-pattern`, `fvg`, `break-of-structure`, `market-structure`, `atr`, `parabolic-sar`, `volume-profile`, `killzone`, `session`, `myforexfunds`, `the5ers`, `apex`, `fundednext` (re-run wider), `fbs`, `icmarkets` (re-run wider), `forexcom`, `ig-markets`.
- Confirmed DEAD this tier: `nzdjpy`, `eurnzd`, `xtb`, `xm`, `stochastic` (noise).
