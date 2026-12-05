# Forex Scout — Session Aug 14, 2026 (Tier 44, cron, ~08:00 UTC)

**Method:** BARE single-word GitHub queries, `created:>2026-08-13` (today = Aug 14; the `>` is exclusive so use YESTERDAY for the rolling "today" window). Rotated Tier 43's untried terms + re-ran still-productive terms.

**Prospects found: 8** (DB IDs 236873488–236873495)
**Total forex-scout DB: 404 (was 396)**

## Productive Repos

| Repo | Prospect | Email |
|------|----------|-------|
| `ashtekar-lab/RAW-TRADER` | Akshay Ashtekar | akshayashtekar848@gmail.com |
| `djuraevshaxzod81-code/Gold-bot` | Shaxzod Djuraev | djuraevshaxzod81@gmail.com |
| `xudayberdiyevsohibjon-alt/XAU_Gold_Signal_2026_Bot` | Sohibjon Xudayberdiyev | xudayberdiyevsohibjon@gmail.com |
| `alexokoji/SMCTrader` | Alex Okoji | alexanderokoji@gmail.com |
| `jungjuho-droid/trading-bot-lab` | Juho Jung | jungjuho@gmail.com |
| `abishekbaskota9-source/autonomous-ai-trading` | Abishek Baskota | abishekbaskota9@gmail.com |
| `devstephenke-sys/Trading-RL-Model` | Stephen Mwangi | devstephen.ke@gmail.com |
| `chengadheeraj18-cloud/AI-Trading-Bot` | Dheeraj Chenga | chengadheeraj18@gmail.com |

## Dry Holes (Tier 44)

| Repo | Reason |
|------|--------|
| `tranminhhuu/mt5-simple-dca-ea` | Only `tranminhhuu@users.noreply` — no reachable email, profile name=null |
| `e0xsecops/Forex-Algo-Platform` | README-only; "Secops" = cybersecurity researcher, not forex trader |
| `rezaghasemi800re-cpu/ict-price-action-tradingview` | Empty repo (no commits), profile empty |
| `syedayanali28/scalpio` | Empty clone; "Syed Ayan Ali" real name but no email/LinkedIn only |
| `Thato122/Scalping` | Empty clone, no name |
| `Titane1/deriv-bot` | Empty clone; "Aka Christian" single-ish name, no email |
| `leanhquan/futures-bot` | Empty clone, no name/email |
| `LombardiCaique00/SMCG` | NAME/EMAIL MISMATCH: handle "Caique Lombardi" vs `sophia032mendez@gmail.com` |
| `the-part-troll/forex-etl-pipeline` | `1151067694@qq.com` — Chinese burner |
| `JustNotSec/Forex-News-Scrapper-Custom` | Handle-only "justnotsec", no parseable name |
| `oluwacoded/Mt5scalper` | "Replit Agent <agent@replit.com>" — AI-generated, not a person |
| `azatyersainuly-cmd/GoldPilot-AI` | MISMATCH: handle "Azat Yersainuly" vs `ihorkarpiuk540@gmail.com` (Ihor Karpiuk) |
| `ibrahemmohamedtrader5-hash/Ibrahemmohamedtrader5` | Empty clone |
| `sparlit/forex-trading-system` | Brand "TSysLab" + `simonpeterarl@gmail.com` (ambiguous split) |
| `muhammadali2good-hash/mizan` | Fake `z@container` email |
| `yeaminfire94-png/trading-signal-bot-` | Single name "Yeamin", no surname |
| `dhuynhhoang-sketch/gold-m5-bot` | `dhuynhhoang@gmail.com` Vietnamese, "d" initial ambiguous |
| `sibalabed2005-svg/gold-telegram-bot` | `sibalabed2005@gmail.com` — unparseable name |
| `rajeshkawali/Springboot-currency-validator` | Java bean validator, NOT forex |
| `cay08080/SMCG1..5` | Template farm (5 identical repos, same account) |

