# Cycle 60 (Aug 21, 2026) — Rates + Deep-Page Exotic Frontier

**Result: 11 net-new valid prospects** (12 inserted, 1 invalidated for garbage name). DB people 1115 → 1127, emails 1092 → 1103.

## Search Angles (15, all fired)
barrier options pricing python p2+p3 · asian options pricing python p2+p3 · swaption pricing python p2 · exotic options pricing python p2 · crank nicolson options p2 · interest rate derivatives python p1 · hull white model python p1 · sabr model python p1 · variance swap pricing python p1 · local volatility dupire python p1 · stochastic volatility heston calibration p2 · binomial tree options python p2 · black scholes pde python p2

## Pipeline Metrics
- 238 unique repos returned → cloned (depth 50)
- 114 curated candidates → 12 inserted, 1 invalidated
- 11 valid net-new (email IN() dedup + source-scoped name dedup)

## Inserted (cycle 60)
| Name | Email | Repo | ID |
|------|-------|------|----|
| Ferran García | ferrangric@gmail.com | ferrangarciarovira/VaR-Volatility-Models | 245369753 |
| Roger Li | rel7817@nyu.edu | rogerli2020/HullWhite | 245369754 |
| Federico Carzaniga | federico.carzaniga@gmail.com | fedecarz/optionlib | 245369755 |
| Vincent Courtehoux | vincentcourtehoux@gmail.com | VincentCourtehoux/pricing_library | 245369756 |
| Zheng Gao | zgao@axioma.com | antdvid/FastAmericanOptionPricing | 245369757 |
| Harisaran Singh | harisaransingh2005@gmail.com | Harisaran-Singh/OptionPricingGameTheory | 245369758 |
| Andrea Dalseno | adalseno@yahoo.com | adalseno/barrier_options_bs | 245369759 |
| Olaoluwa Tunmise | oluwatunmise1olaoluwa@gmail.com | apostleoffinance/Heston-SV-Model-BTC-Call-Option-Calibration | 245369760 |
| Lucas Lankry | lucas.lankry@skema.edu | lucas-lankry/Heston-Model-Calibration-to-SPY-Options | 245369761 |
| Kanishka Sarkar | ksar3413@uni.sydney.edu.au | KAANSSAR/Options-Pricing-Engine | 245369762 |
| Breclan Ingleton | breclan.ingleton@icloud.com | Breclan-Ingleton/binomial-option-pricing | 245369763 |

## Name-Quality Fixes Applied (post-insert)
- `Harisaran- Singh` → hyphen-split leak (handle `Harisaran-Singh`). Fixed first_name `Harisaran-` → `Harisaran`.
- `Ferran García` → NFD combining accent (`García`). NFC-normalized to `García`. Full git name was `Ferran García Rovira` (3 tokens) — recover_name only took first two; acceptable.
- `Simple Niks` (simple.niks.20@gmail.com, handle `niks28fin`) → garbage email-local-part recovery, no real name signal. Marked `status='invalid'` + email row deleted. **Pitfall: single-token handle whose email local-part is `adjective.nickname` (not `first.last`) → do NOT recover as a name.**

## Key Findings
- **Rates / SABR / Hull-White angles are a fresh frontier.** `hull white model python` (29 repos), `sabr model python` (30 repos), `interest rate derivatives python` (22 repos) all yielded clean personal/university emails — Roger Li (NYU), Lucas Lankry (SKEMA), Kanishka Sarkar (U Sydney). Academic rates-modeling repos are richer than the saturated exotic-equity pools from cycle 59.
- **Heston/barrier/binomial deep pages (p2-3) still productive** — Andrea Dalseno (barrier BS), Olaoluwa Tunmise (Heston BTC), Breclan Ingleton (binomial).
- One corp-domain slipped through (`zgao@axioma.com` — Axioma is a risk-analytics vendor, Zheng Gao is likely an employee). **Add `axioma.com` to corp-domain filter.**

## Filter Updates for Cycle 61
- ADD `axioma.com` to corp-domain BLOCKED_DOMAINS.
- ADD rule: reject email local-part `adjective.nickname` (e.g. `simple.niks`, `cool.guy`) when the git name is a single token — no recoverable first+last.

## Recommended for Cycle 61
- Deeper pagination: `hull white model python` p2+, `sabr model python` p2+, `interest rate derivatives python` p2+, `local volatility dupire python` p2+ (only p1 mined this cycle).
- New angles: `lmm libor market model python`, `black karasinski model python`, `heston nandi model python`, `rough volatility python`, `short rate model python`, `cev model python`, `interest rate swaption pricing cpp`.
