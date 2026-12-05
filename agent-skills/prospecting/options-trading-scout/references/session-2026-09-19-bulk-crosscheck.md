# Options Scout — Bulk Cross-Check & Adjacent Repo Bank (Sep 2026)

## Session Pattern: Bulk Cross-Check Against Full DB

When primary repos (skfolio, yfinance) are exhausted and you pivot to adjacent quant/finance repos, the correct dedup target is the FULL `people.emails` table, not just `source='options-scout'` rows. Adjacent repos contain the same people under different sources.

### Verified Workflow (Sep 18-19 2026)
1. Extract candidates from ALL clone repos: `git log --format='%an|%ae' --all | sort -u`
2. Filter: remove `noreply`, `qq.com`, `163.com`, `foxmail.com`, `sina.com`, `@88.com`, `users.noreply`, `@macbook`, `@192.168`, `@10.`, `@example.com`
3. Cross-check against full DB: `SELECT lower(email) FROM people.emails`
4. Net-new = candidates - existing emails
5. Insert only net-new with direct `psql -h 127.0.0.1 -U successbrian -d people_unified` + `PGPASSWORD=memory_writer`

### Sep 19 2026 Session Result
- Primary repos (microsoft/qlib, vnpy/vnpy): 78 candidates, 73 already in DB → 5 net-new
- Net-new inserted: Andy Geach, Yi Zhang, Bingyao Liu, Youze Tang, Hao Zhao
- Adjacent repos checked: alpacahq_alpaca-py, jmfernandes_robin_stocks, alexgolec_tda-api, goldspanlabs_optopsy, 10delta-strat, wheelhouse, PyPatel_Options-Trading-Strategies-in-Python, OptionTradingAgent
- Additional repos yielded 0-2 net-new each (most contacts already present)

## Repo Bank (Confirmed Working)
### Primary (exhausted, rotate out)
- `skfolio/skfolio` — EXHAUSTED
- `ranaroussi/yfinance` — EXHAUSTED

### Adjacent (confirmed working, rotate)
- `microsoft/qlib` (~56k★)
- `vnpy/vnpy` (~40k★)
- `alpacahq_alpaca-py`
- `jmfernandes_robin_stocks`
- `alexgolec_tda-api`
- `goldspanlabs_optopsy`
- `10delta-strat`
- `wheelhouse`
- `PyPatel_Options-Trading-Strategies-in-Python`
- `OptionTradingAgent`
- `rgaveiga_optionlab`

## Cron Pitfall: Gateway Restart Guard
If a Python script run from cron is blocked with "cannot restart or stop the gateway from inside the gateway process", the script is spawning a subprocess that touches gateway lifecycle. Avoid `subprocess.run()` that wraps `psql` or gateway commands. Use direct `terminal()` psql calls and `write_file` + `terminal('python3 script.py')` pattern.
