# Blog Scout — Round 2: Content Creator Queries (Aug 6, 2026)

## Key Finding

Queries targeting **specific blog platforms** (Ghost CMS) and **creator roles** (content creator, newsletter writer, solopreneur) surface people who actively run blogs, not just people who built blog-related tooling.

**Result:** 100% blog-owner leads (4/4 had personal blog URLs) vs Round 1's ~50%.

## Effective Queries

```bash
# Content creators with personal blogs
curl -s "https://api.github.com/search/repositories?q=content+creator+blog+personal+website&sort=updated&per_page=8"

# Newsletter writers (Substack/Ghost/etc)
curl -s "https://api.github.com/search/repositories?q=newsletter+blog+OR+substack+writer&sort=updated&per_page=8"

# Ghost CMS — people running their own Ghost blogs
curl -s "https://api.github.com/search/repositories?q=ghost+blog+theme+OR+ghost+cms+custom&sort=updated&per_page=8"

# Indie bloggers / solopreneur blogs
curl -s "https://api.github.com/search/repositories?q=personal+blog+indie+OR+solopreneur+blog&sort=updated&per_page=8"

# SEO + content marketing blog tools
curl -s "https://api.github.com/search/repositories?q=SEO+blog+OR+content+marketing+blog+tool&sort=updated&per_page=8"

# Dev blogs / engineering blogs
curl -s "https://api.github.com/search/repositories?q=devblog+OR+engineering+blog+personal&sort=updated&per_page=8"
```

## Yield (Aug 6)

- 2 rounds, 6 query groups, 46 repos scanned
- 14 leads total (10 from Round 1 + 4 from Round 2)
- Round 2 hit rate: 4 leads / 6 query groups, all blog owners

## Strategy

Always run **both round types** for blog scouting:
1. **Tooling queries** (Round 1) — broad, high volume, lower precision (~50% blog owners)
2. **Creator queries** (Round 2) — narrow, lower volume, high precision (~100% blog owners)

## Batch INSERT Pitfall — psql Heredocs

When inserting multiple rows via psql heredoc, `unnest(ARRAY[...])` fails:

```sql
-- ❌ FAILS: syntax error at or near "("
INSERT INTO people.people (id, first_name, last_name, source, tags, status)
SELECT nextval('people.people_id_seq'), first_name, last_name, 'blog-scout', ARRAY['blogger'], 'new'
FROM unnest(ARRAY[
  ('Ankush','Choudhary Johal'),
  ('Connor','Scott')
]) AS t(first_name, last_name);
```

Use `FROM (VALUES ...)` instead:

```sql
-- ✅ WORKS
INSERT INTO people.people (id, first_name, last_name, source, tags, status)
SELECT nextval('people.people_id_seq'), v.first_name, v.last_name, 'blog-scout', ARRAY['blogger'], 'new'
FROM (VALUES 
  ('Ankush','Choudhary Johal'),
  ('Connor','Scott')
) AS v(first_name, last_name)
ON CONFLICT DO NOTHING
RETURNING id, first_name, last_name;
```

The `VALUES` form is also cleaner for psql heredocs since it doesn't require array type casting.
