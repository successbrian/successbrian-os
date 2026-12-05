# Business Credit Scout — Sep 15, 2026 Session Report

## Source Status (Confirmed Live)

| Source | Status | Detail |
|--------|--------|--------|
| Reddit | **IP-blocked (403)** | All subreddits. Permanent. |
| Twitter v2 | **401** | No bearer token. SearXNG returns Wikipedia only. |
| HN Algolia | **FULLY SATURATED** | 15+ phrase variations return 0 results. Comment content field EMPTY (separate from saturation). |
| GitHub commits | **Rate-limited** | ~10 req/min unauth. 0 valid emails from 100+ username checks. |
| HN Firebase profiles | **0.3% yield** | 300+ profiles, 1 email found (kyle@projectionlab.com via scubakid). |
| Web search | **Generic** | Wikipedia/dictionary, no forum posts or founder contacts. |

## Working Pipeline: HN Firebase About-Field Email Extraction

ONLY reliable automated method in this environment.

1. Fetch `https://hacker-news.firebaseio.com/v0/user/{username}.json`
2. Strip HTML: `re.sub(r'<[^>]+>', ' ', about)`
3. Extract emails: `re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]+', clean_about)`
4. Validate: skip noreply/support/info/contact/hello/sales/team/staff; skip bad domains (company.com, example.com, test.com, sentry.io, nextcloud.com, moodle.com, gmx.*, mailbox.*, web.de, qq.com, 163.com, protonmail.ch, tutanota.de)
5. DB check: `SELECT count(*) FROM people.emails WHERE lower(email)=lower('{email}')`
6. Insert person: `INSERT INTO people.people (...) VALUES (...) RETURNING id`
7. Extract person_id from pipe-delimited output
8. Insert email: `INSERT INTO people.emails (...) VALUES (...) ON CONFLICT DO NOTHING`

**Batch:** 30 profiles max. **Rate:** 0.2-0.3s between requests.

## Key Pitfall: HN Algolia Comment Content Empty

Algolia `tags=comment` returns hits but `content` is ALWAYS blank. Not saturation — API does not index comment text.

## Result: Sep 15 Session

- **1 prospect:** Kyle Nolan <kyle@projectionlab.com> (person_id: 290628419)
- **Source:** HN user scubakid about field
