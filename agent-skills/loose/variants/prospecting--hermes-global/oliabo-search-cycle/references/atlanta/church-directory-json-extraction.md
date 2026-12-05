# Church Directory Extraction — CMS JSON & Next.js React Techniques

## Overview

Atlanta church staff pages use three different CMS patterns. Each requires a different extraction technique:

| Pattern | Example Church | Detection | Technique |
|---------|---------------|-----------|-----------|
| **Squarespace** | Peachtree Church, CPC Atlanta | `<div class="sqs-block-image">` with `mailto:` links | Split HTML on mailto anchors (see `squarespace-staff-extraction.md`) |
| **Escaped CMS JSON** | North Atlanta Church of Christ | `"name":"...","email":"..."` visible in raw HTML | regex `"name":"...","email":"..."` direct extraction |
| **Next.js React RSC** | St. Luke's Atlanta | Data in `self.__next_f.push(...)` chunks | Extract from hydration chunks — **DO NOT strip script tags** |

## Pattern 1: Squarespace (mailto-split)
See `references/squarespace-staff-extraction.md`

## Pattern 2: Escaped CMS JSON (direct grep)
Used by North Atlanta Church of Christ and similar WordPress/CMS sites. The data is visible in plain text within the HTML.

**Detection:** Search for `name":"..."` and `email":"..."` patterns in close proximity.
```bash
grep -oP '"name":"[^"]+","email":"[^"]+"' /tmp/page.html
```

**Extraction:** Simple regex on raw HTML (no script stripping needed):
```python
pairs = re.findall(r'"name":"([^"]+?)".*?"email":"([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})"', html)
for name, email in pairs:
    print(f"{name} → {email}")
```

## Pattern 3: Next.js React Server Components (St. Luke's pattern)

### ⚠️ Critical Difference — Do NOT Strip Script Tags

St. Luke's Atlanta uses Next.js with React Server Components. All staff data (names, emails) is embedded inside `self.__next_f.push(...)` hydration chunks. **If you strip `<script>` tags, you destroy the data.** The standard proximity matching on stripped HTML will find 0 emails.

### Detection

Look for `self.__next_f.push(` in the raw HTML:
```bash
grep -c 'self.__next_f.push' /tmp/page.html
# If > 0, this is a Next.js RSC site
```

### Extraction Technique

The emails appear as **plain text** inside the React hydration chunks (not escaped JSON). Names are in nearby React component tree but in different parts of the chunk. Proximity matching must operate on the **raw HTML** (not after stripping scripts).

**Step 1: Download the page**
```bash
curl -sL --max-time 15 -H "User-Agent: Mozilla/5.0" "https://stlukesatlanta.org/staff/" -o /tmp/page.html
```

**Step 2: Extract all emails from script chunks (without stripping scripts)**
```python
import re

with open('/tmp/page.html') as f:
    html = f.read()

# Find all plain-text email addresses in the raw HTML
# (they're inside React hydration chunks but grep finds them)
all_emails = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)
print(f"Total emails found: {len(all_emails)}")
```

**Step 3: Proximity matching with name filter**

The names next to emails include noise from:
- Job titles ("Assistant Director", "Production Manager")  
- Organization names ("Good Shepherd", "Episcopal Church")
- Menu items, footer text, decorative content
- SVG path data with letter-like sequences

Filter out known noise patterns. The closest capitalized name within 300 chars before each email is usually the staff member — but verify against role-based heuristics:

