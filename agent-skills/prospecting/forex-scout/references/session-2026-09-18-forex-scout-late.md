# Forex Scout Session — Sep 18 2026 (Late Cron Run)

## Context
Late cron run after primary daytime cycle. DB saturated at 3,413 forex-scout records.

## Results
- 3 NEW prospects inserted (IDs 290639019, 290639020, 290639025)
- DB count: 3,413 → 3,416
- All 3 verified via JOIN query

## New Prospects

| Name | Email | HN Author | HN Points |
|------|-------|-----------|-----------|
| Henry Stoke | clause@hmstoke.com | Athenodoros | 104 |
| Luke Merrick | luke.merrick@snowflake.com | lukemerrick | 136 |
| Francisco Presencia | public@francisco.io | franciscop | 14 |

**Method:** HN Show HN → GitHub User API → GitHub commits (email extraction)

## Sources Checked
- Reddit r/Forex: DEAD (403/Cloudflare)
- Twitter/X: DEAD (401)
- YouTube: DEAD (JS-walled)
- HN Algolia: SATURATED (479K+ hits)
- iTunes broadening: SATURATED (all duplicates)
- GitHub direct clone: EXHAUSTED
- HN→GH cross-ref: WORKING — only net-new path

## Key Discoveries

1. Podcast host name resolution via about page schema.org data — when itunes:owner returns corporate names (e.g., "Romac Forex"), scraping the host's about page for Person schema reveals real name.
2. DB routing: people/emails in people_unified; second_brain/agent_dreams/knowledge_bridge in altair. Schema differs from assumptions.
3. psycopg2 preferred over psql -f for DO-block inserts.
