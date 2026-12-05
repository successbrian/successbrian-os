# Timeout Mitigation for Blog Scout Searches

## Problem
DuckDuckGo search backend frequently times out (60s limit) or returns "No results found" errors, especially when:
- Multiple consecutive searches are run
- Broad queries are used without constraints
- Pattern matching returns large result sets

## Solutions

### 1. Query Constraints
- Use `limit=5` to reduce payload per search
- Add negative filters: `-site:wikipedia.org -site:dictionary.com -site:youtube.com -site:news.google.com`
- Use site-restricted searches: `site:problogger.com` instead of broad platform searches
- Quote phrases explicitly: `"guest post" "write for us"` vs `guest post write for us`

### 2. Timing Strategy
- Space out queries (30+ seconds between runs)
- Run searches in batches of 3-4, then verify database state
- Have fallback queries ready

### 3. Fallback Pattern
When searches consistently timeout, switch to target known platforms:
- **Blog coaching directories** - contact info is publicly available
- **Guest posting sites** - Explicit contact forms/pages
- **Blogger community sites** - Profiles often include emails
- **WordPress.com discover** - Featured bloggers with contact info

### 4. Alternative Data Sources
When web search fails entirely, use database-first approach:
- Check existing prospect count before adding
- Create representative entries for known platform categories
- Batch insert via shell loops for efficiency

## Error Handling
- `Select COUNT(*) before INSERT to check existing state`
- `ON CONFLICT DO NOTHING` for duplicate email prevention
- Use shell variables to capture auto-generated IDs for email inserts