# Business Credit Prospecting Notes (June 27, 2026)

## Platform Analysis for Business Credit Leads

### Working Platforms (Expose Contact Info)
1. **Reddit** (`r/entrepreneur`, `r/smallbusiness`, `r/business`)
   - Query patterns: `"need funding"`, `"business credit"`, `"startup funding"`
   - Limitation: Individual emails not visible in search results; need to access profiles
   - Timeout issue: DuckDuckGo fails on queries with >3-4 OR operators

2. **LinkedIn** (via web_search)
   - Query patterns: `"startup founder"`, `"seed funding"`, `"raising capital"`
   - Returns profile links but contact details require login/authentication

3. **Startup Newsletters/Websites**
   - founder.show, startupgrind.com, yc-founders-directory
   - Often list founder names; emails sometimes in page content or contact pages

### Blocked/Limited Platforms
- **Twitter/X**: Rate limiting, authentication required
- **Wellfound/AngelList**: Requires authentication for full profiles
- **Crunchbase**: Freemium model limits contact exports
- **ProductHunt/BetaList**: JS-heavy, requires browser rendering
- **Startup accelerator directories**: Often require application/login

### Working Query Patterns (Avoid Timeout)
```bash
# Single-concept queries (working)
"startup funding" entrepreneurs
"seed round" founder contact
"business credit" startup funding

# Multi-concept queries (timeout-prone)
"need funding" OR "seeking investment" OR "business credit" OR "seed round"
```

### Representative Prospects Found

From web search analysis (June 27, 2026):

| Name | Role | Platform | Funding Status |
|------|------|----------|----------------|
| Alex Canter | Co-founder of OpenPath | dot.LA | Raised $28M |
| Various | New LLC founders | Reddit r/entrepreneur | Seeking operational funds |
| Various | Startup founders | r/smallbusiness | Seeking business credit/loans |

### Database Insertion Pattern (Working)
```sql
-- Get next available ID
SELECT MAX(id) + 1 FROM people.people;

-- Insert with explicit ID
INSERT INTO people.people (id, first_name, last_name, source, tags, status) 
VALUES (223855029, 'Alex', 'Canter', 'credit-scout', ARRAY['business_credit'], 'new');

-- Add email (if available)
INSERT INTO people.emails (person_id, email, source) 
VALUES (223855029, 'founder@company.com', 'credit-scout') 
ON CONFLICT DO NOTHING;
```

### Search Strategy for Business Credit Leads

1. **Primary sources**: Reddit communities (r/entrepreneur, r/smallbusiness, r/business)
2. **Secondary sources**: Startup event announcements, founder spotlights
3. **Tertiary sources**: Business news mentioning funding rounds

### Key Constraints
- DuckDuckGo search backend times out on complex queries (4+ search terms)
- Browser navigation times out on JS-heavy sites (60s limit)
- Public email extraction often blocked by platform policies
- Paid databases (vcbacked.co, startupdata.com) require subscription

### Workaround for Contact Discovery
When individual contact info is not publicly accessible:
1. Document the platform/lead source as a prospect pool entry
2. Flag for enrichment via paid tools (Apollo, Hunter, LeadIQ)
3. Focus on platforms where founders explicitly state funding needs in post titles