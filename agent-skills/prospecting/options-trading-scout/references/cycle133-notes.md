# Cycle 133 — Sep 01 2026 (cron, ~18:35–18:50 UTC)

## Summary
7 auto-inserted, 1 flagged bad (Excel2PDFCatalog false positive). 1 high-value recovery: thetagang creator Brenden Matthews already in DB from prior cycle.
Total options-scout people: 2,890 → 2,897.

## Window
- Main pass: `pushed:>2026-09-01T21:45:00Z` (after cycle 132's ~21:40 UTC run). Ran ~18:35 UTC.
- Supplementary pass: `pushed:>2026-08-25T00:00:00Z sort=stars` — surfaces established/high-star repos with real devs.

## Inserted — main pass (2)
| ID | Name | Email | Repo |
|----|------|-------|------|
| 285579392 | Scott Miller | scott@joticle.com | Joticle/Uncharted-Labs |
| 285579393 | Molina Matheust | molina.matheust@gmail.com | molinamath/option-binomial-pricing |

## Inserted — supplementary pass (5)
| ID | Name | Email | Repo |
|----|------|-------|------|
| 285579648 | Modesty Zhang | modestyz@hotmail.com | Alex2Yang97/yahoo-finance-mCP (345★) |
| 285579649 | ~~Scarcella Alex~~ | ~~scarcella.alex@gmail.com~~ | ~~alexscarcella/Excel2PDFCatalog~~ → **status='bad'** |
| 285579650 | Sam Smoot | sam@samidor.com | samidor/futures-levels (4★) |
| 285579651 | Theodore Nguyen-Cao | theophile.schmutz@telecom-sudparis.eu | SarcasticMatrix/hestonpy (2★) |
| 285579652 | Brian Kang | xpengkang@outlook.com | kain26/iron-condor-skill (1★) |

## Cleanups
- `Scarcella Alex` → status='bad' (repo `Excel2PDFCatalog` is graphic-design PDF tool; "customisation options" = design options, not financial options).

## False-positive fix
- Added `"customisation option"` and `"customisation-option"` to blacklist in `is_repo_relevant` to catch British-spelling variant of cycle 132's `"customization option"` block.

## High-value already-in-DB finds (supplementary, not re-inserted)
- Brenden Matthews <brenden@brndn.io> — creator of `thetagang` (2,715★), already in DB (id 263171961).
- Daniel Boros <dancixx@gmail.com> — `stochastic-rs` (180★), already in DB.
- `nestmotormanshow98` (Universal-Trading-Bot, 1,220★) — already in DB.
- Dw Zunnenberg, Cedric Munger, Raeid, Marwin Steiner, etc. — all pre-existing.

## Saturation
Of 55 supplementary candidates, 19 were email-fresh; 14 failed name/repo filters; 5 inserted (4 clean + 1 bad-flagged).
Main pass: 25 raw → 14 fresh → 2 inserted.
Fresh-window yield remains ~2-7 net-new per cycle; `pushed:`-filter is still the only source of net-new candidates.

## Verification
- 7 people rows with `source='options-scout'` and IDs `[285579392, 285579393, 285579648, 285579649, 285579650, 285579651, 285579652]`
- All 7 have `primary_email IS NOT NULL`
- All 7 have `tags @> ARRAY['options_trading']`
- All 7 have `created_date IS NOT NULL`
- 7 matching rows in `people.emails` with `source='options-scout'`
- `verify_drain_functions.py`: all 34 checks PASS

## Sources status
- Reddit: ❌ BLOCKED (403)
- Twitter: ❌ BLOCKED (network)
- YouTube: ❌ BLOCKED (API invalid)
- GitHub: ✅ PRIMARY (shallow clone + profile name recovery + supplementary sort=stars)
