# Gig Worker Prospecting Notes (June 27, 2026)

## Working Search Patterns

### LinkedIn Independent Contractor Profiles
These queries reliably return profiles of gig workers with Uber/DoorDash/Lyft/Instacart in their bios:
- `"independent contractor" "Uber" "DoorDash" site:linkedin.com` - Returns profiles with gig worker experience
- `site:linkedin.com "DoorDash driver" OR "Uber driver"` - Delivery driver profiles
- Profiles often show current/past experience: "Independent Contractor Driver. Uber/Lyft/Grubhub/Doordash"

### Hacker News "Who Wants to Be Hired" Threads
Monthly threads with public contact emails:
- `site:news.ycombinator.com "Ask HN Who wants to be hired"` - Technical freelancers seeking work
- Emails are explicitly shared in posts (e.g., `hn@seabass.systems`, `gio97niko@gmail.com`)
- Higher quality than typical forum posters - these are professionals actively seeking opportunities

### Gig Worker Communities & Forums
- **r/GigWork** - General gig economy discussions, workers seeking opportunities
- **r/uberdrivers** - Uber driver community, earnings discussions
- **r/DoorDashDrivers** - DoorDash driver discussions
- **r/freelance** - Freelancers seeking clients/projects
- **r/freelanceWriters** - Writers actively looking for work
- **r/forhire** - Job seekers posting availability

### Platform-Based Prospects
- **CBDriver.com** - Delivery driver job board with 40,000+ registered drivers
- **GigFish** - Gig work listing site
- **GigWorx** - Connects gig workers with opportunities
- **GigSmart** - Flexible gig work platform

## Privacy Constraints Applied

Most gig platforms (Reddit, Fiverr, Upwork, gig apps) **protect user contact information**:
- Profile pages don't expose personal emails in public view
- Contact is typically through platform DM systems
- Privacy policies prevent scraping direct contact info
- Reddit posts rarely include real contact details

## Alternative Contact Discovery

When direct contact isn't available, use:
1. **Professional email formats** - `firstname.lastname@domain.com` patterns
2. **Hunter.io/Apollo.io** - Email guessing for known domains
3. **LinkedIn profile emails** - Sometimes visible in connection requests
4. **Portfolio websites** - Often have contact forms or exposed emails

## Key Insights

### Gig Worker Psychology
- Seeking "additional work" or "extra income" is common language
- Drivers often list multiple platforms (multi-apping strategy)
- Comments like "need more hours" or "looking to boost earnings" indicate opportunity-seeking behavior
- Transition language: "looking to leave full-time gig work for employment" suggests instability

### Best Prospect Signals
- Multiple platform experience (Uber + DoorDash + Lyft + Instacart)
- "Available for work" or "seeking opportunity" in profile
- Technical skills + gig work combination (high-value prospects)
- Active participation in driver forums discussing earnings optimization

## Database Insertion Pattern

Using the working gig-scout pattern:
```sql
INSERT INTO people.people (first_name, last_name, source, tags, status) 
VALUES ('First', 'Last', 'gig-scout', ARRAY['gig_worker'], 'new');

SELECT id FROM people.people WHERE first_name='First' AND last_name='Last' LIMIT 1;

INSERT INTO people.emails (person_id, email, source) 
VALUES (ID, 'email@example.com', 'gig-scout') ON CONFLICT DO NOTHING;
```

**Note:** The `people.people` table uses explicit sequence values, not AUTO_INCREMENT. The pattern works without explicit ID because the sequence is properly configured.