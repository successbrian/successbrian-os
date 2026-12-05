# Sep 9, 2026 — Targeted Web Discovery Patterns

## When NPI is Fully Saturated (0% New Leads)

Use direct site crawling of known-working static HTML domains when:
- NPI Registry API returns 100% duplicates across all taxonomies
- Search engines (SearXNG, DuckDuckGo) degraded or blocked
- JSON-LD and __NEXT_DATA__ pages exhausted

## Working Domains (Verified Sep 9, 2026)
- **Yoga studios**: `toweryogafresno.com`, `oldtownyogastudio.com`, `westsideyogafresno.com`, `bluemoonyogastudios.com`
- **Chiropractic**: `sunnysidechiropractic.com`, `naturalpathfresno.com`, `fresnofamilywellness.com`, `blackstonechiropractic.com`
- **Fitness**: `fresnofitnesstrainer.com`

## Extraction Pattern

```python
import subprocess, re, html

def crawl_site(url):
    # Fetch with browser headers
    text = subprocess.run(
        ['curl', '-sL', '--compressed', '-A', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'],
        capture_output=True, text=True, timeout=30
    ).stdout
    
    # Remove script/style tags
    text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.I|re.S)
    text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.I|re.S)
    
    # Extract text content
    text = re.sub(r'<[^>]+>', '\n', text)
    text = html.unescape(text)
    
    # Extract names - 2 capitalized words
    names = re.findall(r'\b([A-Z][a-z]+\s+[A-Z][a-z]+)\b', text)
    
    # Extract emails
    emails = re.findall(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}', text)
    
    return list(set(names)), list(set(emails))

# Filter noise
def is_valid_lead(name, email):
    noise_names = {'Yoga', 'Wellness', 'Health', 'Fit', 'Studio', 'Center', 
                   'Team', 'About', 'Contact', 'Home', 'Services', 'Blog'}
    if name.split()[0] in noise_names or name.split()[-1] in noise_names:
        return False
    if not email or '@' not in email or '.' not in email.split('@')[-1]:
        return False
    if email.split('@')[0] in ['info', 'contact', 'support', 'admin', 'hello', 'office', 'director', 'manager', 'owner']:
        return False
    return True
```

## Quality Filtering

### Name Validation
- Must have 2+ words, each starting with capital letter
- First word must not be noise (Yoga, Studio, Wellness, etc.)
- Excludes ALL CAPS business names

### Email Filtering
- Exclude role-based: `info@`, `contact@`, `support@`, `admin@`, `office@`, `director@`, `manager@`
- Exclude placeholder: `example@`, `test@`, `user@`
- Exclude image artifacts: files with `@1x`, `@2x`, `@3x`
- Exclude domain-only: `test.com`, `example.com`

## Saturation Detection Pattern
```python
# After initial crawl, if <5 valid leads:
if valid_leads < 5:
    # Source is saturated or blocked
    # Pivot to orphan reconciliation or other sources
    pass
```

## Site-Specific Findings (Sep 9, 2026)
| Site | Names Found | Valid Leads | Notes |
|------|-------------|-------------|-------|
| toweryogafresno.com | 0 | 0 | No person data |
| oldtownyogastudio.com | 0 | 0 | No person data |
| fresnofitnesstrainer.com | 1 | 0 | jesse@fresnofitnesstrainer.com (role-based, excluded) |
| sunnysidechiropractic.com | 1 | 0 | Sunnysidewellness@gmail.com (role-based, excluded) |
| naturalpathfresno.com | 1 | 0 | info@ naturalpathfresno.com (role-based, excluded) |

## Pattern Evolution
- **Aug 2026**: Initial site crawling patterns
- **Sep 5, 2026**: Added LinkedIn-specific extraction
- **Sep 9, 2026**: Refined email filtering, confirmed NPI saturation