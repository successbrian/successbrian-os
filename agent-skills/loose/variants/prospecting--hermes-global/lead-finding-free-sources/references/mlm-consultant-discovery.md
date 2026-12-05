# MLM Consultant Discovery — What Works and What Doesn't

## Key Finding (June 10, 2026)
SearXNG (Bing-based) is **ineffective** for finding local MLM consultants like Tupperware, Norwex, Pampered Chef, Scentsy, Mary Kay, etc. It returns national pages (Amazon, Walmart, Wikipedia) instead of local consultant profiles.

## What DOES Work

### 1. Individual Consultant Blogs
MLM consultants often run personal blogs to recruit and sell. These blogs have bio pages with full details.

**Norwex examples found this way:**
- **Kris Holbrook** — succeedandshine.com — #1 US recruiter, team 15k+, MN roots, email+phone+socials all public
- **Suzanne Holt** — healthyhomecleaning.com + littlegreencloth.com — 15+ yr consultant, Hugo MN, thousands on team

**Discovery method:** SearXNG `"home party" OR "direct sales" Edina MN` or specific MLM name + location. Even when SearXNG returns few useful results for specific MLM queries, broader "direct sales" or "home party" searches can surface consultant blogs.

### 2. Known Leader Network Crawling
Once you find one high-level consultant, check their:
- Blogroll / recommended consultants
- Team member testimonials (often named with location)
- YouTube channel subscribers/comments
- Social media follows/followers

Kris Holbrook's site mentioned team members like "Sarah M.," "Emily R.," "Jessica T." — leads to investigate.

### 3. MLM Company Consultant Locator
The official locator on the MLM website is the gold source but browser often times out.

**ZIP codes for Edina area:** 55424, 55436, 55439, 55435, 55343, 55344

### 4. Direct Sales Association Directory
dsa.org maintains a company directory. Search by company name to verify they're still active.

## What Does NOT Work

| Source | Why It Fails |
|--------|-------------|
| SearXNG for "Tupperware consultant Edina" | Returns national Tupperware site, Amazon, eBay — no local results |
| YellowPages/Manta/Superpages | CAPTCHA blocks |
| Facebook/LinkedIn | Login walls |
| Norwex consultant locator API | Returns HTML, not data (JS-rendered) |

## Lead Quality Assessment for MLM Consultants

| Signal | High Quality | Low Quality |
|--------|-------------|-------------|
| Current social activity | Posts within last 30 days | No posts in 1+ year |
| Team size | 100+ downline | Solo consultant |
| Public contact info | Email + phone listed | Contact form only |
| Content creation | Regular blog posts | Dead site |
| Location | In target territory | Different state/country |
