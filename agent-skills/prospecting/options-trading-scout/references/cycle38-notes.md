# Options Trading Scout — Cycle 38 (Aug 14, 2026)

## Result
18 net-new prospects inserted (DB: 649 → 667 options-scout people; 618 → 636 emails). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 236824719–236824736.

## Strategy: C++ / Matlab / Rust non-Python angles (cycle 37 recommendations validated)
Followed cycle 37's recommendations verbatim. `options pricing cpp` (158 repos) and `options pricing matlab` (99 repos) remain the deepest untapped pools. 4 dup caught by cross-source dedup before insert (Aris Hadjikyriakos — name dup; Harry Ho, Lisandro Navarra, Ilyos Umurzakov — email dup from prior cycles).

### Search angles (cycle 38)
| Angle | total_count | Yield |
|-------|-------------|-------|
| `options pricing cpp` | 158 | 8 new |
| `options pricing matlab` | 99 | 5 new |
| `option pricing rust` | 62 | 2 new |
| `black scholes rust` | 45 | 1 new |
| `implied vol rust` | 4 | 0 new |
| `options trading c++` | 72 | 2 new |
| `delta hedging options python` | 69 | 0 new |
| `covered call options python` | 10 | 1 new (Lisandro Navarra — already in DB) |
| `wheel strategy options python` | 11 | 0 new (all known) |
| `options trading created:>2026-08-13` | 1 | 1 new (Catherine Wang) |

## Prospects Added (18)

| Name | Repo | Email | DB ID |
|------|------|-------|-------|
| Nylah Bardell | nylahnylah/black-scholes-monte-carlo | nylah.bardell1@gmail.com | 236824719 |
| Patrik Liba | libapatrik/Cpp-Option-Pricing | patoli225@gmail.com | 236824720 |
| Elias Roubache | eliasroub/option-pricing-cpp | roubache.elias@gmail.com | 236824721 |
| Gaurang Khurana | gkhurana21/quantcore | gaurangk.khurana@gmail.com | 236824722 |
| Aster Seker | LimiNode/optionx_cpp | git.electroyar@gmail.com | 236824723 |
| Ian Figueroa | ianfigueroa/options-risk-engine | ianfigueroa12345@gmail.com | 236824724 |
| Vivek Varma | vivek-varma/opticore | nvkvarma11@gmail.com | 236824725 |
| Federico Agostinelli | federicoagostinelli/American-FX-Options-Stochastic-IR | federico.agostinelli@mail.polimi.it | 236824726 |
| Marco Gretter | marcogretter/Vanilla-Barrier_Options_Pricing-Greeks-Convergence | grettermarco23@gmail.com | 236824727 |
| Giovanni Pascucci | Giovanni-2003prog/Discrete-Option-Pricing | giopascucci@outlook.it | 236824728 |
| Anton Waldron | AntonWaldron/MultilevelMonteCarloMethods | 1antonwaldron@gmail.com | 236824729 |
| Ross Saunders | rosssaunders/openferric | rosssaunders@outlook.com | 236824730 |
| Matthieu Minguet | Mttmin/options-pricer | matthieu.minguet@polytechnique.edu | 236824731 |
| Andrei Kuminov | akumidv/rust-options-assembler | akuminov@gmail.com | 236824732 |
| Luke Waehner | lukewaehner/bsm | luke.waehner@gmail.com | 236824733 |
| Hikaru Nakashima | nakashima-hikaru/implied-vol | nakashima.alg57@gmail.com | 236824734 |
| Srisai Kedar | srisai-kedar/Rl-Derivative-Hedging | srisaikedar@gmail.com | 236824735 |
| Catherine Wang | catwang42/daybreak-trading-agent | catwang89@gmail.com | 236824736 |

## Dup / skipped
- **Aris Hadjikyriakos** (arishadjiky/… , arishadjiky@gmail.com) — name dup (already in DB).
- **Harry Ho** (milha9089/iv-surface-engine co-author, harryho71@yahoo.com.hk) — email dup.
- **Lisandro Navarra** (navarra-lisandro/options-income-advisor-agent) — email dup.
- **Ilyos Umurzakov** (Ilyos-Umurzakov/jepi-covered-call-analysis) — email dup.
- Noreply-only: Hocine Chabane, Nico Schwarzer, Pooja Kanala, Madison Li, Simone D'Isabella, Ahmed-Abdoulaye CONDE, Valérian Darmenté, Sai Giovanni.
- Fake/placeholder email: Johan Montealegre (you@example.com).
- Single-name / initials-only: milha9089, AWill975, Patrick (rinopatrick), Thomas-quinn7, EthanA887.
- Name/email mismatch skipped: Arnav Kumar (git "Arnav Kumar" vs email arnavsharma.ct@gmail.com).
- Company / bot: marketcalls (Marketcalls.in), Claude/Copilot (noreply@anthropic.com, @users.noreply.github.com Copilot).
- Known/DB'd repos skipped: Soyebsoyeb (Soyeb Hoque), xas-L (Megan Chan + Saxon Lee), siri1404 (Siri Bommareddy), tfrmma (Taha MM), org-regit-io (Nicolas Koenig), yipjunkai (Yip Kai), gonzalogarciame (Gonzalo García), laurence1126 (Laurence Jin), mateobodom, zidankazi, galafis, baderale, vahagn-madatyan, sbauwow, 06prasadg, cemarsh, ShayantoDutta.

## Operational Notes
- **C++/Matlab/Rust angles remain the highest-yield untapped frontier.** 15 of 18 net-new came from non-Python languages. Python delta-hedging/covered-call/wheel angles are fully saturated (0 net-new from 3 angles).
- **`options pricing matlab` (99 repos) is barely scratched** — only ~6 mined across cycle 37+38. Deep-mine next cycle.
- **`options trading c++` (72 repos) is distinct from `options pricing cpp` (158)** — different repo set, both productive.
- **Cross-source email dedup caught 3** (Harry Ho, Lisandro Navarra, Ilyos Umurzakov) that a name-only dedup would have missed. Always run BOTH email IN() dedup (all sources) AND scoped name dedup.
- **58 repos cloned, 18 net-new = 31% hit rate** — best since cycle 27, confirming the non-Python frontier is still rich.

## Recommended for Cycle 39
- `options pricing matlab` (DEEP — 99 repos, ~6 mined total across cycles).
- `options pricing cpp` / `options trading c++` (158 + 72 repos, only ~20 scratched).
- Rotate rust: `option pricing rust` → `black scholes rust` → `greeks rust` (mostly done, but `rust options market making`, `stochastic volatility rust` untried).
- Fresh-repo sweep: `options trading created:>2026-08-14` (new date window).
- New untried language angles: `options pricing java`, `options trading kotlin`, `options pricing scala`, `options trading csharp`, `quantlib options python` (re-check).
- DO NOT re-run: Python delta-hedging / covered-call / wheel / streamlit / greeks, awesome-quant, alpaca-py, Indian brokers, Julia.
