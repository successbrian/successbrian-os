# Options Trading Scout — Cycle 41 (Aug 14, 2026)

## Result
12 net-new prospects inserted (DB: 704 → 716 options-scout people; 673 → 685 emails). IDs 236945685–236945697. All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated.

## Strategy: Java frontier page 2 + untried Java-adjacent angles (cycle 40 recommendations)

Search angles run: `options pricing java` page 2 (124 total), `options trading java` (35), `black scholes java` (31), `quantlib java` (8), `options trading android` (14). `option pricing jvm` (0) and `options pricing groovy` (0) returned zero repos — dead.

## Prospects Added (12)

| Name | Repo | Email | DB ID |
|------|------|-------|-------|
| Ryan Antkowiak | antkowiak/jOptionsHouseAPI | antkowiak@gmail.com | 236945685 |
| Michael Hatmaker | mdhatmaker/OptionsCity | mhatmaker@gmail.com | 236945686 |
| Karl-Gustav Kallasmaa | KGKallasmaa/S_P500_trading_options | karl.gustav1789@gmail.com | 236945688 |
| Waldemar Meier | waldemarmeier/crr_benchmark | waldemar_meier@yahoo.de | 236945689 |
| Tony Marsalla | tmarsoon/Ticket-Trading-system | marsalla@seas.upenn.edu | 236945690 |
| Aidan Delfuoco | aidannnd/options-backtester | ccaidand@gmail.com | 236945691 |
| Conrad Addo | ventureit/Black-Scholes-Java | conrad.addo@gmail.com | 236945692 |
| Sam Richards | sjrrkb/Java-app-using-Black-Scholes-to-model-Euro-calls-and-puts | sjrrkb@mail.missouri.edu | 236945693 |
| Jacek Spolnik | spolnik/QuantJLib | jacek.spolnik@gmail.com | 236945694 |
| Bojan Nikolic | bnalgo/QuantLibJavaNotebooks | bnalgorithms@bnikolic.co.uk | 236945695 |
| Mike Meyer | mikemey01/Markets | mikemey01@gmail.com | 236945696 |
| Fahad Sarwar | fahad-workspace/alpha-consensus | fahad.sagittarius@gmail.com | 236945697 |

## Dupes found (name→email mismatch across team repos)
Team repos `NexTrade-Broker-Platform/order-service` and `CIInc/robinhood-options-mobile` surfaced 7 people ALREADY in DB from prior cycles (now via different repos/emails): Marcus Hightower, Macra Alexandru, Daniel Tordai, Darius Pop (cycle 19/20), Aymeric Grassart, Tom Thavee (cycle 24), Jeya Krishna Kumar (cycle 19). Email dedup caught all 7 — the `NexTrade-Broker-Platform` team (Alexandru/Tordai/Pop) and `CIInc` (Grassart/Thavee) contributors were already mined in earlier rounds. Do NOT re-clone these two repos.

## Skipped (garbage / unrecoverable)
- Broken git configs: bret_blackford (email in name field, `bret_blackford@yahoo.com@fcb...`), "william haltom" (no @), Hans-Jurgen Greiner (`grein46087icloud.com` missing @).
- Single-name/handle (no clean first+last): Rehan, Blazej, Paul (paulhaeussler — but gmx.de recoverable as "Paul Haeussler", weak), enzoag, GurdLid, greyog, Daviddep (David Depestre, flagged cycle 40), ng-c-Nathan, ChrisC115 (throwaway `notebooklm2000`), tomtt0057, ADMusab12.
- Corporate: Hunter Stern (autodesk.com / fundingcircle.com) — vonrosen/Quantlib-SWIG-Java.
- Apple relay: none this cycle.

## Operational Notes
- **`options pricing java` page 2 noise ratio is HIGH (~60%+).** The sort=stars desc on page 2 drops to 0★ repos dominated by student homework (pizza bill generators, restaurant menus, car configs). Must filter hard by description keywords (option/black-scholes/binomial/monte-carlo/greeks/vol/strike) BEFORE cloning. ~65 genuine repos identified out of ~160 returned.
- **QuantLib Java sub-ecosystem is a fresh vein.** `quantlib java` (8 repos) yielded 3 clean (Spolnik, Cooperman, Nikolic). QuantLib Java ports attract serious quant devs. Mine `quantlib java` deeper and `quantlib cpp`/`quantlib python` wrappers.
- **`options trading android` (14) yielded 2 clean** (Mike Meyer ★7, rashmi-crypto). Android options apps = retail traders building personal tools.
- **Unrecoverable-handle ratio climbing** — many 0★ repos have handle-only git configs (`lukemccabe0`, `enesgjana`, `aaronlegg1`, `GurdLid`, `topnotchtrash`, `rashmi-crypto`). Email local-part recovery still salvages some (lukemccabe0797→Luke McCabe, enesgjana→Enes Gjana, leggal→Aaron Legg). Only insert when both names are confidently recoverable.
- **Team repos are now dup-mines** — NexTrade-Broker-Platform and CIInc contributors were already captured in cycles 19-24. Prefer single-author personal repos for net-new yield.

## Recommended for Cycle 42
- `options pricing java` page 3+ (124 total; page 1 mined cycle 40, page 2 mined this cycle — ~30-40 genuine remain page 3+).
- `options trading java` page 2 (35 total; only top ~15 mined this cycle).
- `black scholes java` page 2 (31 total; ~15 mined this cycle).
- `quantlib java` deeper + `quantlib cpp` / `quantlib python` wrappers (fresh vein).
- `options trading android` re-check (14 total, page 1 mined).
- Untried: `options pricing spring boot`, `options trading scala`, `black scholes kotlin`, `deribit java client`, `option pricing rust` page 2.
- DO NOT re-run: the ~65 repos mined this cycle, NexTrade-Broker-Platform/*, CIInc/*, awesome-quant, alpaca-py, Indian brokers, streamlit/greeks Python, QuantConnect/Lean.
