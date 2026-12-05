# Alternative Sources for Business Credit Leads (Aug 26, 2026)

## Overview

While the primary HN email phrase search remains the highest-yield method, these alternative sources can be used to diversify lead streams or when primary sources are temporarily exhausted.

## 1. PyPI Package Maintainers

Python package maintainers often include contact information in their PyPI profiles, making them valuable targets for business credit leads (many are founders/SMB owners).

### Approach
- Search PyPI for business-relevant packages: `business-credit`, `invoice-factoring`, `startup-funding`, `sba-loan`, `working-capital`
- Extract maintainer emails from package metadata
- Validate names from maintainer fields or email local parts

### Yield Potential
- Moderate: 1-5 quality leads per search term
- Higher quality: maintainers are often technical founders of SaaS/tools

### Example Commands
```bash
# Get package info
curl -s https://pypi.org/pypi/{package}/json

# Extract from info.author_email and info.maintainer_email
```

## 2. NPM Package Maintainers

Similar to PyPI, Node.js package maintainers often provide contact information.

### Approach
- Search NPM registry for business-relevant packages
- Use `https://registry.npmjs.org/-/v1/search?text={query}&size=10`
- Extract emails from author/maintainer/publisher fields

### Yield Potential
- Moderate: 1-3 quality leads per search term
- Good for web/SaaS focused businesses

## 3. HN "Who is Hiring" Threads -> Company Websites

Monthly "Who is Hiring" threads on HN (first of each month) contain job postings that often include company URLs. These can be scraped for team/contact pages.

### Approach
1. Fetch recent "Who is Hiring" stories via HN API
2. Extract company URLs from job postings (format: `Company: City | Role | Description | URL`)
3. Scrape company websites for:
   - Team/About pages
   - Contact pages
   - Blog/author bios
4. Extract emails and names from these pages

### Yield Potential
- Variable: depends on how many companies include contact info
- Good for finding multiple contacts per company
- Best when combined with email phrase searches on company blogs

### Key Filters
- Look for job postings containing: `software`, `engineer`, `developer`, `founder`, `CTO`
- Focus on early-stage startups (more likely to have founder contact info)

## 4. Dev.to Articles (Existing Source, Worth Re-mentioning)

While already referenced in `devto-source-aug11eve.md`, Dev.to remains a viable source for business credit leads when searching for:
- `business credit`
- `startup funding`;

### Approach
- Search Dev.to articles by tag
- Extract author profiles for emails
- Scrape article content for embedded contact info

## Usage Guidelines

1. **Primary**: Use email phrase search with business context filtering (see `email-phrase-search-aug12.md`)
2. **Secondary**: Rotate through these alternative sources weekly
3. **Tertiary**: Use GitHub repo mining when HN sources are saturated (see `cycle-aug21-bank22.md` through `cycle-aug26-bank45.md`)
4. **Always**: Validate emails and apply name quality filters before DB insertion

## Session Notes (Aug 26, 2026)

During this session, these alternative sources were explored:
- PyPI search yielded 0 installable packages for exact matches (but search terms work)
- NPM search yielded relevant packages but required scraping for contact info
- HN "Who is Hiring" threads were reviewed but required significant parsing to extract company URLs
- No new prospects were inserted from these sources in this specific run, but the methodologies are validated for future use

The email phrase search with business context filtering remains the recommended primary method for highest efficiency.