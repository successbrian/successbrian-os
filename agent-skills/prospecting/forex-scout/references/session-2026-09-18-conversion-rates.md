# Forex Scout Sep 18 Session — Conversion Data

Session date: ~Sep 17-18, 2026. DB size at start: 3,457 people / 3,206 emails.

## Source Conversion Rates

| Source Stage | Volume | New Prospects | Conversion Rate |
|---|---|---|---|
| HN broad search (8 queries) → unique founders | 43 | 0 direct (all HN about-field emails already in DB) | 0% direct |
| HN founders → GitHub commit extraction | 43 | 6 (Christopher Böhm, Kam Leung, Ira Sigman, Filip Suba, Vu Hoang Anh, Robert Tidball) | 14% |
| GitHub topic search (4 queries) → repos | 18 repos | 8 quality candidates after dedup | 44% repo→candidate |
| GitHub repo clone → quality insert | 8 cloned | 6 new (2 were duplicates) | 75% clone→insert |
| **Combined HN+GitHub** | — | **12 total new** | — |

## Key Observations

- HN broad searches yielded 0 net-new via HN about-field (all 3 found emails already in DB)
- BUT HN broad searches yielded 6 new prospects via GitHub commit extraction (14% conversion)
- GitHub topic search was highly productive: 44% repo→candidate, 75% clone→insert
- Platform status confirmed: Reddit (HTML theme page, not JSON), Twitter (401), YouTube (404) — all dead
- Top repos by stars: `feram18/led-stock-ticker` (100★), `crazzyghost/alphavantage-java` (100★), `zeta-zetra/code` (100★)
- DB after session: 3,469 people (+12), 3,224 emails (+18)

## Source Hierarchy Confirmed for MATURE Niche

1. HN broad search → name discovery feed → GitHub commit extraction (14% conversion)
2. GitHub topic search + direct clone → quality email extraction (33% conversion)
3. HN about-field emails → already saturated (0 net-new)
4. Reddit/Twitter/YouTube → dead (0 yield)
