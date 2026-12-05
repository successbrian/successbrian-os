# Forex Scout — Session Aug 13, 2026 (Tier 41, cron #2)

**Method:** Expanded BARE single-word GitHub queries beyond the canonical 5. `created:>2026-08-12` (i.e. "today" on Aug 13).
**Prospects found:** 8 (DB IDs 236581911, 236581914–236581920)
**Total forex-scout DB:** 378 (was 370)

## 🔑🔑 DATE WINDOW BUG (fixes all prior confusion)

GitHub `created:>YYYY-MM-DD` is EXCLUSIVE of that date. On Aug 13, `created:>2026-08-13` = "Aug 14+" = **always 0** (nothing exists in the future). The correct "today" rolling window is `created:>YESTERDAY`. On Aug 13 use `created:>2026-08-12`. **Never use today's date as the `>` threshold.**

## 🔑 KEY FINDING

The 5 canonical terms (forex/mt5/metatrader/xauusd/eurusd) are now MINED OUT for the `>2026-08-12` window (Tier 39/40 covered them). Expanding to NEW single-word terms unlocked 8 fresh prospects with ZERO overlap.

Term → repo counts (created:>2026-08-12): `mt4`=8, `smc`=10, `liquidity`=13, `xau`=19, `candlestick`=4, `scalping`=1, `mql5`=1, `orderflow`=10, `fibonacci`=8, `pips`=8 (noise), `gold`=149 (noise), `ict`=51 (noise — school ICT classwork, skip), `mql4`=0, `gbpusd`=0, `usdjpy`=0.

## Productive Repos

| Repo | Prospect | Email |
|------|----------|-------|
| `SpiritX12/goldbot-showcase` | Anwar Hadif | anwarhadif888@gmail.com |
| `nwachukwucaleb/SMC_Liquidity-EA` | Caleb Nwachukwu | nwachukwucaleb87@gmail.com |
| `nifty7234262-blip/Gold_Forex_Trade` | Pozhilan Asaithambi | a.pozhilan@gmail.com |
| `nutnopro/xauusd-institutional-research-system` | Nuttapat Prommon | nutnicrash@gmail.com |
| `BrunoBergamin/orderflow-platform` | Bruno Bergamin | brunoalvesbergamin@gmail.com |
| `prema607/goldpriceprediction` | Prema Jyothi | premajyothi133@gmail.com |
| `iamjusthumble/smc` | Isaac Oseianane | isaacoseianane@gmail.com |
| `Faskid404/xauusd-engine-v10.2` | Aliu Fawas | aliufawas21@gmail.com |

## Dry Holes

| Repo | Reason |
|------|--------|
| `safdarian1986/DSA_MQL5` | Codex bot `codex@local` |
| `leiyzein20/Candlestick-Master` | Cursor bot `cursoragent@cursor.com` |
| `yukdal/scalping` | "JYPark" handle, unparseable |
| `syedfaizaanfzn-bit/Z-Billionare-` | Empty repo |
| `AegisFintech/xauusd` | Org, `root@localhost.localdomain` |
| `Aj-0ly/xau-signal-webhook` | `aj@example.com` placeholder |
| `HUZAIFASAJJAD012/XAU-USD-AI-Market` | Empty repo |
| `sep3r/orderflow` | Handle + yahoo burner |
| `Peter-mutiso/gold` | Handle "Mutiso" vs email "Mtapeli" mismatch |
| `jalahsabri-design/LIQUIDITY-SCANNER` | "Jalah Sabri" borderline unparseable |
| `halldylan960/xautfm` | Random hotmail `uatbs53070273` |
| `deeschbatch-ui/SMC_scanner` | "deeschbatch" unparseable |
| `adinusantotungki-cloud/smc-bot-ut91` | Indonesian, ambiguous split |

## New Bot-Email Filters

Add to the existing bot list (qwen.ai / noreply.github.com / privaterelay.appleid.com / noreply@anthropic.com):
- `codex@local`
- `cursoragent@cursor.com`
- `root@localhost.localdomain`
- `aj@example.com` (any @example.com = placeholder)

## Name Inference Patterns

- `nwachukwucaleb87@gmail.com` → "Caleb" "Nwachukwu" (Nigerian: surname+firstname in email, reversed)
- `isaacoseianane@gmail.com` → "Isaac" "Oseianane" (Nigerian: first+surname in email, natural order)
- `aliufawas21@gmail.com` → "Aliu" "Fawas" (Nigerian first "Aliu" + surname)
- `premajyothi133@gmail.com` → "Prema" "Jyothi" (Indian first+last)
- `brunoalvesbergamin@gmail.com` + git "Bruno Alves Bergamin" → "Bruno" "Bergamin" (drop middle "Alves")
- `a.pozhilan@gmail.com` + git "Pozhilan Asaithambi" → "Pozhilan" "Asaithambi" (full git name authoritative)
- `nutnicrash@gmail.com` + profile "Nuttapat Prommon" → "Nuttapat" "Prommon" (Thai; profile name authoritative, email "nut" = Nuttapat)
- `anwarhadif888@gmail.com` + profile "Anwar" + blog "anwarhadif-portfolio.com" → "Anwar" "Hadif"

## Next-Cycle Term Rotation Candidates

`breakout`, `priceaction`, `daytrading`, `swingtrading`, `xauusd-bot`, `gold-bot`, `marketmaker`, `supply`, `demand`, `fvg`, `bostrend`, `mql5-ea`.
