# Options Trading Scout — Cycle 36 (Aug 13, 2026)

## Result
18 net-new prospects inserted (DB: 602 → 620 options-scout people; 568 → 589 emails). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. IDs 236641700–236641717.

## Strategy: Fresh language-diverse angles (R, Rust, Julia) + re-mine
Cycle 35's R/quantlib recommendations validated. The non-Python angles (R, Rust, Julia, Kotlin) are still yielding fresh prospects — Python/Streamlit pool remains saturated. `awesome-quant` re-mine is now fully exhausted for fresh multi-word authors.

### Search angles (cycle 36)
| Angle | total_count | Yield |
|-------|-------------|-------|
| `options pricing R` | 1237 | 8 new (McDonald, Okada, Sakowski, Varma, Dixon, Khrapov, Kipnis, Choi) |
| `options trading rust` | 35 | 1 new (Paolucci via delta-hedging overlap) |
| `options pricing julia` | 15 | 0 net-new (eohne/jherekhealy already mined cycle 27) |
| `delta hedging options python` | 69 | 3 new (Paolucci, Agalakov, Vaidya) |
| `options market making python` | 19 | 0 net-new |
| `quantlib options pricing python` | 15 | 0 net-new (all cycle 35/17 dups) |
| `options trading golang` | 14 | 0 net-new (Watson/Hazeltine already in DB) |
| `polygon.io options python` | 6 | 0 net-new |

## Prospects Added (18)

| Name | Repo | Email | DB ID |
|------|------|-------|-------|
| Roman Paolucci | romanmichaelpaolucci/Algorithmic_Delta_Hedging | romanmichaelpaolucci@gmail.com | 236641700 |
| Robert McDonald | rmcd1024/derivmkts | rmcd1024@gmail.com | 236641701 |
| Joseph Loss | chicago-joe/Option-Pricing-via-Levy-Models-in-R | connect@josephjloss.com | 236641702 |
| Masashi Okada | jirotubuyaki/Jdmbs | okadaalgorithm@gmail.com | 236641703 |
| Pawel Sakowski | pawelsakowski/AF-RCPP | pawelsakowski@gmail.com | 236641704 |
| Ieshan Vaidya | ieshanvaidya/reinforcement-learning-option-pricing | vaidyaieshan@gmail.com | 236641705 |
| Jack Jacquier | JackJacquier/Heston-normal-and-rough | jack.antoinejacquier@gmail.com | 236641706 |
| Adam Hwang | adamhwang/react-option-charts | github@adamhwang.com | 236641707 |
| Daniel Stahl | danielhstahl/fang_oost_option_rust | danstahl1138@gmail.com | 236641708 |
| Jayanth Varma | jrvarma/jrvFinance | jrvarma@gmail.com | 236641709 |
| Matthew Dixon | mfrdixon/gpusvcalibration | mdixon@cs.odu.edu | 236641710 |
| Stanislav Khrapov | khrapovs/rndensity | khrapovs@gmail.com | 236641711 |
| Mike Kipnis | mkipnis/ql_rest | mike.kipnis@gmail.com | 236641712 |
| Rohini Jayanthi | Rohini1992/Stock-Option-Pricing | rojayant@microsoft.com | 236641713 |
| Gregory Choi | zodiac3539/FinanceInR1 | zodiac3539@gmail.com | 236641714 |
| Peter Agalakov | hemangbhavasar/option_rev_iron_condor | pioter26@hotmail.com | 236641715 |
| Jeffrey Ryan | jaryan/greeks | jeff.a.ryan@gmail.com | 236641716 |
| Alex Jokela | ajokela/numerical_options_rs | alex@camulus.com | 236641717 |

## Notable: Finance-academic goldmine
This cycle surfaced several high-profile finance academics via their R/quant packages:
- **Robert McDonald** (Northwestern, author of "Derivatives Markets") — rmcd1024/derivmkts
- **Jayanth Varma** (IIM-A, former RBI MPC member) — jrvarma/jrvFinance
- **Matthew Dixon** (quant finance professor) — mfrdixon/gpusvcalibration
- **Andrew Lyasoff** (BU professor) — already in DB (dup caught by email dedup)
These are exceptionally high-quality prospects (published authors, active practitioners).

## Dup / Near-miss
- **Email dedup caught 3:** Andrew Lyasoff (both alyasoff@bu.edu + andrew.lyasoff@gmail.com), Carlos Tasada, Alexandros Kyriakakis (last two = alpaca-py employees added cycle 34).
- **Jiang Jingzhe** (khakhasshi/OptionWorkstation, 77★, contact@jiangjingzhe.com) — SKIPPED: Chinese name written as single concatenated token "JiangJingzhe", surname/given ordering ambiguous (consistent with Cui Tianze drop in cycle 35).
- **Carson Chou** (carsonchou, crayray86@gmail.com) — SKIPPED: username-only recovery, not email-local-part recovery.
- alpaca-py re-mine: only 2 employees + 0 fresh personal emails — employee pool now saturated (both net-new employees were already in DB).

## Operational Notes
- **Non-Python language angles are the remaining fresh frontier.** `options pricing R` (1237 total repos) is large and barely scratched — continue deep-mining across future cycles. `options trading rust` (35) and `options pricing julia` (15) also worth rotating.
- **`delta hedging options python` (69 total) yielded 3 fresh** — add to rotation (distinct from the bare "delta hedging" angle mined in cycle 21).
- **awesome-quant is now fully exhausted** for fresh multi-word authors (only 1 borderline username-recovery candidate). Re-mine no longer worth the clone cost every cycle — drop to every ~3-4 cycles.
- alpaca-py employee pool saturated — drop from rotation.

## Recommended for Cycle 37
- `options pricing R` (deep — 1237 total, only ~20 scratched so far across cycles 35-36).
- `options trading rust` (rotate phrasing: `rust options pricing`, `black scholes rust`, `options market making rust`).
- `delta hedging options python` (deeper).
- `options trading C++` / `options pricing cpp` (cycle 19 found 72 repos, barely scratched).
- `options trading matlab` / `options pricing matlab` (unmined language).
- `options trading go golang` (re-check — low yield this cycle but fresh repos may appear).
- DO NOT re-run: awesome-quant, alpaca-py, Indian broker angles, `options trading swift ios`.
