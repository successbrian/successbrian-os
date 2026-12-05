# Mature Niche GitHub Mining — Sep 17 2026 Session Detail

## Context
- DB had 3,439 existing `forex-scout` entries — mature niche (3000+ threshold)
- HN Algolia broad searches across 15 queries returned only 4 unique founders total
- HN founder → GitHub commit extraction yielded only 1 qualified prospect, already in DB
- Conclusion: HN broad search is not worth the API budget for mature forex niche

## Proven GitHub Topic Queries (Sep 17 2026)
1. `topic:forex stars:10..100`
2. `topic:algotrading stars:10..100`
3. `topic:metatrader stars:10..100`
4. `topic:mql5 stars:10..100`
5. `topic:trading stars:10..100`
6. `topic:crypto stars:10..100`
7. `language:go topic:forex stars:10..100`
8. `language:python topic:forex stars:10..100`
9. `topic:quantitative-trading stars:10..100`

## Extraction Pattern
- GitHub Search API → clone top 5 repos per query (`--depth 50`) → `git log --all --format='%an|%ae'` → parse emails → quality filter → DO-block insert
- 92 repos processed across 10 queries → 11 unique prospects found
- 10 of 11 were already in DB (email dedup worked)
- 1 new prospect inserted

## Key Findings
- Mature forex niche is dominated by employed professionals (company emails) rather than personal Gmail accounts
- GitHub repo mining is the PRIMARY source for mature niches; HN broad search is a poor signal
- DB dedup via email-based checks (not name-based) is essential — 10/11 prospects already existed
- Rate limiting on GitHub API is real; direct clone (zero API cost) is the fallback
- Scam filtering is mandatory (e.g., `MT5-SMC-trading-bot`, `Polymarket-betting-bot`)

## Pitfalls to Avoid
- Do NOT start with HN broad search for mature niches — wastes API budget
- Do NOT rely on HN user API for names — it returns empty `name` fields
- Do NOT use name-based DB dedup — email-based dedup is reliable
- Do NOT skip rate limit checks — GitHub API can return 403
- Do NOT assume all prospects in DB are duplicates — check actual email matches

## Verification
- After insert, verify with `SELECT COUNT(*) FROM people.people WHERE source='forex-scout'`
- After insert, verify with `SELECT first_name,last_name,email FROM people.people WHERE source='forex-scout' ORDER BY id DESC LIMIT 10`
