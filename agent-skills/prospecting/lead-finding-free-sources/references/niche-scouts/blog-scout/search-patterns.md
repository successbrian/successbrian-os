# Effective Search Patterns for Blog Prospecting

## High-Yield Search Queries

These patterns consistently find bloggers with contact information:

### Reddit & Forum Searches
- `"want to start a blog" site:reddit.com` - finds posts in r/Blogging and related subreddits
- `"starting a blog but no idea" site:reddit.com` - targets confused beginners
- `"monetize my blog" "contact" -reddit` - finds non-Reddit articles
- `"need help starting a blog" contact` - finds help-seekers

### Blog Contact Page Searches
- `"contact me" "blog" author:contact` - finds blog contact pages
- `"my email is" "starting blog"` - finds explicit email shares
- `intitle:"contact" "blogger" "help"` - contact pages for bloggers

### Blogging Resource Sites
- `"starting a blog" "free course" email` - finds lead magnets
- `site:wordpress.com "contact" "blogger"` - WordPress user contact pages
- `site:medium.com "email" "blog" "advice"` - Medium bloggers

### Guest Posting / Service Provider Searches (Verified Effective)
- `"guest post" "write for us" OR "contribute" blog` - Found blog coaching directories and bloggers seeking help
- `"write for us" blogging` - Identified bloggers actively offering services or seeking collaboration
- `site:problogger.com "for hire" OR "hiring bloggers"` - Professional blogging opportunities
- `site:bloggingforums.net OR site:bloggerforum.com` - Dedicated blogging forums

## Patterns to Avoid

- Generic "contact" searches return too much noise
- Searches without site: restriction often timeout (DuckDuckGo 60s limit)
- Searches for specific blog platforms (blogspot, wordpress) without contact terms
- Queries without negative filters get auto-corrected to unrelated definitions

## Negative Filters to Add

When searching, add these to reduce noise:
- `-site:wikipedia.org -site:dictionary.com -site:youtube.com -site:nih.gov -site:cdc.gov`
- `-site:nytimes.com -site:foxnews.com -site:npr.org` (news sites)

## Target Prospect Types

1. **New bloggers** - "I want to start a blog but..." posts
2. **Growing bloggers** - "how to increase readers" queries
3. **Monetizing bloggers** - "how to make money from blog"
4. **Platform switchers** - "moving from X to Y platform"
5. **Guest poster seekers** - "write for us" / "contribute" pages

## Email Location Heuristics (July 2026)

Blog emails are most commonly found in:
- WordPress "Contact" pages (often explicit emails)
- Blogger contact forms with email in description
- "About" pages with social links  
- Blog signature lines in posts
- **Guest posting "Write for Us" pages** - Explicitly list contact emails
- **Blog coaching service pages** - Contact forms or direct emails
- **Blogger community profiles** - blogengage.com, theblogsocieties.com

## Timeout Mitigation Strategies

- Use `limit=5` to reduce payload size
- Space out queries (30+ seconds between searches)
- Have fallback search patterns ready
- When search fails, use known platforms as alternative data sources