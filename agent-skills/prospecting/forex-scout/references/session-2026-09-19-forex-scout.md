# Forex Scout Session — Sep 19 2026

## Results (Run 1 — Early Session, IDs 290669319-290669324)
- **6 NEW prospects**: DB 3,510 → 3,516
- 25 repo clones → 322 raw contacts → 12 net-new after dedup (1.9% rate)
- All 6 verified via JOIN query

## Results (Run 2 — Late Session, IDs 290715792-290715805)
- **14 net-new prospects**, 16 email records
- DB: 3,552 → 3,566 people (+14), 3,491 → 3,507 emails (+16)
- 28 raw candidates → 12 already in DB → 14 inserted (1.8% raw-to-insert rate)
- Rejected: "Palimpsest Maintainer" (role name)
- Already in DB (deduped): Yijia Xiao (TauricResearch/TradingAgents)

## New Prospects — Run 2 (14 people, 16 emails)

### HKUDS/Vibe-Trading (6)
- Haozhe Wu — haozhe_wu@connect.hku.hk (+ esperanza_utyjs@angelic.com)
- Chandan Kumar — cml.codes@gmail.com
- Ashutosh Singh — ashutosh.rampus@gmail.com
- Emad Karimi — emad.k50000@gmail.com
- Iago Pueyo — iago.pueyo99@gmail.com

### mementum/backtrader (6)
- Игорь Чечет — ichechet@mail.ru
- Surendra Kumar — skkarwasra02@gmail.com
- Vlad Dovlekaev — vladisld.dev@gmail.com (+ vladisld@gmail.com)
- Rafael Thomazi Gonzalez — rthomazigonzalez@gmail.com
- Dominik Grygiel — dominik.grygiel@gmail.com
- Kenneth Jorgensen — kennethjor@gmail.com

### OpenBB-finance/OpenBB (3)
- Jitendra Chamoli — jitendrachamoli@gmail.com
- Theodore Aptekarev — aptekarev@gmail.com

### Lumiwealth/lumibot (3)
- Andrew Manetakis — amanetakis@gmail.com
- Tony Gutierrez — tony.gutierrez@bluefletch.com
- Corneliu Maftuleac — cornel@bigdatafed.com

### wilsonfreitas/awesome-quant (1)
- Yevhen Maksymenko — siemenspromaster@gmail.com

## Source Yields (Both Runs Combined)
| Source | Results |
|--------|---------|
| Reddit r/Forex | DEAD (Cloudflare 403) |
| Twitter/X | DEAD (301 → login wall 401) |
| YouTube | DEAD (JS-walled) |
| HN Algolia broad search | 15 queries → 168 founders (Run 2) |
| GitHub topic search | 8 topics → 69 repos (Run 2) |
| GitHub HN founder profiles | 10 checked → 1 with 23 repos (Run 2) |
| Repo clones (depth 50) | 19 repos → 28 candidates (Run 2) |
| iTunes Podcast RSS | Skipped (saturated) |

## Key Findings
1. **Mature niche benchmark validated**: 1.9% (Run 1) and 1.8% (Run 2) raw-to-insert at DB 3,500+. GitHub clone = primary yield source. HN yields 0 emails consistently.
2. **HN broad search = name-discovery feed**: 168 founders from 15 queries → GitHub commit email extraction → 14 net-new. Strong conversion chain for mature niches.
3. **HN API empty names PERSISTENT**: Confirmed empty across 5+ sessions (Sep 16-20+).
4. **GitHub Accept header quirk**: Custom Accept header caused 403 on topic search; User-Agent only works.
5. **Platform death structural**: Reddit 403, Twitter 401, YouTube JS-walled — all confirmed across both runs.
6. **DB dedup effective**: 96%+ duplicate rates at mature scale expected.

## DB State After Both Runs
- people.people (forex-scout): 3,566
- people.emails (forex-scout): 3,507
- Run 1 max ID: 290669324; Run 2 max ID: 290715805
