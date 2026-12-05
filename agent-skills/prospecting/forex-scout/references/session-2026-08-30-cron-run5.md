# Forex Scout — Aug 30, 2026 Cron Run (Run 5)

**Result:** 49 net-new prospects (1114 → 1164 people rows; +50 including 1 existing-name/new-email merge). v4 script on JAN-2024 + DEC-2023 windows.

## Run configuration
- **Script:** `scripts/forex_scout_v4.py` (targeted terms: gold-ea, xauusd, scalping-bot, forex-bot, mql5-ea, tradingview, expert-advisor, scalper, mt4-ea, xau, carry-trade, order-block, ichimoku)
- **Windows:** JAN-2024, DEC-2023 (advanced from FEB-2024/NOV-2023 which were exhausted in Run 4)
- **GITHUB_TOKEN:** not set (unauthenticated; 60 core req/hr)
- **Pre-filter:** 28 searches → 180 repos processed after dedup + sort by stargazers

## Window productivity (JAN-2024 + DEC-2023)
Both windows were **productive** (far from exhausted):
- JAN-2024 `tradingview` term alone: 68 repos (highest-yield term)
- DEC-2023: gold-ea(2), scalping-bot(2), forex-bot(6), tradingview(68 across both windows)
- 180 repos → 49 new prospects (27% yield — well above the 5-prospect exhaustion threshold)

## Key learnings
1. **Going earlier = higher yield.** DEC-2023 (14-month-old repos) is more productive than current-month repos. The 2025/2026 monthly windows are all exhausted; 2024/2023 windows still produce.
2. **`tradingview` is the highest-volume term** (68 repos in JAN-2024 alone) — Pine Script developers are real individual traders.
3. **Junk-email filter held** — 0 failures on the 18 known-bad / 8 known-good assertion cases (see verify_core_logic.py). The `ab@gmail.com` and `^[a-z]+[0-9]{3,}` patterns correctly rejected handle burners.
4. **Minor quality gaps observed (post-cleanup candidates):**
   - `.home` / `.lan` local-network emails (`alejandros-mbp.home`, `tans-mac-mini.lan`) slipped through — add `r'\.home$'` and `r'\.lan$'` to JUNK_EMAIL_PATTERNS.
   - Handle-derived names like "Inu Develop", "Engfernando Atendimento", "Atejero Dam" — consider `develop`, `atendimento` in SKIP_LAST_NAMES.

## Domain breakdown (this run's 50 rows)
gmail.com (26) | hotmail.com (2) | hotmail.it (1) | mail.ru (1) | comcast.com (1) | nyu.edu (1) | tradingview.com (1) | fpt.com (1) | univ-nantes.fr (1) | gravitonweb.com (1) | others (15)

## Next untapped windows
Per binary-exhaustion rule: advance WINDOWS to OCT-2023 + SEP-2023 (JAN-2024/DEC-2023 now mined).
