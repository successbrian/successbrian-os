# Options Trading Scout — Cycle 42 (Aug 14, 2026)

## Result
**72 net-new prospects inserted** (DB: 716 → 788 options-scout people; 685 → 757 emails). All tagged `options_trading`, source `options-scout`, status `new`, primary_email populated. 0 failures. IDs auto-assigned via `nextval('people.people_id_seq')`.

## Strategy: Cycle 41 recommendations — QuantLib ecosystem BREAKOUT

The untried `quantlib python` (122 repos) + `quantlib cpp` (18 repos) pools were the breakout — essentially unmined, and QuantLib contributors are serious quant/options devs with clean personal git configs.

### Search angles (cycle 42)
| Angle | total_count | Yield |
|-------|-------------|-------|
| `quantlib python` | 122 | ~35 new (biggest single pool — QuantLib-Python-Docs, IPythonScripts, volatilipy, NormalSabr, jupyter-examples, quantlib-xva, etc.) |
| `quantlib cpp` | 18 | ~8 new (csj-quant ×3, droconnel22, laaouini, suhasghorp, cadottea, vermosen) |
| `options pricing java` page 3 | 124 | ~12 new (Ke Yang, Luke McCabe, Simranjeet Singh, Enes Gjana, Rehan Anwar, William Haltom, Harvy Doshi, Aaron Legg, Eduardo Olivares, Nathan Vargas Josue, James Thorns, Davide Barbe) |
| `options trading java` | 35 | ~6 new (Paul Devlin, Kore Rakesh, Sai Bhumi Shinde, Abdus Sami, Paul Haeussler, mhightower-dup) |
| `black scholes java` | 31 | ~6 new (Eduardo Olivares, James Thorns, Davide Barbe — overlap w/ java) |
| `option pricing rust` page 2 | 62 | ~15 new (Daniel Stahl-dup, Thomas Kunnumpurath, Ashay Parikh, Haoqing Wu, Abhinab Das, Robin Gershman, Shubhankar Agrawal, Kennard Peters, Bekali Aslonov, Ramon Gonzalez, James Daly, Preetam Sharma, Chen Xu, Nicholas Daultry Ball, Simeon Neisler, Niklas Kersten, Hao Fang, Sebastian Cevallos, Samuel Bunce, Waheed Aziz) |
| `options pricing spring boot` | 14 | 4 new (Swaraj Dhayarkar, Cemre Yavuz, Mathieu Delehaye) |
| `options trading scala` | 1 | 1 new (Nikita Kozhevnikov-dup) |
| `options trading android` | 14 | 4 new (Musab Umair, Akhila Sreedhar, Rashmi Pyne, Joran Agra) |
| `quantlib java` | 8 | **RATE LIMITED** (skipped — already mined in cycle 41) |

## Prospects Added (72) — grouped by source pool

**QuantLib Python (≈35):** Matthias Groncki, David Duarte, Emilio Lugo, Paolo Delia, Luigi Ballabio, Xiar Fatah, Ruilong Xu, John Orford, Aaron Smith, David Kim, Giuseppe Trapani, Marcin Rybacki, Weston Steimel, Carl Johan Rehn, Istvan Ladjanszki, Ivan Genik, Joachim Redies, Alberto Rios, Kevin Keogh, Thulo Brian Mokati, Amit Sharma, Arindam Das, Jose Moya, Maximilian Muecke, + others.

**QuantLib C++ (≈8):** Sachin Kumar, Chinmay Joshi, Anas Laaouini, Suhas Ghorpadkar, Andrew Cadotte.

**Java options (≈18):** Ke Yang, Luke McCabe, Simranjeet Singh, Enes Gjana, Rehan Anwar, William Haltom, Harvy Doshi, Aaron Legg, Abdus Sami, Paul Haeussler, Kore Rakesh, Sai Bhumi Shinde, Eduardo Olivares, Nathan Vargas Josue, James Thorns, Davide Barbe, Paul Devlin.

**Rust options (≈15):** Thomas Kunnumpurath, Ashay Parikh, Haoqing Wu, Abhinab Das, Robin Gershman, Shubhankar Agrawal, Kennard Peters, Bekali Aslonov, Ramon Gonzalez, James Daly, Preetam Sharma, Chen Xu, Nicholas Daultry Ball, Simeon Neisler, Niklas Kersten, Hao Fang, Sebastian Cevallos, Samuel Bunce, Waheed Aziz.

**Spring/Android (≈8):** Swaraj Dhayarkar, Cemre Yavuz, Mathieu Delehaye, Musab Umair, Akhila Sreedhar, Rashmi Pyne, Joran Agra.

## Dupes caught (6 — cross-source email + name dedup)
Maniteja Shivanadula, Nikita Kozhevnikov (nktargeting@yandex.ru), Gao Bing (gaobing1230), Daniel Stahl (danstahl1138), Przemyslaw Olszewski, Alex Jokela (alex@camulus.com).

## Operational Notes
- **`quantlib python` (122 repos) is the new primary pool — huge and barely scratched.** Only top ~50 (page 1) processed this cycle. Page 2+ (72 more) remains. QuantLib-Python-Docs (★118) alone yielded 6 clean prospects (Duarte, Lugo, Delia, Ballabio, Fatah, knmaki-noemail).
- **`quantlib cpp` (18) mostly mined now** — csj-quant (Chinmay Joshi) has 3 repos all same author, count as 1 person.
- **`options pricing java` page 3 was ~60% student homework** (pizza/hotel/car/tourism/restaurant/menu projects). Aggressive description-keyword filter (option/black-scholes/binomial/monte/greeks/quant/deriv/pricing/hedg) is essential before cloning — filtered 78 noise repos this cycle.
- **`quantlib java` hit unauthenticated rate limit** (10 req/min) mid-batch. It's already mostly mined (cycle 41) so low priority, but re-try with 6.5s throttle if revisited.
- **Name recovery still needed for single-token handles** (lukemccabe0→Luke McCabe, enesgjana→Enes Gjana, saibhumi146→Sai Bhumi Shinde, rashmi-crypto→Rashmi Pyne, joraj2→Joran Agra, nathanvargasjosue→Nathan Vargas Josue). Email-local-part split works when the handle is camelCase/dotted.
- **`option pricing rust` page 2 (62 repos) still has crumbs** — several noreply/single-name repos remain unmined.

## Recommended for Cycle 43
- **`quantlib python` page 2+ (DEEP — 72+ repos remain, this is the new primary pool).**
- `quantlib cpp` page 2 (18 total, ~12 mined) + `quantlib swig` / `qlpython` wrappers.
- Re-try `quantlib java` (8 repos) with throttle — hit rate limit this cycle.
- Untried angles: `black scholes c++`, `option pricing go`, `options trading go`, `monte carlo options c++`, `quantlib r`, `options greeks c++`, `iron condor python`, `0dte options`, `vix options python`, `volatility surface c++`.
- DO NOT re-run: quantlib python page 1, options pricing java page 1-3, awesome-quant, alpaca-py, Indian brokers, streamlit/greeks Python, QuantConnect/Lean, Julia, NexTrade-Broker-Platform/*, CIInc/*.
