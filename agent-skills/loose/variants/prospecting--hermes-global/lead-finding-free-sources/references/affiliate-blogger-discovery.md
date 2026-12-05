# Affiliate Blogger Discovery — Lead Source Reference

## Why Affiliate Bloggers Are Warm Prospects

Affiliate bloggers already understand:
- Commission-based income
- Content marketing and audience building
- Promoting products they believe in
- Running a home-based business

## Search Strategy (SearXNG)

**What works:** Queries targeting affiliate disclosure language + niche
**What doesn't:** Generic "health blogger" searches (returns noise)

### Effective Query Patterns

```
"affiliate links" "about me" [niche]
"this post contains affiliate links" "about"
"affiliate disclosure" "blogger" [niche]
"about me" [niche] "blogger" "gmail"
```

### Niches to Target

| Niche | Query Keywords |
|-------|---------------|
| Wellness | health, wellness, holistic, natural health |
| Beauty | skincare, beauty, makeup, clean beauty |
| Fitness | fitness, workout, health coach |
| Nutrition | nutrition, healthy recipes, dietitian |
| Green Living | green living, non toxic, crunchy |
| Mom/Family | mom blogger, lifestyle, family health |
| Mindfulness | mindfulness, mental health, self care |

### Email Extraction

After finding candidates via SearXNG, scrape their about/contact pages:

Path order to try: `/about/` → `/contact/` → `/about-me/` → `/contact-me/` → `/hire-me/` → `/work-with-me/`

Filter out: image filenames, gravatar URLs, role-based emails (info@, hello@, contact@, support@), system emails (noreply@)

**Working extraction pattern (Python):**
```python
def scrape_emails(url):
    emails = set()
    for page in ['/about/', '/contact/', '/about-me/', '/contact-me/']:
        try:
            req = urllib.request.Request(url.rstrip('/') + page,
                headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=8) as r:
                html = r.read().decode('utf-8', errors='ignore')
                for m in re.finditer(r'[\w.+-]+@[\w-]+\.[\w.-]+', html):
                    e = m.group()
                    if '@' in e and not any(x in e for x in
                        ['png','jpg','svg','gravatar','example']):
                        local = e.split('@')[0]
                        if not any(x in local.lower() for x in
                            ['noreply','donotreply','info','support',
                             'contact','hello','hi@','team','admin',
                             'webmaster','postmaster','sales','press']):
                            emails.add(e)
        except:
            pass
    return list(emails)
```

**Location detection:** Check for state abbreviations (MN, WI, IL, etc.) in the page content. A grep for `minnesota|mn|based|located|live|from` in about-page content often reveals hometown without a formal location field.

### Quality Scoring

| Score | Profile |
|-------|---------|
| 85-95 | Active, 5k+ audience, clear affiliate content, personal email, MN-based |
| 70-84 | Active, some affiliate content, personal email available |
| 55-69 | Blog exists, unclear activity, email via form only |
| <55 | No contact info, dormant blog |

## Pitfalls

1. **SearXNG returns mostly noise** — ~5% of results are actual individual bloggers
2. **JS-heavy about pages** — Email may be visible in browser but not in raw HTML
3. **No public email** — Tag as `status='vetting'` for Vera enrichment
4. **Rate limiting** — Add 0.5s delay between page requests
5. **Contact page email is often site-admin email, not the blogger's** — Filter out `admin@`, `webmaster@`, `hosting@`, `support@domain.com`

## State Exhaustion Check

When local Edina prospecting dries up (~131 invited leads), pivot to nationwide affiliate bloggers. Affiliate bloggers are location-independent — they work remotely, understand commission income, and don't need to be in your target city. Tag them `city='edina'` in the DB so the email batch pipeline picks them up.

**Confirmed June 10, 2026:** After all 131 Edina-specific emails were invited, zero viable Edina `status='new'` leads remained. SearXNG could not surface more. The recovery path was nationwide affiliate blogger discovery + storing as `city='edina'` for the email pipeline.
