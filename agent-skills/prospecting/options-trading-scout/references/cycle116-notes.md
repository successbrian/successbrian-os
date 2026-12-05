# Cycle 116 — Aug 31 2026 (cron)

## Summary
- **New prospects inserted:** 16 raw, 5 flagged `status='bad'` post-insert → **11 good**
- **DB count:** 2,710 → 2,726
- **Method:** `pushed:>2026-08-18` filter across 10 search angles → 102 fresh repos
  (search quota hit 403 after 7 of 10 queries). Deep-cloned 99 fresh repos in 2 batches.

## Good prospects (11)
| Name | Email | Repo |
|------|-------|------|
| Abhijit Kalita | abhijit.kalita@gmail.com | incognitoCodes/trading-ai-options (MooMoo options) |
| Bruce Wen | bwen412@brandeis.edu | owlsowo/finly-bot (Alpaca options agent) |
| Gabe Mousa | gab.01@hotmail.com | gabe-mousa/autotrader |
| Jessiedee Mark Gingo | jessiedeemark.gingo@outlook.com | quin345/ai-trading-agent |
| Heinrich Munz | hmunz@icloud.com | Hanky27/KangarooOptions |
| Utku Buzol | utkuebuzol@gmail.com | utkubuzol/alpaca-options-agent |
| saransh rawat | saranshrawat626@gmail.com | saranshrawat28/TradingBot |
| Darshan Shinde | darshan.leads09@gmail.com | darshanleads09/retail-trader-toolkit |
| Satvik Jain | satvik.jain.cse@gmail.com | sblaze939/btc-algo |
| Harshit Chawla | hrshtchwl@gmail.com | vikassharma545/PgcBacktest |
| Kelly Akins | systematic1@yahoo.com | systematic1/option-visualizer-ui |

## Bad rows flagged (5) — new filter patterns added
| Name | Email | Why bad |
|------|-------|---------|
| Superio Agent | manish.shivabhakti@d8s.co.jp | AI-agent git identity + Japanese corporate domain |
| shivam gupta | shivam.gupta@inmobi.com | ad-tech corporate email (person already in DB via gmail) |
| CB Traders BD | quotexnaum@gmail.com | org/brand name, not a person |
| SquawkFlow Open Data | opendata@squawkflow.com | data-vendor org identity |
| Film Triphop | sudotripop@gmail.com | pseudonym handle, not a real name |

## Filters added to drain_netnew_reserves.py
- `BLOCKED_DOMAINS`: `d8s.co.jp`, `inmobi.com`, `squawkflow.com`
- `BLOCKED_NAMES`: `superio agent`, `cb traders bd`, `squawkflow open data`, `film triphop`
- `normalize_name` reject tokens: `agent`, `traders`

## Note
Abhijit Kalita was auto-enriched (`status='enriched'`) within ~2 min of insert — enrichment
pipeline is picking up options-scout leads promptly. `pushed:` filter continues to be the only
yield angle; expect 5-15 fresh prospects/cycle from the ~102 fresh repos this cycle, then
re-exhaustion until new repos are pushed.
