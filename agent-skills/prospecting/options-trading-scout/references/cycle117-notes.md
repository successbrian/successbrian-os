# Cycle 117 — Aug 31 2026 (cron)

## Summary
- **Inserted:** 13 raw, 5 flagged `status='bad'` post-insert → **8 kept (5 clean + 3 handle-email)**
- **DB count:** 2,726 → 2,734 (then 5 flagged bad; net +8)
- **Method:** `pushed:>2026-08-24` filter across 10 search angles → 202 repos, 195 unharvested.
  Deep-cloned 135 repos in 3 batches (60/75/60). Search quota stayed healthy (10/10).

## Kept prospects (8)
| Name | Email | Repo | Confidence |
|------|-------|------|-----------|
| Ryan Esajas | ryanesajas33@gmail.com | ryane33/quant-intelligence-engine | high |
| Matthew Charles Busel | mattbusel@gmail.com | hsamiozdemir-hue/rot-signals-api | high |
| Mihir Mathur | mihir04mathur@gmail.com | Mihir04Mathur/volsurface | high |
| Pratha Jain | pratha0230jd@gmail.com | PrathaJain02/Delta-Hedging...Term-Paper | high |
| Mohammad Wasim Shekh | wasimsheikh383@gmail.com | Mohammad-Shekh007/Bayesian-Volatility-Monte-Carlo | high |
| Louis Dallas | zhuhroscar@gmail.com | zhuhroscar-tech/ItoCanvas | low (handle email) |
| Sichao Jing | jessswift1313@gmail.com | jessswift1313-prog/Monte-Carlo-Option-Pricing | low (handle email) |
| Samarth Uday | tedyysam@gmail.com | Samarthuday/monte-carlo-options | low (handle email) |

## Bad rows flagged (5) — new filter patterns added
| Name | Email | Why bad |
|------|-------|---------|
| Azure Unshadenn | ranger32slayer@gmail.com | pseudonym handle name, no real identity |
| Vishal Tiwari | vishal.tiwari@altermedrcm.pvt | bogus `.pvt` TLD (undeliverable) |
| cameron smith | cameronjsmith23@gmail.com.com | double-TLD typo (dup of existing Cameron Smith @ gmail.com) |
| Kevin Beach | kevin.beach@macnica.com | corporate semiconductor + non-options repo (RDFW_UVC3 video codec) |
| ringos release | security@lolaf.org | org/bot release account, `security@` local-part |

## Filters added to drain_netnew_reserves.py
- `BLOCKED_DOMAINS`: `macnica.com`, `altermedrcm.pvt`
- `BLOCKED_LOCALPARTS`: `security`, `release`, `automated`, `ci`, `build`
- `is_valid_email`: repeated-TLD regex `\.(com|org|net|edu|io|co|dev)\.(com|org|net|edu|io|co|dev)$`
  (catches `gmail.com.com` typos)
- All 3 patches verified: py_compile clean + 6-case regression assert pass.

## Note
Pool remains heavily exhausted — 195 "unharvested" repos by name, but only ~13 net-new
emails across 135 clones (most contributors already in DB). `pushed:` filter is still the
sole yield angle. Ryan/Mihir/Pratha auto-enriched within minutes of insert (enrichment
pipeline healthy). Next cycle: advance `pushed:` window forward (e.g. `>2026-08-30`) to
catch repos pushed after this run, or accept diminishing returns until a new source opens.
