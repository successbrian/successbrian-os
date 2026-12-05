# Squarespace Church Staff Page Extraction

## Why Squarespace Needs a Different Technique

Many Atlanta-area churches (Gospel Hope Church, Johns Creek UMC, Roswell Presbyterian) use **Squarespace** as their CMS. Squarespace staff pages have a characteristic structure:

- Each staff member = one "image block" (Squarespace's `sqs-block-image`)
- The staff member's **name** is in an `<h3>` heading **before** the image block
- The **email** is in a `mailto:` link inside the image block's anchor
- Names and emails are in **different DOM subtrees**, so proximity matching across `mailto:` boundaries fails with simple regex

## The Solution: Split HTML on `mailto:` Links

```
Staff Block Structure (Squarespace):

<div class="sqs-block-content">
  <h3>Brady Holcomb</h3>           ← Name in heading
  <div class="image-block-wrapper">
    <a href="mailto:brady@...">   ← Email in mailto (image click target)
      <img alt="Staff photo"/>
    </a>
  </div>
</div>
```

The `mailto:` link is the **last actionable element** in each staff block. By splitting the HTML on `mailto:` link boundaries, each chunk maps to exactly one staff member.

## Extraction Script

```python
import re

with open('/tmp/page.html', encoding='utf-8', errors='ignore') as f:
    html = f.read()

# Split on mailto anchors — each chunk is one staff member
sections = re.split(r'(?=<a[^>]*href="mailto:[^"]+")', html)

for section in sections:
    if 'mailto:' not in section:
        continue
    email_match = re.search(r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', section)
    if not email_match:
        continue
    email = email_match.group(1)
    
    # Skip role-based emails
    if email.startswith('info@') or email == 'user@domain.com':
        continue
    
    # Extract name from the section before the mailto link
    before = section[:section.find(f'mailto:{email}')]
    
    # Priority: h3 > h2 > h4 > strong/b tags > alt text
    names = re.findall(r'<h[1-4][^>]*>([^<]+)</h[1-4]>', before)
    if names:
        name = names[-1].strip()  # Last heading before mailto = staff name
    else:
        # Fallback: strong/b tags (Elementor pattern)
        strong = re.findall(r'<(?:strong|b)[^>]*>([^<]+)</(?:strong|b)>', before)
        if strong:
            # Only use if it looks like a person name
            candidate = strong[-1].strip()
            if re.match(r'^[A-Z][a-z]+ [A-Z][a-z]+', candidate):
                name = candidate
            else:
                continue  # Skip — can't confidently name
        else:
            continue  # Skip — no name found
    
    print(f"{email}|{name}")
```

## Verified Working Examples

### Gospel Hope Church (Atlanta)
- URL: `gospelhopechurch.com/our-team`
- Technique: Split on mailto → h3 headings
- Result: **10 staff matched** (Brady Holcomb, Eddie Coon, Irmiyaa Williams, etc.)

### Church at Ponce & Highland (Atlanta)
- URL: `churchatponceandhighland.org/about-us/our-team/`
- CMS: Elementor (not Squarespace but similar block structure)
- Technique: Split on mailto → `<strong>` tags
- Result: **5 staff matched** (Allen Jones, Colin Holtz, Colleen DeGraff Holtz, etc.)

### Johns Creek UMC (Johns Creek)
- URL: `johnscreekumc.org/the-team`
- Technique: Split on mailto → h3 headings
- Result: **17 staff matched** (email local part used to infer names)

### Mt. Bethel Church (Marietta)
- URL: `mtbethel.org/staff`
- Note: Most staff are JS-rendered. Only `laura.shepherd@mtbethel.org` found in static HTML.
- Result: 1 lead

## What Doesn't Work

- **Perimeter Church** (`perimeter.org/staff/`) — Returns **HTTP 403 Forbidden**. Cloudflare-protected. No curl access.
- **Trinity Anglican** (`atltrinity.org/about`) — Only `info@atltrinity.org` exposed. Individual staff emails are not published on the page.
- **Simple proximity matching** (`name_pattern = re.findall(r'[A-Z][a-z]+ [A-Z][a-z]+')` then matching to nearest email) — Too much noise from nearby menu items, footer text, decorative content. The `mailto:` split is much cleaner.

## Discovery Workflow

```
1. web_search: site:.org "staff" OR "leadership" [city] church
2. curl staff page → check file size (>= 100KB = real page)
3. grep for emails → check for @churchdomain.org patterns
4. If emails found, apply mailto-split technique
5. Insert into people_unified with source='church_staff_[church_slug]'
6. Create pipeline entry with pipeline='oliabo_atlanta'
```

## Tips
- Larger pages (2MB+ like johnscreekumc.org) still work — `re.split()` handles any size
- Always filter out `info@`, `office@`, `user@domain.com`, and image filename noise (`@1x`, `@2x`, `.png`)
- Some churches expose emails but not names in static HTML (Johns Creek UMC had names invisible). Use email local part as best-guess first initial + last name when confident.
- For churches with Cloudflare (Perimeter Church), try the `web_search` tool's snippet text — search snippet may contain staff names/emails even when the page is blocked.
