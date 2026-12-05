# Cycle 62 (Aug 21, 2026) — Rates/Vol Frontier p2 + Drain

**Result: 25 clean net-new** (11 cycle-61 reserves drained + 14 fresh-search). DB people 1139 → 1173 (34 rows added, 9 false-positives invalidated in-place).

## What ran
1. **Drained 11 cycle-61 reserves** (zero clone cost, `/tmp/cycle61_netnew_reserves.json`): Elisa Battista, Miquel Munoz, Ionut Nodis, Jotham Teo, Leandre Iskin, Adonis Jimenez, Paul Rivaud, Sajid Ahmed, Benedikt Grimus, Vladimir Tsepelev, Yacine Nouri. All clean.
2. **Fresh search (11 angles, 118 repos, 141 author|email pairs):** short-rate p2, rough-vol p2, sabr p3, vasicek, cox-ingersoll-ross, heston-nandi p2, rbergomi (0), fbm option pricing, libor-market-model cpp (0), swaption cpp (0), variance-gamma. `rbergomi` / `libor market model cpp` / `swaption pricing cpp` all DEAD (0 repos).

## Inserted (fresh + clean reserves, 25 total)
Fresh (3 kept): Domenico Picone (Ho-Lee calibration), Robin Denis (dynamic hedging), Srijan Anand (SABR, IITK).
Clean reserves (11): Salvatore Ippolito (CDO tranche), John Slye (risk platform), Ansh Sarraf (yield curve), Krishna Bhagat (SOFR), Carlo Bonazza (credit risk), Jakob Troger (GARCH option pricing), Mael Boccardi (Heston-Nandi), Leopold Kaiser (options+arbitrage), Tiago Flora (fBM pricers), Luca Pelizzari (optimal stopping, WIAS Berlin), Yang Ye (SABR functions).

## Invalidate (9 false-positives/dups caught & fixed this cycle)
- `Carlo Felice` (carlo.cardon@edu.unifi.it) → **DUP of cycle-61 "Carlo Cardon"** (same repo, second git email). Name-recovery took first+middle of "Carlo Felice Cardon".
- `Aarush Sharma` (as2027@uw.edu) → **DUP of cycle-61 "Aarush Angrish"** (same repo AarushSharma12/stochastic-short-rates, second email).
- `Milad Samani` Heart-Rate-PPO-Prediction → **health-ML false positive** ("rate" token).
- `Ka Netizen` maintenance-for-sabroe-151 → **Sabroe compressor** (false "sabr").
- `Lynn Achamo` sabre-fencing-model → **fencing sport** (false "sabr").
- `Abdelmalek Rhayoute` abdelmalek@github.com → **GitHub employee email** (corp).
- `Kryu Co` / `Willis Yorick` / `Jordan Taylor` → garbage name recoveries / vague repo.

## New Filter Rules (apply every cycle)
- **Add repo-name false-positive tokens to a blocklist:** `heart-rate`, `heart rate`, `sabroe`, `sabre`, `fencing`. The "rate"/"sabr" search tokens collide with health-ML / compressor / fencing repos. Check repo full_name before treating authors as quant prospects.
- **Reject `@github.com` emails** (GitHub staff, not prospects).
- **Reject IP-literal email domains** (`user@192.168.x.x` — laptop hostname as email).
- **Title-case all-lowercase multi-token names** (not just ALL-CAPS): "domenico picone" → "Domenico Picone", "ansh sarraf" → "Ansh Sarraf".
- **3-token names: use email local-part to pick surname.** "Carlo Felice Cardon" + `carlo.cardon@` → first=Carlo, last=Cardon (NOT "Carlo Felice"). The email local-part's last dot-segment is authoritative for the surname.
- **Cross-email duplicate risk:** same person commits with 2+ emails (gmail + university). Email dedup misses these. When a repo was already mined in a prior cycle, skip re-clone OR check the repo's known authors. `CarloFeliceCardon/vasicek-interest-rate-model` and `AarushSharma12/stochastic-short-rates` are already mined.

## Recommended for Cycle 63
- Drain `/tmp/cycle62_netnew_reserves.json` (14 un-inserted, but ~3 are garbage — skip Kryu Co / Willis Yorick / Jordan Taylor / Tommaso Resta / Yang Ye credmark / Alexandros Sergiou).
- New angles: `heston nandi model` deeper, `vasicek model` (non-python), `hull white` deeper pages, `garch option pricing python`, `sofr derivatives`, `cds pricing python`, `credit valuation adjustment python`, `xva python`.
- Angles confirmed DEAD: `rbergomi python`, `libor market model cpp`, `swaption pricing cpp`.
