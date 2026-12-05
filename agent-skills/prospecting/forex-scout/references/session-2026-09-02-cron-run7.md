# Sep 2 Run 7 — MAR-2018 + FEB-2018 windows (Tier 111)

**Result: 4 raw → 1 net-new clean (3 rejected post-insert).**

MAR-2018 + FEB-2018 windows mined via 13 targeted terms → 37 repos processed (sorted by stars desc).
2 search terms RATE LIMITED (`mt4-ea`, `carry-trade` in FEB-2018) — manual re-check confirmed 0 viable.

## 1 clean prospect (ID 287870918)

| Name | Email | Repo signal |
|------|-------|-------------|
| Andrey Antukh | niwi@niwi.nz | tradingview (MED) |

Personal .nz domain, real name inferred from git author "Andrey Antukh".

## 3 rejected post-insert

- **Antonina Begicheva** (`abegicheva@wavesplatform.com`) — corporate employee email (Waves Platform). Repo `wavesplatform/demo-python-trading-bot`.
- **Phil Ledru** (`dev@phil.world`) — `dev@` role email (missed by junk filters, now added).
- **Lb Special** (`lb_special@163.com`) — handle-like name "Lb Special" (2-char first, handle-surname), Chinese email provider.

## ⚠️ 2018 supply EXHAUSTED

37 repos total after pre-filter (vs 180 cap in productive windows). Yield 4 raw → 1 clean = **2.7%**.
This is the **binary exhaustion signal** — windows that once yielded 10-50+ clean prospects now yield ≤3.
The GitHub monthly-window source for forex is genuinely exhausted back to 2018.

**Next: Evaluate new term set or source** — MQL5.com developer profiles, Mastodon fediverse prospecting, HN Show HN via GitHub commits, or pivot to a different vertical.

## Filter hardening

- JUNK_EMAIL_PATTERNS += `r'dev@'` (role email — caught `dev@phil.world`).
- Verified via `verify_core_logic.py` asserts: `is_junk_email("dev@phil.world") == True`, `is_junk_email("develop@test.com") == True`, `is_junk_email("test@gmail.com") == False`.
- Patch applied via byte surgery (not `patch` tool) to avoid double-backslash bug.