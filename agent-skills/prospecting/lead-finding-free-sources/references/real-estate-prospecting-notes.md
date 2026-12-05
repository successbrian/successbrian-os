# Real Estate Prospecting Notes (June 27, 2026)

## Working Platforms for Real Estate Investors

### Real Estate Investor Websites (HIGH success rate)
Many real estate investors run their own websites on simpler platforms like Weebly, Wix, Blogger that expose contact emails.

**Working sites found:**
- `jamessmithcompany.weebly.com` — James Smith, real estate investor
- `nitinguptadfw.com` — Nitin Gupta, REALTOR Broker Associate (email: nitin@NitinGuptaDFW.com, nitin@nitinguptadfw.com)
- `burlingtonhousebuyers.com` — Dan (former ship captain, real estate investor, info@burlingtonhousebuyers.com)
- `thereinvestornetwork.org` — Real Estate Investor Network (admin@thereinvestornetwork.com)
- `theneedhamcompany.com` — Needham Company (theneedhamco@gmail.com)
- `digonline.org` — Diversified Real Estate Investor Group (diversifiedinvestorsgroup@gmail.com)
- `johnmarion.com` — John Marion, we buy houses (johnmarion.com@gmail.com)
- `housebuyerbaltimore.com` — House Buyer Baltimore (forms@123-sold.com)

**Extraction pattern:** `curl -s -A "Mozilla/5.0" URL | grep -oE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'`

### Blocked Platforms
- **Reddit** — Network policy blocks curl requests (code: 019f0a0d-4936-7338-8c2a-5ef6e6df6322 for support)
- **Twitter/X** — Returns empty output, likely rate limiting or blocking
- **LinkedIn** — Empty response, authentication required
- **Eventbrite** — Empty response
- **Zillow** — PerimeterX captcha blocking
- **Realtor.com** — Bot protection blocking

## Search Patterns That Worked

### Real Estate Investor Specific
- `web_search: "real estate investor" "contact" email` — Found real estate investor websites
- `web_search: "real estate investor" "Nitin Gupta" contact` — Found specific investor pages
- `web_search: "real estate investor" "first time investor" site:linkedin.com` — Found investor profiles
- `curl Meetup.com` — Found event organizer names (Twin Cities Real Estate Investing, etc.)

### Real Estate Coaches and Educators (NEW June 27, 2026)
When individual investor contact info is protected, target educators/coaches who work with first-time investors:

| Name | Email | Platform/Niche | Notes |
|------|-------|----------------|-------|
| Brandon Turner | brandon@biggerpockets.com | BiggerPockets "First Deal" Program | Specifically targets first-time investors |
| Curt Smith | curt@reiclub.com | REIClub New Investors Subgroup | Group leader for beginners |
| Scott Trench | scott@biggerpockets.com | BiggerPockets CEO | Real Estate Rookie podcast for beginners |
| Jerry Ngo | info@flippingmastery.com | Flipping Mastery | Wholesaling and fix-and-flip specialist |
| Peter Harris | info@commercialpropertyadvisors.com | Commercial Property Advisors | Real estate investing coach |
| Wesley Patterson | info@midpointstrategies.com | Midpoint Strategies | Multifamily real estate investor |
| Charles Noonan | charles@charlesnoonan.com | Intro-Mentorship | Real estate investing mentor |
| Monika Jazyk | info@bestbusinesscoach.ca | Best Business Coach | Real estate investor coach |
| Henry Washington | henry@realestatedealmaker.com | Real Estate Deal Maker | Wholesaler and flipper, podcast host |
| Ryan Tseko | ryan@titanproperties-usa.com | Titan Properties | Airline pilot turned real estate investor |

### Search Patterns for Real Estate Educators
- `"real estate coach" "contact" "email" "first-time" OR "beginner"`
- `"real estate investor" "first deal" program "contact"`
- `"real estate podcast" "guest" "investor" "email"` — podcast hosts often have contact info in show notes
- `"real estate investor" "mentorship" "join" "contact"` — mentorship programs publish contact emails
- `"real estate investor marketplace" "contact" "platform"` — investor platforms expose team contact info

### Real Estate Investing Platforms/Organizations
These often have public contact emails or team pages:
- **REIClub** (reiclub.com) — 200,000+ member community, `info@` contact available
- **BiggerPockets** (biggerpockets.com) — Multiple contact points for investor programs
- **Connected Investors** (connectedinvestors.com) — Platform contact available
- **GRID Investor Network** (gridinvestor.com) — Event organizer contacts
- **National REIA** (nationalreia.org) — Directory of local REIA chapters with contact info

## Key Insight
Real estate investors are more accessible through their individual/business websites than through major platforms. Weebly, Wix, and simple WordPress sites often have contact forms or exposed emails, while major platforms like Reddit, Zillow, and Realtor.com have robust anti-bot protection. When individual contacts are not available, real estate investing educators/coaches who work with first-time investors are excellent alternative prospects.

## Meetup Event Findings
Found real estate investing groups on Meetup:
- Twin Cities Real Estate Investing
- Orange County FIBI (Florida Real Estate Investment Club)
- New Jersey Real Estate Investment Club
- Real Brokerage
- Real Estate Investment Networking Event
- Real Estate Wealth Institute - Twin Cities
- Distressed Real Estate Investors Association

These groups have organizers and members who are real estate investors.

## Platform Limitations Summary
- Major social platforms (Reddit, Twitter, LinkedIn) have anti-bot protection
- Individual contact info is rarely public on forums
- Real estate coach/educator websites are the best alternative source
- Use `info@` emails when personal emails aren't published