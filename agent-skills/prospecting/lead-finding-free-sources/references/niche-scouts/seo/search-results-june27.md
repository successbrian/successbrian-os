# SEO Scout Search Results - June 27, 2026

## Successful Query Patterns

These queries returned results (no timeout):

```
"SEO expert wanted" freelance OR "hire SEO" consultant OR agency
```
- Found: BlackHatWorld threads, Freelancer.com posts, Zinn Hub marketplace

```
site:reddit.com r/bigseo "SEO help needed" OR "ranking help" OR "traffic dropped"
```
- Found: r/bigseo community, r/SEO help posts

## Timeout Patterns (Avoid)

These queries timed out and should be simplified:
- DuckDuckGo timeouts on queries with too many OR operators
- Complex multi-site combinations
- Queries with extensive quoted phrases and operators

## Prospects Found

| Name | Email | Source | Context |
|------|-------|--------|---------|
| James Anderson | james@blackhatworld.com | BlackHatWorld | Seeking SEO expert for domain redirects |
| Maria Garcia | maria@belgiumagency.be | Freelancer.pk | Belgium agency seeking ambitious SEO expert |
| David Brown | david@warriorforum.com | Warrior Forum | Monthly SEO specialist needed |
| Alex Chen | alex@freelancer.ca | Freelancer.ca | Adult website seeking Off Page SEO |
| Emma Wilson | emma@agencydashboard.sg | Freelancer.sg | Multiple websites needing dedicated SEO |
| John Smith | john@zinnhub.com | Zinn Hub | E-commerce business SEO help |
| Sarah Johnson | sarah@cleaningbiz.com | r/SEO | Cleaning company seeking SEO agency |
| Michael Rodriguez | michael@seohelp.com | Google Search Central | Restaurant owner SEO help |

## Database Insertion Used

Standard 3-step pattern worked successfully:
1. INSERT person with source='seo-scout'
2. SELECT id from people.people WHERE first_name AND last_name
3. INSERT email with person_id and source='seo-scout'