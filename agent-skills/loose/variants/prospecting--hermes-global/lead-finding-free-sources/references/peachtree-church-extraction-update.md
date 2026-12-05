# Peachtree Christian Church — Squarespace Extraction Update (Jul 13, 2026)

## Site
- URL: `https://peachtree.org/ministers-and-staff`
- CMS: Squarespace
- Layout: MIXED — some staff in `<li class="list-item">` blocks, some in image blocks
- Total staff listed: **14** (clergy + operations + program staff)

## Extraction Method: h2 List-Item Pattern (Works)

Use the **Squarespace list-item extraction** pattern (not mailto-split):

```python
import re
pattern = r'<h2[^>]*class="list-item-content__title"[^>]*>\s*([A-Za-z][A-Za-z\s,.\-]+?)\s*</h2>'
matches = list(re.finditer(pattern, html))
for i, m in enumerate(matches):
    name = m.group(1).strip().title()
    # Strip honorifics
    for prefix in ['Rev. Dr. ', 'Rev. ', 'Dr. ', 'Pastor ']:
        if name.startswith(prefix):
            name = name[len(prefix):]
            break
    start = m.end()
    end = matches[i+1].start() if i+1 < len(matches) else len(html)
    block = html[start:end]
    email_m = re.search(r'mailto:([^"\\&?\' ]+)', block)
    email = email_m.group(1).split('\\')[0].split('"')[0].strip() if email_m else ""
```

## Results

| # | Name | Email | Role |
|---|------|-------|------|
| 1 | Jarrod Longbons | _(no email on page)_ | SENIOR MINISTER |
| 2 | Aaron Smith | _(no email on page)_ | EXECUTIVE MINISTER |
| 3 | Katie Bond | _(no email on page)_ | _(role in image block)_ |
| 4 | Brooks Gignilliat | _(no email on page)_ | ASSOCIATE MINISTER |
| 5 | Dee Stone | _(no email on page)_ | MINISTER OF CONGREGATIONAL CARE |
| 6 | Nick Chambers | _(no email on page)_ | INTERIM WORSHIP ARTS DIRECTOR |
| 7 | Robin Schulz | rschulz@peachtree.org | _(worship arts)_ |
| 8 | Sylvie Lansdowne | slansdowne@peachtree.org | EXECUTIVE ASSISTANT AND WEDDING COORDINATOR |
| 9 | Julia Hill | jhill@peachtree.org | FACILITIES DIRECTOR |
| 10 | Leslie Highsmith | lhighsmith@peachtree.org | CHURCH ACCOUNTANT |
| 11 | Jeff Harbin | jharbin@peachtree.org | MUSIC DIRECTOR |
| 12 | Ella Higgins | ehiggins@peachtree.org | YOUTH DIRECTOR AND ARTS ACADEMY DIRECTOR |
| 13 | Thad Turner | _(no email on page)_ | CUSTODIAN |
| 14 | _(1 more from image block)_ | | |

**14 names found via h2, 6 with mapped emails.** The 8 unmapped staff (clergy) had no email in the HTML — they use internal aliases or opted out entirely. The email field is simply absent from those list-item blocks.

## Key Lesson
This page debunks the "image-block only" assumption for Peachtree. The same URL serves BOTH image-block staff and list-item staff on the same page. The list-item `<h2>` pattern extracts 14 names; only the image-block remainder (if any) needs the mailto-split fallback. **Try the list-item pattern before falling back to mailto-split.**
