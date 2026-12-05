# Cycle 89 Notes — Aug 27, 2026

## Result
- **9 clean net-new** (DB people 1974 → 1983, emails 1951 → 1960, IDs 269961993–269962001)
  All 9 verified: primary_email set + emails row + tags @> ['options_trading'] (9/9/9).

## Method
Clone harvest (`--filter=blob:none --no-checkout` with `--depth 60` fallback) on fresh angles:
- `webull api options trading` p1 (0 repos), `tradier api options trading` p1 (8),
  `robinhood options api` p2 (0), `ibkr options api` p2 (6), `schwab options api` p2 (5),
  `options trading bot python` p1 (30), `covered call bot` p1 (20), `wheel strategy options` p1 (30)
→ 99 unique repos → 62 cloned → 70 unique authors → 24 curated → 13 email-dup + 1 repo-skip → 9 inserted.

## Clean net-new (9)
David Hu (who.is.david101@gmail.com, option-profit-calculator),
Michael Martinez (michaelcmartinez13@gmail.com, option-profit-calculator),
Lewis Tham (lewistham9x@gmail.com, IBKRAPIAPI),
Shiva Talwar (shiva5talwar@gmail.com, tsla-options-bot),
Brett Page (brettapage@gmail.com, covered-calls-bot),
Iran Garcia (irangarciaj@gmail.com, binary-options-trading-bot),
Sudip Thapa (myselfsudipthapa1994@gmail.com, iqoption-auotrading-bot),
Ruslan Zalalov (ruslanzalalov@gmail.com, ibkr-options-volatility-trading),
Charlie Werner (cwerner10@protonmail.com, Earnings-calendar-spread-bot).

## Rejected / dedup'd
- 13 email-dup (already in DB from prior cycles): Mike Cao, Ben Poon, Mahesh Nagamalla,
  Alexander Urs-Badet, Karol Kudlacik, Josiah Falde, Harsh Choksi, Nagnath Sherikar,
  Yazan Alatrach, Kushal Azza, Rob Meyer, Chris Marsh, John Drefahl.
- 1 repo-skip: Paul Squires (planetsquires@gmail.com, parrondo/IB-Tracker) — repo name
  "IB-Tracker" has no whitelist token ("ib"/"tracker" not in is_repo_relevant). FALSE NEGATIVE:
  it's an Interactive Brokers positions tracker. Consider adding "ib" or "ibkr" repo-token to
  whitelist, but bare "ib" collides broadly — leave as-is, low value.

## Key findings / pitfalls
- **Bare `webull api options trading` = 0 repos.** The broker+options search token still
  returns zero on the full phrase (consistent with cycle-87's "webull api NOT mcp" note).
  `robinhood options api` p2 also 0. Broker API angle is now ~fully drained — only
  `ibkr options api` (6) and `schwab options api` (5) returned small pools on p2.
- **Retail bot angles still yield fresh 0-star repos** (`options trading bot python`,
  `covered call bot`, `wheel strategy options` each 20-30 repos) but ~50% of authors are
  already in DB (email-dup). The long tail is now heavily re-mined; expect 50%+ dup.
- **Machine-hostname emails plentiful in fresh repos:** `@macbook-pro.local`,
  `@mac.lan`, `@pop-os.localdomain`, `@angies-macbook-pro.local`, `@unknown*.attlocal.net`
  — all correctly filtered by is_valid_email / localpart guards.
- **Name recoveries this cycle:** zalalov→Ruslan Zalalov, kkrib412→Kenny Kriberney (already DB),
  harshchoksi21→Harsh Choksi (already DB), nagnathsherikar3→Nagnath Sherikar (already DB),
  rayner_goh→Rayner Goh (skipped, @ntuc.org.sg corp), kushal.azza→Kushal Azza (already DB).

## Next cycle
- Retail bot angle is ~50% dup — prefer spread/greek/broker-MCP p3+ and awesome-quant re-sweep.
- `ibkr options api` p3-4, `schwab options api` p3-4 (small but less-mined pools).
- awesome-quant / awesome-systematic-trading contributor re-sweep (accrues fastest).
