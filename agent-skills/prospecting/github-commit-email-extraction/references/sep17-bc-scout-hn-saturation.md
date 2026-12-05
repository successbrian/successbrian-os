# HN Founder Pool Saturation Data — Sep 17, 2026

## Business Credit Scout Session Sep 17 2026

**Session date:** September 17, 2026
**Goal:** 5-10 new business credit prospects
**Sources attempted:** HN Algolia, HN Firebase, GitHub commits, GitHub repo clones, Reddit, Twitter

### Results by Source

| Source | Checked | Valid Leads | NEW (not in DB) | New Rate |
|--------|---------|-------------|-----------------|----------|
| HN Show HN → GitHub commits | 49 founders | 13 | 1 (Charlie Ma) | 93% overlap |
| HN Firebase about-field | 45 founders | 3 | 1 (Dipankar Sarkar) | 93% overlap |
| HN Algolia comment phrases | 10+ queries | 0 | 0 | 100% saturated |
| GitHub repo clone (WooCommerce depth 50) | 1 repo | 10 | 3 (Bogdan, Tung, Hannah) | **30% new** |
| GitHub repo clone (ERPNext) | 1 repo | 15 | 0 | 100% overlap |

### Key Finding

**HN founder pool is 93% saturated.** GitHub repo clones on SMB verticals yield 30% NEW contacts — 4x better than HN pipeline.

### HN About-Field Name Recovery

When HN about-field has a website URL but no explicit name (e.g., `https://www.dipankar.name`), scrape the website for `<title>` and `<meta name="author">` tags. This recovered "Dipankar Sarkar" from HN handle "ticktockten".

### Source Priority (Revised Sep 17)

1. GitHub repo clone on SMB/CRM/POS/HR/Fleet verticals (30% new yield)
2. HN Firebase about-field (7% yield)
3. HN Show HN → GitHub commits (93% overlap)
4. HN Algolia comment phrases (saturated, avoid)
5. Reddit/Twitter (dead)