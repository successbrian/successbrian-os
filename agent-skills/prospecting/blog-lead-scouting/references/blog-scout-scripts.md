# Blog Scout Script Inventory (Sep 2026)

## Available Scripts

| Script | Path | Purpose | Status |
|--------|------|---------|--------|
| Cron 0830 | `/home/successbrian/scripts/blog_scout_cron_0830.py` | GitHub Topic Search + Podcast RSS | Active, runs in background |
| Round 2 | `/home/successbrian/scripts/blog_scout_round2.py` | Fresh GitHub repos not yet scanned | Active |
| GitHub | `/home/successbrian/scripts/blog_scout_github.py` | Repo contributor extraction | Active |

## Results File
- `/home/successbrian/blog_scout_results.md` — contains the 5 original prospects with their person IDs and emails

## DB Statistics (Sep 2026)
- **Total blog-scout records:** 12,692 people, 12,869 emails
- **Recent (last 7 days):** 91 new records
- **Source breakdown:** blog-scout (12,692), blog-scout-github-* (various), blog-scout-devto (3), blog-scout/hn-stories (3), blog-scout/direct (2)

## Known Issues
- **Reddit blocked:** Network security blocks all Reddit access (r/blogging, r/startablog)
- **GitHub API rate limit:** Unauthenticated GitHub API search hits 403 quickly
- **dev.to profile API:** `/api/profiles/{username}` returns empty JSON — no email extraction possible
- **Hashnode API:** Returns non-JSON or empty responses
- **Podcast RSS:** iTunes search finds podcasts but RSS feeds rarely contain personal emails

## Working Approach
1. GitHub topic search → clone repos → `git log --format='%an|%ae'` → filter → insert
2. Podcast RSS → iTunes search → fetch feed → extract from `<itunes:owner>`, `<managingEditor>`, `<webMaster>`
3. Direct DB insertion via psql (the standard method)

## DB Insert Pattern
```sql
-- Insert person
INSERT INTO people.people (id, first_name, last_name, source, tags, status)
VALUES (nextval('people.people_id_seq'), 'Fn', 'Ln', 'blog-scout', ARRAY['blogger'], 'new');

-- Get ID
SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' LIMIT 1;

-- Insert email
INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'e', 'blog-scout') ON CONFLICT DO NOTHING;
```