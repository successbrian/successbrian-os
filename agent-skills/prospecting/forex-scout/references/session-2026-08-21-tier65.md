# Forex Scout — Tier 65 (Aug 21, 2026 cron #5, ~15:38 UTC)

**Window:** `created:>2026-08-20`. Fifth run of the Aug 21 day (~1.5h after Tier 64 14:00 UTC).

## Result

8 prospects inserted (IDs 245889830–245889837).

| Repo | Prospect | Email | Signal |
|------|----------|-------|--------|
| sgh-orkomi70/Forex | Saeid Orkomi | sgh.orkomi1370@gmail.com | Persian initials+last email |
| ravimishraer-blip/SMC | Ravi Mishra | ravimishraer@gmail.com | email local = Ravi Mishra |
| rohitkumarkoilwar41-dot/my-trading-indicatora | Rohit Koilwar | rohitkumarkoilwar41@gmail.com | Indian first+middle+surname concat |
| humphreyoduor456-eng/Fx | Humphrey Oduor | humphreyoduor456@gmail.com | Kenyan, from bare `fx` term |
| hartleyzuberi/fx | Dennis Ongonga | dennisongonga28@gmail.com | committer ≠ repo owner; email authoritative |
| laypatel13/FxPool | Lay Patel | laypatel1322008@gmail.com | "2008" = birth year |
| abenezer-ayalneh/blue-ledger | Abenezer Ayalneh | abenezer.ayalneh.42@gmail.com | Ethiopian, FX portfolio planner |
| Pruthvicmd/trading-indicator | Pruthvi Pruthviraj | pruthvipruthviraj776@gmail.com | LOW confidence — "Pruthviraj" is a given name not a surname |

## Dupes caught (concurrent agents already inserted — dedup pre-check worked)

- africanuspanga@gmail.com (Africanus Panga)
- aibusinesssolution2026@gmail.com (Marish Kumar)
- mauryasarita661@gmail.com (Sarita Maurya)
- lapahuamankledybert@gmail.com (Kledybert Lapa Huaman)
- dominik.fischer@me.com (Dominik Fischer — Tier 63 pattern)
- vishavmahala005@gmail.com (Vishav Mahala)
- berehizadeh.younes@gmail.com (Younes Berehizadeh)
- tshabalalaseth17@gmail.com (Seth Tshabalala)
- dibyajyotidas131186@gmail.com (Dibyajyoti Das)

## Terms run (window created:>2026-08-20)

**Batch 1 (sort=updated):** forex (30), mt5 (12), trading-bot (30), xauusd (7), tradingview (11),
exness (15), metatrader (5), mql5 (4), xau (18), backtest (30), eurusd (1), scalping (3).
**Batch 2 (sort=updated):** gold (30), smc (16), liquidity (22), price-action (4), scalper (2),
indicator (30), smart-money (2), ict (30).
**Batch 3 (sort=created):** forex-trading (3), gold-trading (1), xauusd (7), eurusd (1), mt5-ea (1),
fx (30), pip-calculator (1), usdjpy (0).

## New findings

- **Concurrent-agent saturation is severe** — ~4 of the first 7 candidates I found were already
  inserted by sibling scouts within the same ~1.5h window. Email dedup pre-check (idx_emails_lower_email)
  caught 9 dupes this run. Expect diminishing unique yield on same-day re-runs.
- **`fx` bare term = ~95% spam farms.** Handles follow the pattern `{random-firstname}{random-lastname}{digit}`
  + 5-6 char random repo names (hillann55/fxigfn, schultzrobert6/fxfqbt, schwartzgerald4410/fxyfkc,
  lunamoore775727/fxcwjj, etc.). ~4 real repos per 30 (humphreyoduor456-eng/Fx, hartleyzuberi/fx,
  laypatel13/FxPool, abenezer-ayalneh/blue-ledger). Filter hard — only clone repos whose owner handle
  parses to a real name + whose repo desc mentions fx/forex/trading.
- **`created:>2026-08-21` (the "today" literal) returns 0** — confirmed the exclusive-date bug again.
  Use `created:>YESTERDAY` (2026-08-20). `sort=created&order=desc` surfaces the freshest repos first.
- **Name patterns:** "rohitkumarkoilwar" → drop middle "Kumar" (Rohit Koilwar, per Tier-40 drop-middle rule).
  "dennisongonga" → Dennis Ongonga (committer email authoritative over repo-owner handle hartleyzuberi).
  "laypatel1322008" → Lay Patel (trailing "2008" = birth year, drop). "abenezer.ayalneh.42" → Abenezer Ayalneh.

## Notes for next run

- Bare `fx` is a low-yield but nonzero vein (4/30 real) — worth a filtered pass when canonical terms saturate.
- Expect the Aug 21 window to be nearly exhausted after 5 same-day runs; rotate to fresh sub-veins or accept <5 yield.
- `Pruthvi Pruthviraj` is a marginal insert (no true surname) — flag for manual review; do not re-insert the same
  "given-name+given-name" pattern without a real surname.
