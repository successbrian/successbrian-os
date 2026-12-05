# Fresh-Category Sweep — Sep 19 2026

## Context
Existing crypto-scout repo bank (3,506 leads) fully saturated. GitHub Search API returned spam for fresh repo discovery (0-7★ random repos across 4 queries). Pivoted to direct clone of known large repos in adjacent categories.

## Repos Swept

| Repo | Stars | Category | Unique Contributors | Net-New |
|------|-------|----------|-------------------|---------|
| blockscout/blockscout | 4701★ | Blockchain explorer | 118 | 146 |
| ProjectOpenSea/seaport | 2254★ | NFT marketplace | 43 | (cross-deduped) |

## Technique
`git clone --filter=blob:none --no-checkout` then `git log --all --format='%an|%ae'` for ALL historical contributors. Dedup via email IN-clause against people.emails. Insert per user's pattern.

## Results
- 160 unique contributors across 2 repos
- 146 net-new (not in DB)
- 10 inserted (capped at 10 per cycle)
- Quality: 7/10 (2 Alexander Kolotov transliteration variants, 1 mail.ru provider)

## Key Finding
**GitHub Search API for crypto fresh repos returns spam.** When existing repos are saturated, manually curate large known ecosystem repos in adjacent categories (blockchain explorers, NFT marketplaces, DAO tooling, wallet infrastructure) rather than relying on automated search.

## Verified Insert SQL Pattern
```sql
INSERT INTO people.people (first_name, last_name, source, tags, status, primary_email)
VALUES ('Victor', 'Baranov', 'crypto-scout', ARRAY['crypto'], 'new', 'baranov.viktor.27@gmail.com')
RETURNING id;
INSERT INTO people.emails (person_id, email, source)
VALUES (290771956, 'baranov.viktor.27@gmail.com', 'crypto-scout') ON CONFLICT DO NOTHING;
```