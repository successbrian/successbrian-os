# Sep 15, 2026 Forex Scout Session

## Summary
12 total prospects discovered (6 new inserts + 6 already in DB). Sources: Show HN via HN Algolia API (primary), GitHub clone email extraction, YouTube browser-rendered contact pages.

## New Inserts (6) — Verified via JOIN
| DB ID | Name | Email | Source |
|-------|------|-------|--------|
| 290628351 | Roman | Snitko | github.com/snitko/currency-rate |
| 290628352 | Artem | Rashev | github.com/snitko/currency-rate |
| 290628353 | Artem | Harmaty | github.com/snitko/currency-rate |
| 290628354 | Piotr | Migdal | github.com/stared/currex |
| 290628355 | Konstantinos | Petridis | github.com/kpetridis24/lobsim |
| 290628356 | Maxim | Kachurovskiy | github.com/kachurovskiy/stratcraft |

## Already in DB (6 found during this session)
| DB ID | Name | Email | Source |
|-------|------|-------|--------|
| 288020106 | Alexandr | Savinov | github.com/asavinov/intelligent-trading-bot |
| 288020185 | Mihai | Bunea | github.com/aquarians/Public |
| 288414488 | Daniel | Ruskin | github.com/NeuralKnot/algo-trading-pipeline |
| 290551597 | Gold | Hogan | (existing) |
| 290552184 | Finn | Lancaster | (existing) |
| 290551588 | Rohit | Syed | (existing) |

## Sources Validated

### Tier One Trading (Direct Website — NEW)
- Contact page: https://tieronetrading.com/contact/
- Yields 2 named personal contacts: Jason Graystone, Akil Stokes

### HN Algolia API (Show HN — PRIMARY)
- Confirmed working as primary source when GitHub 2018 windows are exhausted
- Best queries: Show HN: algo trading, Show HN: trading, Show HN: forex

### GitHub Repos — High-Yield Discoveries
- snitko/currency-rate: 3 new prospects
- stared/currex: 1 new prospect (Piotr Migdal)
- kpetridis24/lobsim: 1 new prospect (Konstantinos Petridis)
- kachurovskiy/stratcraft: 1 new prospect (Maxim Kachurovskiy)

## Technical Notes
- Python execution in cron: write_file → terminal('python3 /tmp/script.py') pattern confirmed working
- 3-call pattern: Verified with PID variable capture (not literal 'ID')
- Dedup: Email-based via people.emails indexed lookup is fast and reliable
- JeaFx (jeafx.com): Owner is James (homepage heading), email behind Cloudflare protection

## DB State
- Before: 3,359 forex-scout records
- After: 3,365 forex-scout records (6 new inserts)
