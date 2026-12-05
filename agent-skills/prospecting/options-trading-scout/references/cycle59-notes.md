# Cycle 59 (Aug 21, 2026) — Exotic-Derivatives Frontier

**Result: 38 net-new** (DB 1077 → 1115 people, 1054 → 1092 emails). Best single-cycle yield since the early Streamlit days.

## Search Angles (15, all fired)
barrier options pricing python · binomial tree options python · heston monte carlo python · finite difference options pricing · asian options pricing python · lookback options pricing · swaption pricing python · exotic options pricing python · crank nicolson options · options pricing cpp · options pricing rust · nifty options trading python · polygon.io options python · robinhood options trading python · black scholes pde python

## Pipeline Metrics
- 283 unique repos returned → all cloned (depth 50)
- 434 raw author|email pairs → 354 unique emails
- 147 valid (name+email) → 118 after hostname/corp filtering → 39 net-new after email IN() dedup
- 1 name-collision (Boopesh Mohanraj — already in DB under a different email; caught by `WHERE source='options-scout'` name dedup)
- **38 inserted**, 38 emails landed (verified via count in id range)

## Key Finding: Academic Exotic-Derivatives Repos = New Richest Pool
The swaption / lookback / asian / barrier / exotic / crank-nicolson / finite-difference / heston-monte-carlo thesis repos are the fresh frontier. European and Indian university students writing pricing engines for exotic instruments publish clean personal git configs (real gmail/outlook/university emails). Hit rate far higher than the saturated Python/Streamlit/Greeks/curated-list angles.

## New Filter Rules (apply every cycle)
**Drop machine-hostname emails** (git configs often use a laptop hostname, not a real address):
- `.fritz.box`, `.local`, `.lan`, `.home`, `.box`
- `mynetworksettings.com`, `privaterelay.appleid.com`
- `attlocal.net` (AT&T home router hostname)
- `mac.cablenet.com.cy` (MacBook on a Cyprus ISP)
- any `macbookpro.` / `mbp` / `pop-os.lan` pattern

**Drop corp/role-account domains** (employee emails ≠ prospect, they're someone's day job):
`saint-gobain.com`, `easymile.com`, `axisalternatives.com`, `cosmonic.com`, `regit.io`, `alea.tech`, `cwdin.com`, `taunais.com`, `pssolanki.com`

**Drop garbage recovered names**: `bfl`, `norminator`, `cool`, `airatik`, `pss`, `mm`, `rss`, `vts`, `jc`, `xe`, `pyrv`, `fh`, `stagiaire`, `munich`, `yip` (as first OR last token).

## Name-Reversal Pitfall (NEW)
Many European git authors configure `Lastname Firstname`. Detect via email local-part order:
- `gosselin.emeline@` → git name "Gosselin Emeline" → correct = **Emeline Gosselin**
- `orsino.mirco@` → **Mirco Orsino**
- `baruzzi.leonardo@` → **Leonardo Baruzzi**
- `guidet.tony@` → **Tony Guidet**

Swap to first-last before insert. Case-fix ALL-CAPS authors (`RAMZI JEBALI` → Ramzi Jebali).

## Angles Now Drained (skip next cycle)
`options pricing cpp` and `options pricing rust` — top results mostly already-mined authors (Daniel Boros/rust-dd, tfrmma/Taha MM, day01/quant-opts, joaquinbejar, akumidv). Polygon/robinhood/nifty angles returned mostly known authors (Pankaj Solanki, Or Yarimi, James Ford, Anthony Keating, Joel Tega, Uribes Kai).

## Recommended for Cycle 60
- Deeper pagination on `barrier options pricing python`, `asian options pricing python`, `swaption pricing python`, `exotic options pricing python`, `crank nicolson options` (these are academic thesis pools — deep pages still fresh)
- New angles: `interest rate derivatives python` (already 1 yield: Daksh Kumar), `hull white model python`, `sabr model python`, `variance swap pricing python` (2 yields this cycle), `local volatility dupire python` (1 yield), `stochastic volatility heston calibration` (p2+)
- Continue dropping the machine-hostname + corp-domain filters (saved ~29 garbage rows this cycle).
