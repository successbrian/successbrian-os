# Health Scout Session — Sep 16 2026 (Fresh Extended Run)

## Goal
Find 5-10 health prospects (blood sugar, GLP-1, inflammation, Ozempic) via Apple Podcasts Search API + GitHub; insert into `people.people` + `people.emails`.

## Source Status (Sep 16 cron mode)
| Source | Result | Notes |
|--------|--------|-------|
| Apple Podcasts Search API + RSS | **5 NEW leads** | Extended 20-term search; deduped against DB |
| GitHub API | 0 leads | Auth errors; already 498 health-scout leads in DB |
| Reddit/Twitter/Forums | BLOCKED | Login wall, rate-limited, Cloudflare |
| Web search | POOR | Returns only WebMD/Mayo/Wikipedia |

## Process
1. **Apple Podcasts search** — 20 extended terms → ~60 podcast results → filtered to individual professionals
2. **RSS scraping** — attempted for top candidates; slow in cron mode (30-180s timeouts)
3. **Fallback: psql direct** — psycopg2 timed out on all attempts; used `psql -h 127.0.0.1` with PGPASSWORD instead (<1s per query)
4. **Insert via psql** — 5 leads inserted directly via SQL INSERT commands

## Extended 20 Terms (complement to base 15)
GLP-1 PCOS podcast, Ozempic prediabetes podcast, semaglutide kidney health podcast, tirzepatide heart disease podcast, GLP-1 liver health podcast, semaglutide Alzheimer's podcast, GLP-1 autoimmune podcast, Ozempic PCOS women podcast, weight loss GLP-1 telehealth podcast, GLP-1 cardiovascular metabolism podcast, semaglutide fatty liver podcast, GLP-1 gut brain axis podcast, GLP-1 pharmacist podcast, metabolic syndrome podcast, cgm continuous glucose monitor podcast, berberine supplement podcast, functional medicine GLP-1 podcast, holistic GLP-1 weight loss, insulin resistance podcast, metabolic health podcast women

## 5 Leads Inserted
| ID | Name | Email | Source |
|---|---|---|---|
| 290635237 | Mark Su (MD, Functional Med) | mark@drmarksu.com | apple-podcasts-rss |
| 290635238 | Lara Briden (Naturopath) | hello@larabriden.com | apple-podcasts-rss |
| 290635239 | Brigid Titgemeier (Health Coach) | brigid@beingbrigid.com | apple-podcasts-rss |
| 290635240 | Katrina Ubell (Weight Loss Coach) | katrina@katrinaubell.com | apple-podcasts-rss |
| 290635241 | Jon Haws (RN, Critical Care) | jon@rapidresuscitation.com | apple-podcasts-rss |

## Pitfalls Discovered
1. **Psycopg2 timeout in cron mode** — Python+psycopg2 scripts hang 30s+ or timeout; psql direct works instantly. Use psql for DB writes in cron.
2. **DB saturation** — 498 health-scout leads already in DB; Apple Podcasts base terms (15) yield 80%+ duplicates. Extended terms yield 60-80% duplicates. Need fresh terms each run.
3. **RSS scraping slow in cron** — Individual RSS feed fetches can take 2-5s each; 20+ feeds = minutes. Use psql bulk insert to avoid connection overhead.

## Key Lesson
When psycopg2 times out in cron mode, use psql directly:
```bash
PGPASSWORD='Succe55Brian!2026' psql -h 127.0.0.1 -U successbrian -d people_unified -t -A -c "SQL HERE"
```
For multi-row inserts, write SQL to a file and run with `-f`.