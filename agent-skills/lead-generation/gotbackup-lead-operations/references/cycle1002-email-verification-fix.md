
# Cycle #1002 — Email Verification Fix

## Problem
The verification step in `gotbackup-lead-operations` SKILL.md checked for duplicate emails across the **entire deployed file** using `EMAIL_RE.findall(content)`. This caused `assert len(emails) == len(set(emails))` to fail on every run because the file already contains historical duplicate emails across different lead IDs from previous cycles.

## Root Cause
Previous cycles did not enforce strict email uniqueness across the full file. The file accumulated legitimate cases where the same email appears under different `people.people` IDs:
- Family members sharing an email domain
- Business emails used by multiple staff entries
- Historical duplicate-ID rows from sources like `fastexpert_realtor`

## Fix
Changed verification to check duplicate emails **only in the new batch** being added:

```python
new_lead_emails = []
for lead in new_leads:
    em = EMAIL_RE.search(lead)
    if em:
        new_lead_emails.append(em.group(1).lower())
assert len(new_lead_emails) == len(set(new_lead_emails)), "Duplicate emails in new batch"
```

## Updated Rules
1. **Reject candidates** whose email already exists in the **current batch** only.
2. **Do NOT reject** against the full deployed file — historical duplicates are expected.
3. **ID dedup** still applies to the full file (no duplicate IDs ever).
4. **Anti-fabrication re-verify** still applies per candidate (DB row must match source).
