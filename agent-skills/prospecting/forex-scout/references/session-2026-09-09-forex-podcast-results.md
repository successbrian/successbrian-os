# Forex Scout Podcast RSS Results — Sep 9, 2026

## Session Overview
Ran forex-scout with Show HN pivot to podcast RSS. Show HN yielded 0 net-new prospects (DB currency confirmed). Pivoted to Apple Podcasts `<itunes:owner>` email extraction.

## Working Source
✅ **Apple Podcasts RSS `<itunes:owner>`**: Primary verified source. All other platforms blocked:
- ❌ Reddit r/Forex: Cloudflare JS challenge / 403
- ❌ Twitter/X: 401 login wall
- ❌ YouTube (web): HTML structure changed Aug 28
- ❌ Quora: Cloudflare JS challenge

## Search Terms and Yields
| Term | Personal-Owner Prospects | DNS-Resolved |
|------|-------------------------|--------------|
| `forex trading` | 8 | 7 |
| `fx trading` | 1 | 1 |
| `currency trading` | 3 | 2 |
| `forex strategy` | 5 | 5 |
| `forex analysis` | 1 | 1 |
| `defi crypto` | 5 | 5 |

**Total unique prospects across all terms: 23** (21 DNS-resolved)

## Inserted Prospects (4 new in this run)
| First Name | Last Name | Email | Search Term | Person ID |
|------------|-----------|-------|-------------|-----------|
| Next | Crypto | cifra1902@gmail.com | defi crypto | 288842568 |
| Crypto | Vista | jessec@cryptovista.com | defi crypto | 288842569 |
| ICODA | Marketing | mak@icoda.io | defi crypto | 288842570 |
| Tony | Drake | graapps33@yahoo.com | forex trading | 288842571 |

## 3-Call Insertion Pattern Verified
All inserts used the exact pattern requested by user:
1. `INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES ('Fn','Ln','forex-scout',ARRAY['forex'],'new');`
2. `SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='forex-scout' LIMIT 1;`
3. `INSERT INTO people.emails (person_id,email,source) VALUES (ID,'e','forex-scout') ON CONFLICT DO NOTHING;`

All 4 inserts completed with `INSERT 0 1` outcomes. DB total after run: 3,235 `people.people` rows with `source='forex-scout'`.

## DB State After This Run
- `people.people` with `source='forex-scout'`: 3,235 rows
- `people.emails` with `source='forex-scout'`: 3,287 rows
- No duplicate-email conflicts due to `ON CONFLICT DO NOTHING`

## Key Takeaway
When Show HN yields 0 net-new prospects (DB currency), immediately pivot to podcast RSS prospecting via Apple Podcasts `<itunes:owner>` emails. The system remains productive and current. Per-session verification confirms the 3-call insertion pattern executes without errors or duplicate conflicts.