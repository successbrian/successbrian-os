# Sep 2 Run 5 — JUL-2018 + JUN-2018 windows (Tier 110)

**Result: 12 raw → 10 net-new clean (2 junk removed post-insert).**

JUL-2018 + JUN-2018 windows mined via 13 targeted terms → 38 repos processed (sorted by stars desc).
1 search term RATE LIMITED (`forex-bot` in JUN-2018) — manual re-check confirmed 0 viable:
`andrewhuh67/Forex-trading-bot` (0⭐, author "Andrew" single-token + `andrewhuh67@gmail.com`
handle-only → no name inference → would be skipped). No re-run needed.

## 10 clean prospects (IDs 287327905–287343919)

| Name | Email | Repo signal |
|------|-------|-------------|
| Rafael Santos | rafaelfvcs@gmail.com | MetaTrader5+MQL5 book (HIGH) |
| Surfield Thomas | surfielda@gmail.com | Forex-AI (HIGH) |
| Mohd Amree | mohd.amree@gmail.com | tradingview-shariah-indicators (HIGH) |
| Zerro Zhao | sssxueren@gmail.com | tradingview_udf_go (MED) |
| Ronaldo Zani | ronaldo.zani@uol.com.br | TradingView (MED) |
| Renlester Guzman | renlesterdeguzman@gmail.com | mt4-slack (HIGH) |
| Elyse Love | elyse_love@naver.com | tradingview (MED-LOW) |
| Daniel Sapkota | daniel.sapkota15@my.northampton.ac.uk | TradingView student project (LOW) |
| Sunita Tamang | sunita.tamang16@my.northampton.ac.uk | TradingView student project (LOW) |
| Jaiden Dechon | jaiden.dechon@gmail.com | skim.market (LOW) |

## 2 junk removed post-insert

- **Tran Son** (`t.son@verve-inc.jp`) — corporate employee email (Verve Inc Japan). Repo
  `genacrys/tradingview`, author "Tran Son (チャン・ソン)".
- **Eric Mercado** (`eric.m.mercado@gmail.com`) — `BitsoScalper` repo = Bitso **crypto**
  exchange scalper, not forex.

## Script hardened

- REJECT_REGEX += `bitso` (crypto exchange — was slipping past the crypto reject list).
- JUNK_EMAIL_PATTERNS += `@verve-inc\.jp` (corporate employee domain).
- Verified via `is_junk_email` (verve-inc→True, gmail→False) + `py_compile` + `import`.

## ⚠️ 2018 supply status

38 repos total (thinning steadily: 45→39→35→37→38 across recent window pairs). Yield 12 raw →
10 clean still above the ~10 exhaustion floor, but the pool is small. Next windows:
MAY-2018 + APR-2018. If a 2018 window drops below ~10 net-new, the GitHub monthly-window
source is at genuine exhaustion — escalate to new sources (MQL5.com developer profiles,
Mastodon fediverse, HN Show HN via GitHub commits).

## Quality note

The 2018 windows are producing a rising share of LOW-intent leads: 2 UK-university student
TradingView projects (`@my.northampton.ac.uk`), a naver.com handle-owner, and a
`skim.market` repo of unclear forex intent. Real individual forex traders in 2018-era
GitHub are thinning. Student `.ac.uk`/`.edu` emails are still deliverable personal emails
(kept under the "minimum viable prospect" bar) but flagged LOW.
