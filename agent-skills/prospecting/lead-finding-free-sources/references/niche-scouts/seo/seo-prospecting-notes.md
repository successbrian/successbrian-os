# SEO Lead Prospecting Notes (June 27, 2026)

## SEO Scout Mission Parameters
Target individuals and businesses asking for:
- SEO help/services
- Google ranking improvement
- Traffic increase
- SEO consultant/agency hiring
- Search engine optimization advice

## Effective Search Patterns

### Reddit Communities
- `r/SEO` - Primary source for SEO help requests
- `r/bigseo` - Professional SEO discussions
- `r/Entrepreneur`, `r/smallbusiness` - Business owners seeking SEO help
- Query patterns: "SEO agencies recommendations", "need help with SEO", "hiring SEO consultant"

### Job Boards & Freelance Platforms
- Upwork.com/hire/seo-* - SEO consultant hiring pages
- Fiverr.com/hire/search-engine-optimization-seo - SEO services marketplace
- LinkedIn.com/services/seo-consultants - LinkedIn SEO consultant directory
- Freelancer.com - SEO project postings (some expose contact info)

### SEO Forums (Working)
- SEOMastering.com/seo-forum/ - Has working sitemaps, exposes basic member info
- LocalSearchForum.com/ - XenForo-based, structured HTML

### SEO Forums (Blocked)
- BlackHatWorld - Often returns Cloudflare "Attention Required" page
- Reddit search - Can timeout on broad queries

## SEO Lead Archetypes Found

| Archetype | Sources | Contact Pattern |
|-----------|---------|-----------------|
| Cleaning services | r/SEO "local business" posts | Business emails common |
| E-commerce owners | Freelancer.com, Upwork | Often have contact forms, sometimes emails |
| Local service providers | Reddit, LocalSearchForum | Seeking local SEO specialists |
| Tech startups | r/Entrepreneur, LinkedIn | Often founders seeking SEO help |
| Healthcare providers | Health-focused SEO posts | Usually have business emails |
| Legal services | Professional directories | Attorney emails on firm websites |

## Web Search Limitations

### Timeouts Encountered
- Broad queries with many operators trigger DuckDuckGo timeouts
- Example: `"SEO help needed" "SEO consultant" "ranking"` with multiple terms
- Workaround: Use simpler, more targeted queries

### Working Query Patterns
```
site:reddit.com intitle:help intitle:seo
"SEO consultant" OR "SEO expert" "hiring"
"SEO services needed" "business"
site:linkedin.com "SEO consultant" "available"
```

## Database Insertion Pattern (people_unified)

### Critical: ID Sequence Must Be Explicit
The `people.people` table requires explicit ID handling:

```sql
-- Check current max ID first
SELECT MAX(id) FROM people.people;

-- Then insert with explicit ID
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (NEXT_AVAILABLE_ID, 'First', 'Last', 'seo-scout', ARRAY['seo'], 'new');

-- Get the ID for email insert
SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;

-- Insert email
INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'email', 'seo-scout') ON CONFLICT DO NOTHING;
```

### Connection Pattern for Cron Jobs
```bash
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SQL"
```

## SEO Prospect Quality Indicators

**High-value signals:**
- Explicit budget mentions ($500-$1000+/month)
- Specific location mentions (Tucson, Arizona; local SEO)
- Industry specifics (cleaning, legal, healthcare, e-commerce)
- "Looking for agency/consultant" language

**Common SEO pain points:**
- "My business cannot support $500-$1000+ per month"
- "Signed up with SEO company, nightmare so far"
- "Need help ranking on Google"
- "Want to learn SEO myself" (self-education seekers)

## Scout Rotation Strategy

For a 2-hour cycle:
1. Search Reddit r/SEO for "recommendations", "help", "agency" posts
2. Check freelance platforms for new SEO job postings
3. Query SEOMastering forum sitemap
4. Search LinkedIn for "SEO consultant" and "available" combinations
5. Extract 5-10 qualified prospects (real names + emails when available)