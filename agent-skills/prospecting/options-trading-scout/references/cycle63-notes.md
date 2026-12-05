# Cycle 63 (Aug 21, 2026) — Cycle-62 Recommended Angles

**Result: 20 clean net-new** (DB 1173 → 1193). 45 clean reserves saved to `/tmp/cycle63_netnew_reserves.json`.

## What ran
10 angles from cycle-62 recs: `vasicek model`, `hull white model`, `garch option pricing`, `sofr derivatives`, `cds pricing python`, `credit valuation adjustment`, `xva pricing`, `heston nandi model`, `cox ingersoll ross model`, `option pricing julia`.

219 unique repos → 198 author|email pairs → 186 unique → 141 email-fresh → curated 68 → 20 inserted + 45 reserves.

## Yield by angle
- **`vasicek model` / `hull white model` / `garch option pricing` / `cva` / `xva` / `cds`** — all productive. Non-python and credit/rates derivative frontier still the richest (consistent with cycle 62).
- **`heston nandi model`** — only 8 repos, top 3 already mined (JakobTroger, MTBcd/HestonNandiModel, Leopold-Kaiser). SATURATED.
- **`option pricing julia`** — 18 repos, few clean (Documenter.jl/CompatHelper bots pollute; jherekhealy/CharFuncPricing.jl is a real target but bot-heavy). Marginal.

## New findings / filter additions
- **IIT Roorkee student pool** (`@iitr.ac.in`, `@ee.iitr.ac.in`, `@ph.iitr.ac.in`, `@ce.iitr.ac.in`, `@me.iitr.ac.in`, `@hs.iitr.ac.in`, `@cs.iitr.ac.in`) — the `Stochastic-Interest-Rate-Modelling-and-Prediction` class project yielded ~20 real student contributors (CIR/vasicek/yield-curve). Each has a personal gmail OR an institutional email with a full name in the local-part (e.g. `shreya_g@ce.iitr.ac.in` → "Shreya Gupta"). Rich but shallow (one project, many forks). Emails with only an initial surname (`vishakha_s@`, `swaraj_dp@`, `pulkit_g@`, `arya_s@`, `manit_b@`) must be SKIPPED — no surname recoverable.
- **`@edhec.com`** domain surfaced (Samuel Bokobza — EDHEC Business School). Valid personal-style email.
- **Bot/agent authors to keep blocking:** `QCA Agent` (@limex.com), `Claude` (@anthropic.com), `Documenter.jl`, `CompatHelper Julia` (@julialang.org), `Examinator`. Also `dev@example.com` / `connork@example.com` / `your-email@example.com` / `mehul@mac.lan` placeholders — add `example.com` + `.lan`/`.local` to DOMAIN_BLOCK.
- **`cran/*` repos** (R packages) expose maintainer names but often role emails (`cran@dimview.org`). Prefer the maintainer's personal email when both appear (e.g. Dmitriy Mayorov: `dm@dimview.org` over `cran@dimview.org`).

## Inserted (20)
Josmar Mazucheli, Bourhan Kayal, Kshitij Soni, Avdhoot Golekar, Aryan Sinha, Chirag Khandelwal, Edward Bauduin, Rachit Agarwal, Manuel Griseri, Bohdan Bilokon, Desmond Leitz, Devin Mohr, Gibran Ojeda, Yanis Blanco, Vishal Kandavel, Samuel Bokobza, Emanuele Imperiali, Shaurya Chopra, Vaibhav Sonowal, Manoj Katravath.

## Recommended for Cycle 64
- **Drain `/tmp/cycle63_netnew_reserves.json` first** (45 clean, zero clone cost) — includes Biplav Thapa, Pranav Taneja, Alex Dean, Amaury Roubertou, Chethan K Murthy, Alexander Tsoskounoglou, Antoine Woirgard, Philip Yam, Taras Kryvyy, Dan Otto, Kumar Rupesh, Matias Selaive, Saeed Hajizadeh, Omar Tabbara, Frikkie Strydom, Ilias Hamda, Aymen Ait Hamouda, Miko Devedzic, Konstantin Eder, Matthias Groncki, Kentaro Hoshisashi, Ian Buckley, Alaa Bouattour, Dmitri Goloubentsev, Nicolai Riiber, Lakshmi Krishnamurthy, Akram Rafati, Shayan Davoodi, Sigbjorn Fjelland, Mateusz Dadej + IIT-R student pool.
- New angles: `hull white` deeper pages, `vasicek` p2+, `cds`/`xva`/`cva` deeper, `swaption` (non-cpp), `exotic option pricing` (fresh), `local volatility` / `dupire`.
- Dead/saturated: `heston nandi model` (8 repos, mined), `option pricing julia` (bot-heavy).