```python
import re

with open('/tmp/page.html') as f:
    html = f.read()

# Find all email positions in the raw HTML (DO NOT strip scripts)
email_positions = [(m.start(), m.group()) for m in 
    re.finditer(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', html)]

# Find all capitalized two-word patterns
name_positions = [(m.start(), m.group()) for m in 
    re.finditer(r'(?<![a-z])[A-Z][a-z]+ [A-Z][a-z]+(?![a-z])', html)]

# Known noise patterns (job titles, org names, navigation items)
NOISE_NAMES = {
    'Assistant Director', 'Production Manager', 'Physical Plant',
    'International Organ', 'Contact Michelle', 'Good Shepherd',
    'Episcopal Church', 'The Very', 'The Rev', 'Episcopal Preaching',
    'Office Administration', 'Adult Formation', 'About St',
    'View All', 'Search Site', 'Site Map', 'Cookie Policy',
    'All Rights', 'Monday Friday', 'Get In Touch', 'Quick Links',
    'Service Times', 'St Lukes', 'Visit Us', 'Stay Connected',
    'Facebook Twitter', 'Make Prayer', 'Plan Your', 'The Episcopal',
    'Support St', 'Your Support', 'Copyright 2026', 'We Worship',
    'Christian Formation', 'Parish Life', 'Music Ministry',
    'Youth Ministries', 'Children Ministries', 'Adult Ministries',
    'Pastoral Care', 'Outreach Ministries', 'Senior Warden',
    'Junior Warden', 'Prayer Shawl', 'Flower Guild', 'Altar Guild',
    'Finance Committee', 'Choir Rehearsal', 'Sunday School',
    'Holy Eucharist', 'Special Services', 'Parish Office', 'Office Hours',
    'Matthew Courchaine',  # appears but email belongs to production role
}

# Also skip role-based email local parts
ROLE_LOCALS = {'communications','info','office','contact','support',
               'noreply','webmaster','admin','hello','press','media',
               'hr','employment','gss','mdc'}

for e_pos, email in set(email_positions):
    local = email.split('@')[0].lower()
    if local in ROLE_LOCALS or re.search(r'@1x|@2x|\.png|\.jpg|user@domain', email):
        continue
    
    # Find closest name before email (within 500 chars for React chunks)
    candidates = [(n_pos, name) for n_pos, name in name_positions 
                  if 0 < e_pos - n_pos < 500 and name not in NOISE_NAMES]
    if candidates:
        closest = min(candidates, key=lambda x: e_pos - x[0])[1]
        print(f"{closest} → {email}")
    else:
        # For single-word or first-name-only emails, note for manual review
        print(f"[name unknown] → {email}")
```

### Step 4: Verify by checking the React chunk directly

The email data lives in a single large chunk. To get context around a specific email:
```python
chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.DOTALL)
for chunk in chunks:
    if '@stlukesatlanta.org' in chunk:
        for m in re.finditer(r'.{0,50}@stlukesatlanta\.org.{0,50}', chunk):
            print(f"Context: ...{m.group()}...")
```

### ⚠️ Pitfalls for Next.js RSC Sites

1. **DO NOT strip script tags** — the data is inside them. The standard approach of removing `<script>.*?</script>` will destroy all emails.
2. **No `__NEXT_DATA__`** — Next.js 13+ with streaming RSC uses `self.__next_f.push()`, not the traditional `__NEXT_DATA__` script tag.
3. **No clean JSON** — the data is not in `"name":"...","email":"..."` format. Names and emails are scattered across the React component tree.
4. **High noise ratio** — SVG path data, nav menus, and footer text produce many false-positive name matches. The NOISE_NAMES filter above is essential.
5. **Partial matches** — some email local parts don't match full names (e.g., `mark@stlukesatlanta.org`, `michael@stlukesatlanta.org`). These are valid staff emails but the name isn't extractable from proximity matching alone.

### Proven Yield (St. Luke's Atlanta)

| Email | Confirmed Name | Role |
|-------|---------------|------|
| swett@stlukesatlanta.org | Megan Swett | Staff |
| amelia@stlukesatlanta.org | Amelia Simmons | Staff |
| tori@stlukesatlanta.org | Tori Moore | Staff |
| Lennette@stlukesatlanta.org | Lennette Oliver | Staff |
| michelle@stlukesatlanta.org | Michelle Jemmott | Staff |

Plus ~15 additional @stlukesatlanta.org emails with names that couldn't be confirmed via proximity matching alone. Total email yield: ~23. Confirmed name matches: **5+**.

## Updated Proven Churches Table

| Church | CMS Type | Emails | Name Matches | Extraction Method |
|--------|----------|--------|-------------|-------------------|
| Peachtree Church | Squarespace | 9 | 9 | mailto-split |
| Trinity Presbyterian | Squarespace | 8 | 8 | mailto-split |
| St. Thomas the Apostle | StTACC CMS | 13 | 13 | grep + proximity |
| St. James UMC | Squarespace | 11 | 11 | mailto-split |
| CPC Atlanta | Squarespace | 13 | 13 | mailto-split |
| North Atlanta COC | CMS/JSON | 13 | 13 | `"name":"...","email":"..."` regex |
| **St. Luke's Atlanta** | **Next.js RSC** | **~23** | **5+** | **React hydration chunk + proximity** |
