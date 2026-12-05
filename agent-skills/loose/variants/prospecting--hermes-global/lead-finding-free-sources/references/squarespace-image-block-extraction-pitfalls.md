# Squarespace Image-Block Staff Page — Extraction Pitfalls

## Peachtree Christian Church Case (Jul 13, 2026)

**URL:** `https://peachtree.org/ministers-and-staff`
**Result:** 6 mailto emails found, only 3 staff names extractable via heading-tag proximity matching.

### What Worked
- Mailto link extraction: `grep -oiP 'mailto:[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'` found all 6
- H2/H3 proximity matching found 3 of 6 names (Leslie Highsmith, Jeff Harbin, Ella Higgins) — these were in `<h2>` tags within ~500 chars of their mailto link

### What Failed
- 3 of 6 emails (rschulz@peachtree.org, slansdowne@peachtree.org, jhill@peachtree.org) had NO heading tags (h2/h3/h4) within 2000 chars preceding the mailto link
- The names were likely in `<figcaption>` elements, image `alt` text, or a different DOM subtree not reachable by simple regex proximity matching

### Root Cause
Squarespace image-block layouts can store names in:
- `<h2 class="list-item-content__title">` (the common list-item pattern — documented in main skill)
- `<figcaption>` (image caption, not a heading tag)
- `alt="Name"` on an `<img>` tag (image metadata only)
- Inline text inside a `<p>` or `<div>` with no semantic heading tag

The mailto links live in a separate DOM subtree (often inside a `.vc_icon_element-link` or similar wrapper) — so splitting on `mailto:` and scanning backward misses names that aren't in heading tags.

### Workarounds
1. **Check figcaption and alt text** — extend the regex to search for `<figcaption[^>]*>([^<]+)</figcaption>` and `alt="([^"]+)"` in the chunk
2. **Browser-mode extraction** — use `browser_navigate` + `browser_snapshot(full=true)` to get the rendered accessibility tree where names appear as visible text
3. **Partial acceptance** — insert the email-only records as `status='pending'` with a note `"email_from_squarespace_image_block_name_unfound"` — enrichment pipeline can fill the name later
4. **Accept name from URL pattern** — sometimes the staff member's name appears in a URL fragment or query param near their bio block; check for `/staff/firstname-lastname` patterns in nearby `<a href>` links

### Detection Pattern (Python)
```python
import re

# After extracting mailto emails, check what names are available
h_names = re.findall(r'<h[234][^>]*>([A-Z][a-z]+ [A-Z][a-z]+(?: [A-Z][a-z]+)?)</h[234]>', chunk)
figcaptions = re.findall(r'<figcaption[^>]*>([A-Z][a-z]+(?: [A-Z][a-z]+)+)</figcaption>', chunk)
alts = re.findall(r'alt="([A-Z][a-z]+ [A-Z][a-z]+(?:\s*–\s*\w+)?)"', chunk)

name = h_names[-1] if h_names else (figcaptions[-1] if figcaptions else (alts[-1] if alts else "unknown"))
```

### Squarespace List-Item Layout (Alternative)
Some Squarespace sites use a `<li class="list-item">` layout where each staff member is in its own `<li>` element with:
- `<h2 class="list-item-content__title">` for the name
- `<div class="list-item-content__description">` for role + email
- Mailto link inside the same `<li>` subtree

In this layout, the name IS in a heading tag and IS in the same DOM subtree — the mailto-split technique works perfectly here. The Peachtree Christian Church page uses the **image-block** layout (not list-item), which is harder to extract.
