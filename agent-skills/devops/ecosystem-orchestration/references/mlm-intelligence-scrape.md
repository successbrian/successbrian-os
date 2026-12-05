# MLM Intelligence Scrape — BehindMLM + BusinessForHome
# Established Aug 8, 2026

## The System

Full knowledge extraction from the MLM watchdog ecosystem. Two sources scraped daily, results stored in `altair.mlm_companies` and `altair.mlm_distributors`.

## Sources

- **BehindMLM** (`behindmlm.com/companies/`) — Company reviews going back to ~2010. Paginated archive. Extracts company name, status (active/collapsed/exit_scam/ponzi), founders, review URL, scam type. NLP pattern-matching detects status from article text.
- **BusinessForHome** (`businessforhome.org`) — Momentum rankings (top 20), Top Earner Hall of Fame (88+ distributors with estimated earnings). Legitimate MLM focus.

## Script

`/home/successbrian/scripts/mlm_intel_scout.py`

```bash
# Daily cron (5 pages, 50 companies)
python3 mlm_intel_scout.py --pages 5

# Deep scrape (100 pages, 1,000 companies — for initial seeding)
python3 mlm_intel_scout.py --pages 100 --behindmlm-only
```

Cron: daily at 8:30 AM CT. Polite scraping with 1.5s delay between pages.

## Status Classification

Companies are classified by NLP pattern-matching against review text:

| Status | Pattern | Example |
|--------|---------|---------|
| ponzi | "Ponzi scheme", "Ponzi", "pyramid scheme" | OneCoin, BitConnect |
| collapsed | "collapsed", "shut down", "ceased operations" | TGI AG, Goliath Ventures |
| exit_scam | "exit scam", "disappeared", "absconded" | OmegaPro |
| regulation_warning | "securities fraud warning", "FTC", "BaFin", "cease and desist" | Aurum Foundation |
| legal_action | "arrest", "indictment", "charged", "sentenced" | QNet |
| ponzi_reboot | Rebrand after collapse (ARBCORE→OneTrade, TGI AG→Trust Gold) | One Trade |
| active | No negative signals | LifeWave, Zinzino |

## Results (Aug 8, 2026)

| Status | Count |
|--------|-------|
| Active | 347 |
| Ponzi | 358 |
| Regulation Warning | 106 |
| Legal Action | 67 |
| Collapsed | 32 |
| Other (pyramid, reboot, exit scam) | 18 |
| **Total** | **928** |

500 more companies available on deeper BehindMLM pages (100+ pages of archive). BusinessForHome will add hundreds more active/legitimate companies.

## Lynked Up Case Study

Lynked Up / LGM Profit Loop was manually added after Brian shared a YouTube video. Founder: Dustin Mansell. Launched May 2026. 348 YouTube subscribers, 3 videos. lynkedup.com parked on GoDaddy. Software: "Edexa" (likely misheard as "Ajaxa"). Strategy: matched betting + MLM matrix. Status: active / matrix_mlm. Ghost launch — no public footprint, recruiting via private video links.

## Integration

Cross-references with `crypto_projects` and `crypto_influencers` for crypto-MLM overlap. New companies flagged as ponzi/scam automatically feed the `altair.event_log` with `severity='critical'`. Distributor names can be pushed to `people_unified` for enrichment.

## Pitfalls

- BehindMLM pages beyond ~50 become very stale (2010-2015 era defunct companies). Deep scrapes are useful for seed data but daily cron should focus on recent pages.
- BusinessForHome requires different scraping logic than BehindMLM — separate function in `mlm_intel_scout.py`.
- Company name deduplication is fuzzy — "One Trade" and "OneTrade" can appear as separate entries.
- Status classification by NLP is approximate. Manual review recommended for companies flagged as legal_action or ponzi.
