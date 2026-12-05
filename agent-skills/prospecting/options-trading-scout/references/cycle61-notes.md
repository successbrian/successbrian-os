# Cycle 61 (Aug 21, 2026) — Short-Rate / LMM / Rough-Vol Frontier

**Result: 12 net-new inserted** (DB people 1127 → 1139, emails 1103 → 1115). 11 more net-new reserves left un-inserted (cap) — drain next cycle from `/tmp/cycle61_netnew_reserves.json`.

## Search Angles (11, all fired)
lmm libor market model python · black karasinski model python · heston nandi model python · rough volatility python · short rate model python · cev model python · interest rate swaption pricing cpp · (p2) hull white / sabr / interest rate derivatives / local volatility dupire

## Pipeline Metrics
- 52 unique repos (11 angles) → all cloned (--filter=blob:none --no-checkout, zero errors)
- 80 unique author|email pairs → 29 curated candidates → 6 already-in-DB (email dedup) → 12 inserted, 11 cap-skipped

## Inserted (cycle 61)
| Name | Email | Repo | ID |
|------|-------|------|----|
| Aarush Angrish | aarush.angrish@gmail.com | AarushSharma12/stochastic-short-rates | 245600462 |
| Billie Yu | billieyu2002@gmail.com | BILLIE2002fisher/Hull-White-One-Factor-Model | 245600463 |
| Bramha Navale | bramhanavale@gmail.com | BramhaNavale/bond_interest_rate_project | 245600464 |
| Carlo Cardon | carlofelicecardon@gmail.com | CarloFeliceCardon/vasicek-interest-rate-model | 245600465 |
| Tathagat Manasvi | tathagat_m1@ce.iitr.ac.in | Manasvi008/CIR-Financial-model | 245600466 |
| Massimiliano Biggio | massimiliano.biggio1605@gmail.com | Maxito1605/Hybrid-Model-Option-Pricing | 245600467 |
| Michael Lumor | michaellumor12@gmail.com | Michaellumor/roughvollab | 245600468 |
| Hossein Eskandari | hossein.eskandari.kh@gmail.com | rates/vol repo | 245600469 |
| Oscar Bolletta | bollettaoscar@gmail.com | Oscarre999/thematic-risk-premium-estimation | 245600470 |
| Anand Chaturvedi | confirminginstances@gmail.com | anandchaturvedi1/short-rate-toolkit | 245600471 |
| Jae Woong Choi | jchoi224@gmu.edu | choiverse/quant-portfolio | 245600472 |
| Dan Allouche | dan.allouche@icloud.com | dan-allouche-qf/tranche-pricing-paris | 245600473 |

## Already-in-DB (email dedup caught, do NOT re-add)
Cormac Cinnsealach (cormacpjk00), Cormac Kinsella (mastercormackinsella), Gouru Jeevan Reddy (gourujeevan), Felipe Cardozo (focardo@emory.edu), Saulo Duttra (sauloduttra), Martino Arena (martino.arena) — all from pysabr / deep-quant / prior-cycle cross-pollination.

## Key Findings
- **`short rate model python` (30 repos) was the richest single angle this cycle** — one-factor Vasicek/CIR/Hull-White/B-D-T student repos with clean personal+university emails. Only p1 mined; p2+ likely still fresh.
- **`rough volatility python` (11 repos) productive** — rough Bergomi / rough Heston labs (Michael Lumor, Elisa Battista, Leandre Iskin).
- **`lmm libor market model`** thin (2 repos: sauloduttra/lmm-lab, wchang28/py-lmm) — but both real. `black karasinski` (1), `cev model` (3), `heston nandi` (2) all thin.
- **pysabr (★623, ynouri) contributors mostly already in DB** — Yacine Nouri / Vladimir Tsepelev / Martino Arena all previously mined. Only residual value.
- **False-positive trap: the token "rate"** matches `Heart-Rate-PPO-Prediction` (health ML), `Osmanlica_turkce_ceviri` (Turkish NLP translation), `Spatial-hedonics-crime` (urban econ). Filter these by repo name/topic before treating authors as quant prospects. Also `sales-horizon` (mr-adonis-jimenez) is sales forecasting, not finance — but Adonis Jimenez's other work is quant-adjacent, low priority.

## Filter Updates for Cycle 62
- ADD `cerberus.com` to corp-domain BLOCKED_DOMAINS (Wen Chang, py-lmm author — Cerberus Capital Management employee).
- Reject `.home` hostname (Hélion Le Nagard `hlenagard@helions-air.home` — machine hostname).
- Watch reversed-name email local-parts: `bollettaoscar` → Oscar Bolletta; `iskinleandre` → Leandre Iskin.

## Reserves (drain next cycle, zero clone cost)
11 net-new in `/tmp/cycle61_netnew_reserves.json`: Elisa Battista, Miquel Munoz, Ionut Nodis, Jotham Teo (SMU MQF), Leandre Iskin, Adonis Jimenez, Paul Rivaud (ENPC), Sajid Ahmed, Benedikt Grimus, Vladimir Tsepelev, Yacine Nouri.

## Recommended for Cycle 62
- Deeper pagination: `short rate model python` p2+, `rough volatility python` p2, `sabr model python` p3.
- New angles: `vasicek model python`, `cox ingersoll ross python`, `heston nandi model` p2, `rbergomi python`, `fractional brownian motion option pricing`, `libor market model cpp`, `swaption pricing cpp`, `variance gamma model python`.
- Drain the 11 reserves first (before any fresh search).
