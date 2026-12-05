# Real Estate Investor Prospecting Patterns

This document captures proven search patterns and sources for finding real estate investors, fix-and-flippers, and first-time investors.

## Search Platforms & Strategies

### Meetup.com (High-Yield Source)
- Search topics: `site:meetup.com "real estate investing" OR "real estate investors"`
- Look for: Event organizers, group hosts, speakers
- Contact info often found in event descriptions (emails like `info@domain.com`)
- Example patterns that work:
  - `real estate investor meetup "organized by" contact`
  - `real estate investor social network`

### Real Estate Professional Websites
- **RocketReach.co**: Excellent source for real estate investor profiles with business emails
  - Search: `"[Name]" real estate investor contact email site:rocketreach.co`
- **Realtor.com / Redfin**: Agent profiles, check "Meet [Name]'s Team" pages
- **BiggerPockets**: Both podcast guests and forum contributors
  - Forum topics often have presenter contact info
  - Podcast guest pages may list emails

### Event & Conference Sources
- Eventbrite real estate events: Often list organizers/speakers with contact info
- Podcast guest lists: Search podcast websites for "guest" + "contact" email
- Conference speaker directories: Often include speaker emails

### Business Directories & Team Pages
- Search: `"real estate investing team" contact email "first name" "last name"`
- Look for "About Us" and "Contact" pages on real estate investment company sites
- Wix/Squarespace sites often have team pages with contact forms and emails

## Email Discovery Patterns

### High-Value Sources
1. **RocketReach profile pages** - Often contain business emails
2. **Meetup event descriptions** - Contact emails for organizers
3. **Podcast guest pages** - Sometimes list contact emails
4. **Real estate company "Contact Us" pages** - Team member emails
5. **Event sponsor/organizer pages** - Direct contact info

### Search Query Templates

```
# Meetup organizers
"real estate investor meetup" "organized by" contact

# Podcast guests
"real estate investing podcast" guest contact email

# Business teams
"real estate investing team" contact email

# Specific event organizers
"Real Wealth Show" podcast host email contact

# Professional profiles
"[Name]" real estate investor contact email site:rocketreach.co
```

## Classification Tags
Use these tags for different investor types:

- `real_estate` - General real estate investors
- `fix_and_flip` - House flippers specifically
- `first_time_investor` - New investors
- `meetup_organizer` - Event organizers
- `podcast_guest` - Media appearances
- `biggerpockets` - BiggerPockets community members

## Database Insertion Pattern

Same as base skill but with real estate-specific tags:

```sql
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First','Last','realestate-scout',ARRAY['real_estate'],'new');

INSERT INTO people.emails (person_id, email, source) 
VALUES (ID, 'email@realestate-source.com', 'realestate-scout') 
ON CONFLICT DO NOTHING;
```

## Notes from June 2026 Session

- Many real estate investors use business emails on their websites (`hello@domain.com`, `info@domain.com`)
- Meetup.com JSON data may contain organizer contact emails in event descriptions
- Twitter/X bio links often point to Squarespace/Wix sites with team pages
- Professional speaker websites (joemoennig.com, etc.) typically have contact emails in headers/meta
- **Caution**: Many real estate professionals have privacy protections; direct emails are uncommon on individual profiles
- Event organizers are the best public contact point as they're incentivized to be reachable