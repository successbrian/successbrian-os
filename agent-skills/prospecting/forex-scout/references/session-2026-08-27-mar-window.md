# Forex Scout Session: 2026-08-27 (MAR-2026 window + today re-check)

## Result
**30 net-new prospects** (IDs 269961936–269961965), 4 email dupes caught (Neo Malesa, Divyanshu Vasava, Tajay Whittaker, Nadir Ali Khan — all sibling-inserted). **🔑 MAR 2026 window mined** via `created:2026-03-01..2026-03-31` — the "next untapped" flagged by Tier 88. Best yield in many cycles.

## Method
Bare-term search on MAR window (`forex/mt5/xauusd/scalper/mql5/metatrader/smc/xau`) + a quick today-only re-check (`forex/mt5/xauusd created:>2026-08-26`). The MAR `forex` and `mt5` searches hit the search-bucket rate limit on first attempt (parse error on empty response) but recovered on subsequent terms; they can be re-run later since MAR is a static window.

Cloned 74 repos (depth 1, fallback depth 5 for 20 misses that yielded nothing) → ~55 personal emails → filtered to 34 clean first+last+email → 30 net-new after email-dedup (~55% clone→prospect, ~88% clean→net-new).

## Productive MAR terms
- `xauusd` (30 repos) — richest vein: institutional XAUUSD bots, HMM+XGBoost, DRL, LSTM
- `mql5` (30) — dense individual EAs (SMC engines, prop-firm guardians, LSP servers)
- `metatrader` (30) — go-mt5, bridge/connector devs, journal/analytics
- `scalper` (30) — gold scalpers, micro-scalpers, EA scalpers
- `smc` (~30 but ~70% noise: Apple SMC system monitors, macOS fan ctrl, exam prep, contracting)
- `xau` (30) — mixed, some XAU/USD thesis/bot repos

## Name patterns (MAR window)
- Spanish compound given: "Luis Felipe Fuentes Tapias" + `lfelipefuentes96@` → Luis Felipe Fuentes
- Filipino suffix: "Roger II Gatuslao" + `work.rogeriigatuslao@` → Roger Gatuslao (drop "II")
- Polish surname-first email: `szymanski.pawel.100@` → Pawel Szymanski (reversed)
- Vietnamese surname-first email: `caodinhsonbk202@` → Dinh Son Cao (Cao=surname, "bk"=Bach Khoa Univ)
- South African Xhosa: `nzuzozuzakhe79@` → Nzuzo Zuzakhe
- Armenian: "DavitGadyan" + `davidgadyan92@` → David Gadyan
- Academic emails kept: `hichamelkebdani@ump.ac.ma` (Morocco), `mmehdi.bscs24seecs@seecs.edu.pk` (NUST Pakistan)

## Skipped (name/email mismatch or no name)
- mahmoud20138 (git "Mahmoud Chen" vs `mahmoud.abdou2002@` MISMATCH)
- kimookpong (git "Hakim Mudor" vs `kimookpong@` MISMATCH)
- Christophe210 (git "Nshimiyimana Christophe" vs `ragonartsofficial@` brand email)
- P1Piyush (`2022435623.anubhav@` single name Anubhav, no surname)
- Franklin6840 (`backslide4@` handle), SmurfEow (`tiramisu026@`), GibsonWaheire (`pwriter455@`), Joel-Arpith (`vnta0m3n@`), Stepheeeen (`Stephenon56@` ambiguous), StuartJamesH (`Stuart@DESKTOP-QOE0FRM` hostname), szgogol1 (`cursoragent@cursor.com` AI agent), bqqz225 (`bqqz225@`), Huitziuit (`e.huitzilopochtli@` no first name), JSON-FX (`json.alanano@` ambiguous), gilbertandruby (`gilbertandruby@` brand), greatexploits (`greatexploits2025@` brand), Mickael-Creator (`ls.mickael@` no surname), ykclassic (git "TechSolute" brand + `pharshiesammy@`)

## Next untapped
**FEB 2026 and earlier** via `created:2026-02-01..2026-02-28` (and Jan 2026 + 2025 tails). MAR/Apr/May/Jun/Jul 2026 are now all mined.
