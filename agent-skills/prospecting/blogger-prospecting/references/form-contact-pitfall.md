# Form-Contact Page Pitfall

**Status:** Confirmed Sep 19 2026
**Impact:** Wastes 15-30 minutes per site if you try to extract email from POST forms

## The Problem

Some blog about/contact pages have an "Email" or "Contact" link that is a POST form action (`<form action="...">`), NOT a `mailto:` link. The email address is rendered as a clickable link that triggers a form submission rather than opening an email client.

## How to Detect

Before investing time in any contact page, run this Python check first:

```python
import urllib.request, re
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, timeout=15) as resp:
    html = resp.read().decode('utf-8', errors='ignore')
    mailtos = re.findall(r'mailto:([\w.+-]+@[\w-]+\.[\w.-]+)', html)
    forms = re.findall(r'action=[\"\'](.*?)[\"\']', html)
    if not mailtos and forms:
        pass  # POST form contact — SKIP, don't spend time here
```

## Confirmed Affected Sites

- **invertedpassion.com** — "email" link is a form POST action, HTML source has zero mailto links
- **allaboutken.com/contact** — returns 404 (broken link)

## What to Do Instead

1. Check the HN user profile about field for email FIRST (before visiting the site)
2. If no HN email, check blogs.hn directory for the same domain
3. Try root page (`/`) — sometimes footer has mailto
4. If still no email, move on — don't spend more than 5 minutes on form-based sites
