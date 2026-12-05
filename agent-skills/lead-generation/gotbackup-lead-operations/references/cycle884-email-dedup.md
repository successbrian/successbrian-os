# Cycle #884 Email Deduplication

## Problem
Same email address can belong to multiple `people.people` IDs. `fastexpert_realtor` in particular has duplicate rows per person (e.g., Mark Locher has IDs 238624725/238624612/238624611 all with `mark.locher@simplihOM.com`).

## Detection
```python
EMAIL_RE = re.compile(r'\|\s*([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\s*\|\|')
emails = [m.group(1).lower() for m in EMAIL_RE.finditer(content)]
dupes = len(emails) - len(set(emails))
```

## Prevention
During candidate collection, maintain an email set alongside the ID set:
```python
seen_emails = set(existing_emails)
for row in fresh_candidates:
    email_lower = row['email'].lower().strip()
    if email_lower in seen_emails:
        continue  # skip duplicate email
    seen_emails.add(email_lower)
```

## Special Case: Shared Household Emails
Some emails are legitimately shared (spouse, household). The anti-fabrication corroboration check should allow these when the same email maps to the same first_name across >=2 independent sources.

## Lesson
Email dedup is as important as ID dedup. Always check both.