## Term Yield (created:>2026-08-13, early-morning thin window)

| Term | Repos | Productive |
|------|-------|-----------|
| `gold-bot` | 5 | 2 (djuraev, xudayberdiyev) |
| `trading-bot` | 13 | 3 (jungjuho, chengadheeraj, devstephenke via gap re-hit) |
| `forex-signal` | 2 | 1 (Tafirenyika — but no email) |
| `smc` | 10 | 1 (alexokoji) — +1 template farm |
| `forex` (bare) | 8 | 1 (ashtekar-lab; rest dry) |
| `ea-mt5` / `expert-advisor` | 1 | 0 (tranminhhuu dry) |
| `scalping` | 5 | 0 (syedayanali empty; 2 non-forex) |

**Dead terms this cycle (0 repos):** `forex-arbitrage`, `forex-backtest`, `forex-scalping`, `fx-bot-mt5`, `gold-scalper`, `indicator-mt5`, `quant-forex`, `forex-journal`, `forex-ml`, `forex-strategy`, `forex-vps`, `pip-calculator`, `smc-trading`, `xauusd-trading`, `xauusd` (bare), `mt4`.

## Name Inference Patterns (Tier 44)

- `djuraevshaxzod81` → "Shaxzod" "Djuraev" (Uzbek surname-first)
- `xudayberdiyevsohibjon` → "Sohibjon" "Xudayberdiyev" (Uzbek surname-first)
- `abishekbaskota9` → "Abishek" "Baskota" (Nepali first+last)
- `jungjuho` → "Juho" "Jung" (Korean surname-first)
- `chengadheeraj18` → "Dheeraj" "Chenga" (Telugu surname+given+digits; git author "Dheeraj" confirms first name)
- `alexanderokoji` → "Alex" "Okoji" (git author "Alex Okoji" authoritative)
- `devstephen.ke` + git "Stephen Njuguna Mwangi" → "Stephen" "Mwangi" (Kenyan; drop middle name)
- `akshayashtekar848` → "Akshay" "Ashtekar" (Indian first+last)

## Key Findings

- **Bare `forex`/`mt5`/`gold-bot` still yield daily** even when the canonical 5 (forex/mt5/metatrader/xauusd/eurusd) are mined out — `gold-bot` (5 repos, 2 productive) and `trading-bot` (13 repos, 3 productive) are the highest-volume fresh terms on the daily window.
- **Early-morning window is thin.** Ran 08:00 UTC Aug 14 — far fewer repos than Tier 43's 19:20 UTC run. Expect 5-9/cycle still holds via `gold-bot` + `trading-bot` + `forex-signal` + `smc` + `forex`.
- **Name/email MISMATCH rule re-confirmed twice:** `LombardiCaique00` (Caique Lombardi vs sophia032mendez) and `azatyersainuly-cmd` (Azat Yersainuly vs ihorkarpiuk540) — skip on sight.
- **Replit Agent detection:** `agent@replit.com` = AI-generated repo, not a person. Skip.
- **Template farm `cay08080`:** 5 identical SMCG repos — filter account.

## Next-Cycle Term Rotation (fresh, untested)

Keep rotating BARE single-word terms with `created:>YESTERDAY`. Productive this cycle: `gold-bot`, `trading-bot`, `forex-signal`, `smc`, `forex`, `mt5`. Dead this cycle: `forex-arbitrage`, `forex-backtest`, `forex-scalping`, `fx-bot-mt5`, `gold-scalper`, `indicator-mt5`, `quant-forex`, `forex-journal`, `forex-ml`, `forex-strategy`, `forex-vps`, `pip-calculator`, `smc-trading`, `xauusd-trading`, `xauusd`, `mt4`. New untried candidates: `gold-signal`, `xau`, `xauusd-bot`, `mt5-bot`, `mql5-ea`, `fx-indicator`, `forex-robot`, `gold-trader`, `forex-signals`, `ict-trading`, `forex-news`, `fx-bot`.
