# Wellness/Health Non-Profit Staff Directory Discovery

**Discovered:** July 11, 2026 — Oliabo Chicago search cycle

## Source Class
Public health institutes, cancer support organizations, community health centers, and wellness non-profits that publish staff rosters with names, email addresses, and roles in clean HTML.

## Why This Class Exists
Unlike commercial businesses (gyms, yoga studios, wellness centers) that hide behind contact forms, non-profit and public health organizations **want** their staff contact info public — it serves their mission of community accessibility. This makes them a high-yield, low-effort source class.

## Proven Example: PHIMC (Public Health Institute of Metropolitan Chicago)

**URL:** `https://phimc.org/about/people/`
**Discovered via:** `site:.org/about/people/ Chicago health wellness staff` (DuckDuckGo, succeeded before Variant B degradation)
**Yield:** 11 real staff emails

### Staff Profiles Found

| Name | Email | Role |
|------|-------|------|
| Karen A. Reitan | karen.reitan@phimc.org | President & CEO |
| Dan'iel Kendricks | daniel.kendricks@phimc.org | Chief Program Officer |
| Jay Diaz | jay.diaz@phimc.org | Program Coordinator — The Alliance |
| Julio Flores | julio.flores@phimc.org | Program Director — The Alliance |
| Tevin Giles | tevin.giles@phimc.org | Outreach & Prevention Specialist |
| Bryan Gooding | bryan.gooding@phimc.org | Program Director — Public Health Practice |
| James Lones | james.lones@phimc.org | Program Manager — Next Generation Wellness Network |
| Meghana Menon | meghana.menon@phimc.org | Managing Director — Community Health Innovation |
| Katie Morin | katie.morin@phimc.org | Managing Director — Public Health Practice |
| RoiAnn R. Phillips | roiann.phillips@phimc.org | Managing Director — Communications |
| Brittany Spralls | brittany.spralls@phimc.org | Program Manager — Community Reentry Project |

### HTML Structure

The PHIMC page uses WordPress with a clean staff profile grid:
```html
<div class="row staff-profile">
  <div class="col-sm-9">
    <h4>Karen A. Reitan, President & CEO</h4>
    <p class="profile-contact">
      <i class="fa fa-phone-square"></i>: 312.620.4845<br />
      <i class="fa fa-envelope"></i>:
      <a href="mailto:karen.reitan@phimc.org" ...>karen.reitan@phimc.org</a>
    </p>
  </div>
</div>
```

Each profile block contains exactly one person with name (h4), phone, and email (mailto link). Split HTML on `<div class="row staff-profile">` to isolate individual profiles.

### Extraction Script (cron-mode safe)

```python
import re

with open('/tmp/page.html', 'r') as f:
    html = f.read()

profile_blocks = re.split(r'<div class="row staff-profile">', html)
pairs = []
for block in profile_blocks[1:]:
    name_match = re.search(r'<h4>([^<]+)</h4>', block)
    email_match = re.search(r'href="mailto:([^"]+)"', block)
    phone_match = re.search(r'fa-phone-square[^>]*>:\s*([\d.]+)', block)
    
    if name_match and email_match:
        name = name_match.group(1).split(',')[0].strip()
        name = re.sub(r'^(Dr\.|Dr)\s+', '', name).strip()
        email = email_match.group(1).strip()
        phone = phone_match.group(1).strip() if phone_match else ''
        pairs.append((name, email, phone))

for name, email, phone in pairs:
    print(f"NAME: {name} | EMAIL: {email} | PHONE: {phone}")
```

## Search Queries That Work (when search engines cooperate)

1. `site:.org/about/people/ [city] health wellness staff`
2. `site:.org/about/our-team [city] health`
3. `site:.org/staff [city] cancer wellness OR public health`
4. `[city] "public health" institute staff director email`
5. `[city] "cancer support" "our team" staff`

## Candidate Organizations for Future Cycles

| Organization | URL Pattern | Expected Yield |
|-------------|-------------|----------------|
| Cancer Wellness Center | `cancerwellness.org/about/our-team/` | 5-15 (mostly JS-rendered) |
| All Chicago | `allchicago.org/about-all-chicago/executive-team/` | 3-8 |
| HealthConnect One | `healthconnectone.org/about-us/our-staff/` | 3-10 (JS-rendered shell) |
| Hult Center for Healthy Living | `hulthealthy.org/about/our-team/` | 5-12 |
| Saint Anthony Hospital Leadership | `sahchicago.org/about-us/leadership-team` | 5-10 |

**Note:** Many wellness non-profit pages use JS frameworks (React, Next.js) where emails are embedded in hydration chunks rather than plain HTML. Use the React/Next.js extraction pattern (grep for escaped JSON in `self.__next_f.push` chunks) when curl returns a JS shell.

## Insert Pattern

```sql
INSERT INTO lead_scraper.oliabo_leads 
(city, full_name, email, phone, source, notes, quality_score, status, metadata)
SELECT
'chicago', '{safe_name}', '{email}', '{phone}', '{source_name}',
'Staff at {org_name} - {safe_role}', 70, 'new',
'{{"occupation": "public_health", "relevance": "high", "organization": "{org_short}", "role": "{safe_role}"}}'::jsonb
WHERE NOT EXISTS (
    SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = '{email}'
);
```

**Dual-write note:** Only insert into `ecosystem_central.lead_scraper.oliabo_leads`. The `people_unified.lead_scraper.oliabo_leads` has a different schema (no `quality_score`, no `metadata`, no SERIAL `id`) and will fail on direct insert. See chicago-scout-cycle Pitfall #24 for the schema mismatch.

## Quality Scoring
- Base: 70 (verified real person, professional email, health-related role)
- Boost to 75 if page includes direct phone number (confirmed real contact)
- Boost to 80 if the person's role is directly wellness-related (e.g. Program Manager — Wellness Network)

## Related Skills
- `lead-finding-free-sources` — umbrella skill (this is a reference file)
- `chicago-scout-cycle` — cycle-specific implementation
- Source Type 1 (Church Staff Directories) — closest pattern, same extraction technique
- Source Type 10I (NPI Registry) — different: licensed providers, no emails
