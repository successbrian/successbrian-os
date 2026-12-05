# BC Scout — Sep 20, 2026 Cycle

## Source Status

| Platform | Status | Detail |
|----------|--------|--------|
| Reddit | ❌ 403 | IP-level block across smallbusiness, entrepreneur, startups, BusinessCredit, business |
| Twitter/X | ❌ 401 | No bearer token |
| HN Algolia comment phrase | ❌ Saturated | 0/19 query sets, 9,800+ DB hits |
| HN Firebase about-field | ⚠️ Garbage | 50%+ malformed names, parse from email local-part only |
| HN Show HN → GitHub commits | ⚠️ 90%+ saturated | All HN sources overlapping DB; 0 net-new from author matching |
| GitHub repo cloning | ✅ PRIMARY | Direct clone yields fresh prospects across verticals |
| GitHub commit email API | ✅ 10/min, 60/hr | 53/60 remaining at session start |

## Results

- 10 net-new prospects (IDs 290790014-290790054)
- Source breakdown: fluent_fluent repo (8 net-new), frappe_erpnext repo (4 net-new)
- DB count: 9,962 -> 9,972 (+10)
- Emails: 9,595 -> 9,603 (+8, one person has 2 emails)
- All 10 enriched by pipeline within minutes of insert

## Method Detail

### HN Show HN -> GitHub (Attempted, Saturated)
- 3 HN Algolia queries for Show HN stories in AI/ML/dev/founder topics -> 35 unique authors
- GitHub profile lookups via core API: 26 profiles found
- GitHub search/commits API for HN authors: 10 queries (10 search API calls consumed)
- Result: 15 HN commit candidates but ALL 90%+ overlapped existing DB

### GitHub Repo Cloning (WORKING)
- fluent_fluent (AI/SaaS tools): 13 valid commit emails -> 8 NET NEW
- frappe_erpnext (ERP/SMB): 30+ valid emails -> 4 NET NEW (after dedup)
- ODOO: 43 emails -> 0 net-new (heavily mined)
- InvoiceShelf: 1 email -> 0 net-new (already in DB)
- close.io: private repo, inaccessible

### ERPNext Name-From-Email Pattern
ERPNext/Frappe contributors use GitHub usernames as commit author names (single tokens like 'pandiyan', 'nareshkannasln') but email local-parts encode real names:
- pandiyanpalani37@gmail.com -> Pandiyan Palani
- nareshkannashanmugam@gmail.com -> Naresh Kannan (long name)
- jatinsarna8@gmail.com -> Jatin Sarna
- khushirawat23@navgurukul.org -> Khushi Rawat

When commit author names are unusable (single-token), derive names from email local-part by splitting on '.', '_', '-'. Pattern specific to Indian developer communities in ERPNext/Frappe ecosystem.

## Key Pitfalls

1. Subprocess psql batch IN-clause false negative: Python subprocess with psql -c "SELECT ... IN (...)" reports emails as NOT in DB when they ARE. Individual email checks (WHERE email='...' LIMIT 1) are reliable.

2. GitHub search API: 10/60 calls consumed for HN author matching. Core API (60/hr) unaffected.

## SBOS Writes

- public.second_brain ID 906 — BC Scout Wave 2 — 10 Net-New Prospects
- public.knowledge_bridge ID 2050 — fleet broadcast
- public.agent_dreams ID 545 — session dream
