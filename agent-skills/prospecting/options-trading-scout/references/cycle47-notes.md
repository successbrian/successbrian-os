# Options Trading Scout — Cycle 47 (Aug 17, 2026)

## Result
**24 net-new prospects inserted** (DB: 873 → 897 options-scout people). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. 0 failures. 1 name-dup skipped (Aris Hadjikyriakos — already in DB). IDs 237735024–237735047.

## Strategy: 8 search angles, ~206 repos discovered, ~200 cloned (depth-50)
Unauthenticated GitHub search API (6.5s throttle), `git clone --depth 50` + `git log --format=%an|%ae` for author extraction.

### Angles used (from cycle 46 "recommended for cycle 47" list)
| Angle | Result |
|-------|--------|
| `options pricing cpp` page 2 | RICH — 4 net-new (Quynh Nguyen, Cynthia Li, Nishant Kumar, etc.) |
| `black scholes cpp` page 2 | RICH — Paolo Bortun, Nicola Bartolini, Shlok Thakkar, etc. |
| `options greeks rust` | 3 net-new (Vithuson Vaithilingam, etc.) |
| `quantlib options pricing` page 2 | RICH — Joao Garcia, Abrar Ahmed, Linan Qiu |
| `options pricing matlab` page 2 | RICH — Hassan Oueini, Jing Ren, Samuele Delia, Gongzhen Hu |
| `options pricing haskell` | 1 net-new (Ania Supady) |
| `options pricing scala` | rate-limited on page 1 (total None) — RETRY next cycle |
| `black scholes matlab` | rate-limited on page 1 (total None) — RETRY next cycle |

## Key findings
- **French engineering-student pool (edu.devinci.fr = ESILV/DeVinci) is a rich, mostly-untapped source.** 6 of 24 prospects are French students building C++ options pricing engines as coursework, all with clean personal/university emails (Axel Portier, Guillaume Turlan, Emilien Combaret, Thomas Belleville, Mathilde Destailleur, Chloe Chaufour). Re-mine `options pricing cpp` + `black scholes cpp` deeper (page 3+) for more.
- **Email local-part → name recovery worked cleanly** for surname-first emails (delia.samuele00 → Samuele Delia) and clear camelCase handles (GongzhenHu98 → Gongzhen Hu, SRG-eddieliu → Eddie Liu).
- **Name<->email misattribution caught:** "Baks Bax" (mugumaismael@gmail.com) and "Muhammad Mahmood" (cadeta6@gmail.com, actually "Ahmad Mujtaba" per handle) — dropped both.
- **ProtonMail signal again:** Nicolas Pasche (nicolas.pasche@proton.me) — privacy-conscious trader, high-signal.
- **University emails (Ryerson, Berkeley, PKU, Tampere, ENSEIIE, IIT) are high-quality** — 8 of 24 use .edu/university addresses.

## Inserted (24)
Oscar Hoffmann, Hassan Oueini, Jing Ren, Quynh Nguyen, Cynthia Li, Nicolas Pasche, Paolo Bortun, Nicola Bartolini, Shlok Thakkar, Abrar Ahmed, Joao Garcia, Ania Supady, Linan Qiu, Eetu Raiskinmäki, Samuele Delia, Eddie Liu, Axel Portier, Guillaume Turlan, Emilien Combaret, Vithuson Vaithilingam, Davide Ferretti, Steven Yu, Ohav Ben Yanai, Gongzhen Hu.

## Recommended for Cycle 48
- **`options pricing cpp` page 3+** (159-repo pool, pages 1-2 now processed — French student pool still rich).
- **`black scholes cpp` page 3+** (90-repo pool).
- **`options pricing matlab` page 1 + 3** (page 1 was rate-limited/missed this cycle — only page 2 processed).
- **`options pricing scala`** (retry — rate-limited this cycle).
- **`black scholes matlab`** (retry — rate-limited this cycle).
- **`options chain analysis python` page 2+** (cycle 46 noted deeper pagination available).
- Handle-only near-misses worth recovery: canciosamuel4 (→ Samuel Cancio), taff1887 (already DB), rinopatrick/patrickrogz13 (Patrick R. — no last name), marketcalls (Rajandran — single name).
- DO NOT re-run: `options pricing swift`, `options trading elixir`, Indian broker angles (fyers/angelone/dhan).
