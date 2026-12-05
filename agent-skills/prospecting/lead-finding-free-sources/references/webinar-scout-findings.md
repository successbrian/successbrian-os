# Webinar Scout Findings — Platform Analysis & Working Patterns

## Executive Summary
Webinar prospecting faces the same platform restrictions as business credit and real estate prospecting. Major platforms (Reddit, LinkedIn, Twitter) have robust anti-bot protection. Success comes from targeting simple HTML websites hosting contact pages.

## Platform Restrictions (June 2026)

| Platform | Access Model | Notes |
|----------|--------------|-------|
| Reddit r/webinar | Network policy | Code 019f0a0d blocks curl access |
| LinkedIn webinar groups | Auth required | Contact details behind login walls |
| Twitter/X webinar hosts | Rate limited | Bot protection triggers quickly |
| Major webinar platforms | Protected | No public email extraction possible |

## Working Source Pattern: Individual Practitioners

**Search queries that yield working sites:**
```
"webinar coach" contact email
"webinar consultant" contact
"virtual event host" [city] contact
"webinar production" studio contact
```

**Target platforms (exposes emails):**
- Weebly sites (.weebly.com) — contact pages often show emails directly
- Wix sites (.wixsite.com) — contact forms sometimes embed emails in HTML
- Simple WordPress blogs — contact pages with visible emails
- Individual professional websites with "contact" or "connect" pages

## Discovered Webinar Professionals (June 27, 2026)

### Platform-level Contacts Found
| Name | Source | Contact | Notes |
|------|--------|---------|-------|
| Dave Clark | clarkwebinarconsulting.com | contact@clarkwebinarconsulting.com | Webinar business consultant |
| Team | webinarexperts.co.uk | sayhello@webinarexperts.co.uk | Webinar expert collective |
| Team | rallypointwebinars.com | contact@rallypointwebinars.com | Virtual event platform |
| Team | summitmgt.com | info@summitmgt.com | Event management |

### Individual Practitioners (via LinkedIn search)
| Name | Role | Email Found | Notes |
|------|------|-------------|-------|
| Jennifer Dyson | Webinar Consultant | sayhello@webinarexperts.co.uk | WebinarExperts UK |
| Sharon McKee | Webinar Presenter | - | Career transition coach |
| Amanda Goldman-Petri | Presenter/Coach | - | Wellness webinar host |

## Search Strategy Recommendations

1. **Primary:** `"webinar coach" contact email` — finds individual practitioners
2. **Secondary:** `"virtual event host" contact` — broader event industry
3. **Tertiary:** `"Zoom webinar" presenter contact` — platform-specific searches

## Quality Assessment

Webinar prospects vary by source:
- **High value:** Individual consultants with published email addresses
- **Medium value:** Event production companies (team@ emails, good for B2B)
- **Low value:** Generic platform contacts without real person association

## Database Integration

All webinar scout finds should write to `people_unified` using the standard pattern:

```sql
INSERT INTO people.people (id, first_name, last_name, source, tags, status)
VALUES ((SELECT nextval('people.people_id_seq')), 'First', 'Last', 'webinar-scout', ARRAY['webinar'], 'new');

INSERT INTO people.emails (person_id, email, source) VALUES (ID, 'email', 'webinar-scout') ON CONFLICT DO NOTHING;
```

Note: The `people.people_id_seq` sequence MUST be used explicitly. See `references/db-sequence-pitfall.md` for details.