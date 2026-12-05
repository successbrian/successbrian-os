# WordPress Accordion Staff Page Extraction

## Pattern: Accordion-Item Split

Many WordPress churches use **Zurb Foundation Accordion** or similar accordion plugins to display staff. Each staff member's name, role, and email are within a single `<li>` DOM subtree — no proximity guessing needed.

## Structure

```html
<li class="accordion-item" data-accordion-item>
  <a class="accordion-title" href="...">Melanie Vaughn-Colwell</a>
  <div class="accordion-content" data-tab-content>
    ...<strong>Pastor — Worship, Pastoral Care, and Administration</strong>...
    <a href="mailto:melanie@oakhurstbaptist.org">melanie@oakhurstbaptist.org</a>
  </div>
</li>
```

## Python Extraction

```python
import re

def extract_accordion_staff(html):
    """Extract name, role, email from WordPress accordion staff pages."""
    chunks = re.split(r'<li[^>]*class="accordion-item"', html)
    results = []
    for chunk in chunks[1:]:
        # Name from accordion-title <a> text content
        name_match = re.search(
            r'class="accordion-title"[^>]*>\s*([A-Za-z][A-Za-z\s,.\-]+?)\s*</a>',
            chunk)
        # Role from <strong> near top of content block
        role_match = re.search(
            r'<strong>([A-Za-z][A-Za-z\s,.\-]+?)</strong>',
            chunk[:600])
        # Email from mailto link within same chunk
        email_match = re.search(
            r'mailto:([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            chunk)
        if name_match and email_match:
            results.append({
                "name": name_match.group(1).strip().title(),
                "email": email_match.group(1),
                "role": role_match.group(1).strip() if role_match else ""
            })
    return results
```

## Confirmed Working

| Church | URL | Staff | Emails | Date |
|--------|-----|:-----:|:------:|:----:|
| Oakhurst Baptist Church (Decatur/Atlanta GA) | oakhurstbaptist.org/staff | 4 | 4 | Jul 13, 2026 |

## Detection

Before scraping, test with curl. Look for:
- `<li class="accordion-item" data-accordion-item>` — Foundation Accordion
- `<a class="accordion-title"` — name location
- Roles in `<strong>` tags within same accordion section
- Emails in standard `mailto:` links within the content block

## Comparison to Other Patterns

| Pattern | DOM Boundary | Name Source | Complexity |
|---------|:------------:|:-----------:|:----------:|
| **Accordion** | `<li class="accordion-item">` | `<a class="accordion-title">` text | LOW |
| WPBakery | `<article class="our-team">` | `<h2>` in article | LOW |
| Squarespace image-block | Image block wrappers | `<h3>` in separate div | HIGH |
| Squarespace list-item | `<li class="list-item">` | `<h2 class="list-item-content__title">` | LOW |
