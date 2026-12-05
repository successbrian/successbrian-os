# WordPress WPBakery/Visual Composer Staff Page Extraction

**Discovered:** Jul 12, 2026 (Woodmont Christian Church, Nashville TN)
**Yield:** 23 staff found (21 filtered/inserted)
**CMS:** WordPress + WPBakery Page Builder (Visual Composer)

## The Technique

WordPress sites using WPBakery generate predictable HTML with a distinct structure:

```
<article class="our-team">
  <h2><a href="/staff-slug">Dr. Clay Stauffer</a></h2>
  <h5>SENIOR MINISTER</h5>
  <p>Bio text...</p>
  <a class="vc_icon_element-link" href="mailto:cstauffer@woodmontcc.org"></a>
</article>
```

The block-per-staff structure makes extraction straightforward — split on `<article class="our-team">` rather than trying proximity matching or mailto-splitting.

## Extraction Pattern (Python)

```python
import re, json, html

with open('/tmp/page.html') as f:
    raw_html = f.read()

# Remove script/style noise
raw_html = re.sub(r'<script[^>]*>.*?</script>', '', raw_html, flags=re.DOTALL)
raw_html = re.sub(r'<style[^>]*>.*?</style>', '', raw_html, flags=re.DOTALL)

staff = []
blocks = re.split(r'<article class="our-team">', raw_html)

for block in blocks[1:]:
    # Name from h2 — handles both <h2>Name</h2> and <h2><a>Name</a></h2>
    name_m = re.search(r'<h2[^>]*>(?:<a[^>]*>)?([^<]+)(?:</a>)?</h2>', block)
    if not name_m:
        continue

    # Clean honorific prefixes
    name = name_m.group(1).strip()
    name = html.unescape(name)
    for prefix in ['Dr. ', 'Rev. ', 'Mr. ', 'Mrs. ', 'Ms. ', 'Pastor ']:
        if name.startswith(prefix):
            name = name[len(prefix):]

    # Role from h5
    role_m = re.search(r'<h5[^>]*>([^<]+)</h5>', block)
    role = role_m.group(1).strip() if role_m else ''

    # Email from vc_icon_element-link mailto
    email_m = re.search(r'href="mailto:([^"]+)"', block)
    email = email_m.group(1).strip() if email_m else ''

    if name and email:
        # Skip personal emails (non-org domain for staff)
        if email in ('da6223mitch@bellsouth.net',):
            continue

        first = name.split()[0]
        last = ' '.join(name.split()[1:]) if len(name.split()) > 1 else ''
        staff.append({'first_name': first, 'last_name': last,
                       'full_name': name, 'role': role, 'email': email})

print(json.dumps(staff, indent=2))
print(f"\nTotal: {len(staff)}")
```

## Identifying WPBakery Sites

| Signal | Example |
|--------|---------|
| HTML class `wpb_row`, `vc_row`, `wpb_column` | Common WPBakery framework classes |
| `vc_icon_element-link` class on mailto anchors | Email links wrapped in icon elements |
| `<article class="our-team">` blocks | Staff members in article elements |
| URL path `/wp-content/` or `?page_id=` | WordPress indicators |
| `visual-composer` or `wpbakery` in page footer/inspector | Direct CMS identification |

WPBakery is extremely common — estimates suggest 30-40% of WordPress church websites use it.

## Proven Examples

| Church | URL | Yield | Domains | Notes |
|--------|-----|-------|---------|-------|
| Woodmont Christian Church (Nashville TN) | woodmontchristian.org/staff | 23 staff (21 valid) | @woodmontcc.org, @gmail.com, @yahoo.com | ✅ Re-verified Jul 13, 2026. `<h2><a>` name format. Filtered personal/wrong emails. |

## Variations to Check

Some WPBakery church sites use different element classes:
- `.vc_icon_element` wrapper with `.vc_icon_element-link` for the mailto anchor — **standard**
- Some omit the wrapper, using raw `<a href="mailto:...">` inside the article block
- Role may be in `<h4>` instead of `<h5>`, or in `<span class="role">`
- Name may be an `<h3>` instead of `<h2>` — check both
- Names may be inside `<h2><a href="...">Name</a></h2>` (most common) or directly in `<h2>Name</h2>` (less common)

## Pitfalls

- **Duplicate emails** — Some staff pages put the same email on multiple elements (photo + name can both link to mailto). Dedup by email address.
- **Role-based emails** — Some staff use `av@church.org` (A/V director), `info@`, etc. Filter against the role-based list before inserting.
- **Personal vs work emails** — Some staff use personal Gmail/Yahoo addresses for their work role. Decide per-use-case whether to include.
- **Wrong-name mapping** — If names and emails are in separate DOM subtrees (Squarespace image blocks), the mailto-split technique cannot reliably match. Use WPBakery's `<article>` block structure instead — it's block-per-person.
- **HTML entities in names** — `&amp;` appears in roles like "Center for Hope &amp; Healing". Use `html.unescape()` to decode.
- **ON CONFLICT DO NOTHING doesn't dedup on people.people** — The table has no unique constraint on email+first_name. Pre-check existing emails or dedup after insert.
