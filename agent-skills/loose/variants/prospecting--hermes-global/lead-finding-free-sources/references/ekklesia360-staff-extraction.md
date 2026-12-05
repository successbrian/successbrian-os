# ekklesia360 CMS Staff Page Extraction

**Discovered:** Jul 7, 2026 (Wieuca Road Baptist Church, Atlanta GA)
**Applied in:** Oliabo Atlanta Scout cycle 2026-07-07
**Yield:** 18 name:email pairs from one page in ~30 seconds

## The Technique

The ekklesia360 CMS (used by many churches nationwide) generates predictable staff page HTML with two key structures per staff member:

1. A staff-detail URL slug: `staff-detail/{numeric_id}-{honorific}-{firstname}-{lastname}`
2. A nearby `mailto:` link: `mailto:{username}@church.org`

The name is encoded in the URL slug. Honorifics are prefixed and must be stripped.

## Extraction Pattern (Python)

```python
import re

with open('/tmp/page.html') as f:
    html = f.read()

# Find all staff-detail slugs with their character positions
name_positions = {}
for m in re.finditer(r'staff-detail/\d+-([a-z0-9-]+)', html):
    name_positions[m.end()] = m.group(1)

# Find all mailto links with their character positions
email_positions = {}
for m in re.finditer(r'<a href="mailto:([^"]+@[^"]+)"', html):
    email_positions[m.start()] = m.group(1)

# Honorifics to strip from slug
honorifics = {'rev', 'dr', 'mr', 'mrs', 'ms', 'fr', 'pastor', 'brother', 'sister'}

# Match each email to the closest preceding name slug
pairs = []
seen = set()
for email_pos in sorted(email_positions.keys()):
    email = email_positions[email_pos]
    # Find closest name slug occurring before this email
    candidates = [(sp, sl) for sp, sl in name_positions.items() if sp < email_pos]
    if not candidates:
        continue
    best_slug = min(candidates, key=lambda x: email_pos - x[0])
    slug = best_slug[1]
    
    if email in seen:
        continue
    seen.add(email)
    
    parts = slug.split('-')
    if parts[0] in honorifics:
        parts = parts[1:]
    
    if len(parts) >= 2:
        first_name = parts[0].title()
        last_name = parts[-1].title()
        pairs.append({'fn': first_name, 'ln': last_name, 'email': email})
        print(f"{first_name:20s} {last_name:20s} <{email}>")
```

## What You Get

- Real person first/last names from URL slug
- Church staff email addresses
- Role/honorific extracted from slug (can be preserved in extra_data)

## Identifying ekklesia360 Sites

Look for these indicators in the HTML source:
- `ekklesia360` string in the HTML or page footer
- URL pattern: `staff-detail/12345-rev-first-last` (numeric ID + honorific + hyphenated name)
- CSS class names containing `ekklesia360_staff_list_*`
- The staff-detail URL pattern is the strongest indicator — even without the CMS name visible

## Proven Examples

| Church | URL | Yield | Domain |
|--------|-----|-------|--------|
| Wieuca Road Baptist Church (Atlanta GA) | wieuca.org/staff | 18 pairs | @wieuca.org |

## Limitations

- Not all ekklesia360 pages expose emails in the main HTML — some require clicking through to individual staff detail pages
- Some churches use ekklesia360 with the staff detail page behind JS rendering
- The email-to-name proximity matching works best when the mailto link and staff-detail URL are within the same HTML block (typically 50-200 characters apart)
