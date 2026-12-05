# City Interview Sites (Voyage Pattern)

## Source Type 15: City Interview Sites

**Success rate: HIGH** — Each interview features a real local wellness professional with full bio, business name, and often a visible email address.

### The Pattern

Many US cities have a local interview site (typically branded Voyage, but also Bold Journey, CanvasRebel, etc. — all under the same parent company). These sites publish long-form interviews with local entrepreneurs, artists, and wellness professionals. Each interview is a standalone article with:
- The person's name and business name in the URL slug
- A bio describing their work (yoga, nutrition, chiropractic, coaching, etc.)
- Often an email address embedded in the article text or sidebar
- Their neighborhood/part of the city

### URL Pattern

```
https://voyagechicago.com/interview/meet-{first-last}-{business-name}-{neighborhood}/
https://voyagela.com/interview/meet-{first-last}-{business-name}/
https://voyagedallas.com/interview/...
https://canvasrebel.com/...
https://boldjourney.com/...
```

### How to Find

1. **Web search:** `site:voyagechicago.com interview meet wellness OR health OR yoga OR nutrition`
2. **Browse the site:** Voyage sites have category/tag pages filtering by profession
3. **Known high-value locations:** Chicago, LA, Dallas, Atlanta, NYC, Denver, Nashville

### Extraction Pattern

```python
import re, subprocess

def extract_emails_name(url):
    """Extract emails and person name from a Voyage-style interview page."""
    r = subprocess.run(['curl', '-sL', url], capture_output=True, text=True, timeout=30)
    html = r.stdout
    
    # Extract emails (filter role-based)
    emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
    role_pfx = ['info@','support@','sales@','contact@','training@','questions@',
                'team@','admin@','office@','wellness@','hello@','noreply@']
    emails = [e for e in emails if not any(e.lower().startswith(p) for p in role_pfx)]
    emails = [e for e in emails if 'sentry' not in e.lower()]
    emails = list(set(emails))[:3]
    
    # Extract name from "Meet Name" heading
    name = None
    for p in [r'Meet\s+([A-Z][a-z]+(?:[\s-]+[A-Z][a-z]+)+)',
              r'dr\.\s+([a-z]+(?:\s+[a-z]+)+)',
              r'([A-Z][a-z]+\s[A-Z][a-z]+),\s*(?:owner|founder|coach|director)']:
        m = re.search(p, html, re.IGNORECASE)
        if m:
            name = m.group(1).strip().title()
            break
    
    return emails, name

# Example use
urls = [
    "https://voyagechicago.com/interview/meet-diana-zic-chicagoland-iin-certified-health-wellness-coach-fertility-focused-ryt-cpyt-west-loop/",
    "https://voyagechicago.com/interview/meet-colleen-werner-lulafit-chicago/",
]
for url in urls:
    emails, name = extract_emails_name(url)
    print(f"{name}: {emails}")
```

### Yield (Chicago Example — Jul 7, 2026)

From 18 Voyage Chicago interview URLs targeting wellness professionals:
- **15 unique email leads** extracted
- **Occupations found:** Health Coach, Chiropractor, Acupuncturist, Yoga/Nutrition, MedFitness, Life Coach, Wellness Practitioner
- **Quality score:** 75 (real person, real business, online presence, wellness-related)
- All emails were personal or small-business emails (not role-based)

### City-Specific Discovery Script Pattern

For each city, maintain a list of Voyage-style interview URLs targeting the relevant vertical (wellness, health, fitness, nutrition, coaching). Run as a cron script:

```python
# Pseudocode for a city-specific Voyage scraper
voyage_urls = [
    ("https://voyagechicago.com/interview/meet-dr-aimee-harris.../", "Chiropractor"),
    ("https://voyagechicago.com/interview/meet-sharon-dalsanto.../", "Chiropractor"),
    # ... 15-50 URLs per city
]

for url, occupation in voyage_urls:
    emails, name = extract_emails_name(url)
    if emails:
        insert_lead(name, emails[0], 'chicago', 'IL', 'voyage_chicago', url, occupation)
```

### Pitfalls

1. **Not all interviews have emails** — Some subjects only leave contact forms. Skip those.
2. **Name extraction from URL slug** — URL slugs like `meet-dr-marina-kostina-dr-marina-kostina-self-worth-net-worth-coach-edgewater` repeat the name. The first "Meet [Name]" match is usually correct.
3. **Voyage Chicago has hundreds of interviews** — Target only wellness/health/fitness/nutrition/coaching categories. Skip artists, musicians, restaurants, fashion.
4. **Rate limiting is minimal** — Voyage sites serve static HTML with no login requirements. No rate limiting observed at 18 requests per batch.
5. **Duplicate detection** — Email dedup against the existing leads table before inserting (same person may appear in Voyage and another source).
