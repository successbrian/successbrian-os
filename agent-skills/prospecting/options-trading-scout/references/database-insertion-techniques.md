# Database Insertion Techniques for Prospect Leads

## Core Insights from Options Trading Scout Session (Aug 26, 2026)

### psql RETURNING id Parsing
When using `INSERT ... RETURNING id`, the output includes headers and footers:
```
    id    
-----------
 123456789
(1 row)

INSERT 0 1
```
**Correct parsing:** Extract only the line that consists solely of digits.

### Email Validation to Filter Garbage
Always validate emails before insertion to avoid:
- Tracking domains: `sentry.io`, `mailgun.com`, `sendgrid.net`, `beehiiv.com`
- Corporate emails when personal email available  
- Local-parts that are all digits, hashes, or <30% letters

### +tag Email Collision Handling
Git emails like `first.last+gh@gmail.com` can collide with canonical `first.last@gmail.com`:
- Always check BOTH raw email AND canonical (stripped +tag) for dedup
- Never strip +tag before dedup; if normalizing, re-run dedup on normalized form

### Name Recovery Priority
When git commits lack full names:
1. Email local-part (most reliable): `john.doe@gmail.com` → John Doe
2. Git commit name (only if multi-token and real-name-like)
3. CamelCase splitting (use ONLY if email method fails)

### Verification After Insertion
Never verify by checking `status='new'` (enrichment loop changes this rapidly).
Verify using STABLE invariants:
- Row count in expected ID range
- `primary_email IS NOT NULL`
- `tags @> ARRAY['options_trading']`
- Email row count in `people.emails`