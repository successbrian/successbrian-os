# Multi-Signal Entity Overlap Verification

Use this when evaluating possible duplicate or split person records before any merge, split, relink, purge, or other mutation.

## Evidence hierarchy

Anchor on a valid personal email, then corroborate with normalized physical address and exact normalized phone.

- email + normalized address + normalized phone across differently named records: strongest near-duplicate/same-person signal;
- email + normalized address without phone: strong;
- email + normalized phone without address: possible, review required;
- normalized address + phone without email: household signal, not identity proof;
- phone alone: ignore for identity resolution.

Phone-only matching is unsafe because numbers are shared within households and recycled. Per-person phone uniqueness remains `(person_id, normalized_phone)`; do not make phone globally unique.

## Scan design

1. Exclude malformed, role-account, placeholder, and numeric-only local-part emails.
2. Group valid personal emails case-insensitively and retain only emails associated with multiple `person_id` values.
3. Build one `(email, person_id)` table.
4. Build a distinct `person_id` set before joining addresses or phones. This prevents a person with multiple shared emails from being multiplied into every address and phone row.
5. Normalize addresses using trimmed lowercase street, city, and state; normalize phone to digits before exact comparison.
6. Form ordered pairs with `p1 < p2`.
7. Report distinct pair counts for:
   - email only;
   - email + address;
   - email + phone;
   - email + address + phone.
8. Keep the scan read-only and use temporary tables or a materialized working set for large databases.

## Verification gate

Before running a large production scan:

1. Check that the canonical SQL contains the distinct-person set and exact phone normalization.
2. Run an isolated fixture containing:
   - a role email that must be excluded;
   - a placeholder email that must be excluded;
   - a numeric local part that must be excluded;
   - duplicate email rows for one person;
   - one email-only pair;
   - one email+address pair;
   - one email+phone pair;
   - one all-three-signal pair.
3. Assert exact expected counts, not merely a successful SQL exit code.
4. Run the production query read-only and spot-check several triple matches by printing the shared email, address, phone, names, source, and observation timestamps.
5. State explicitly that this is ad-hoc verification unless a project test suite was actually executed.

## Pitfalls

- Shared email is not automatically proof of identity: family plans, household inboxes, business addresses, typo domains, and recycled accounts create false positives.
- Do not compare only the last four phone digits.
- Do not collapse records globally by phone.
- Do not count email values and call them duplicate people; report distinct person pairs separately.
- Do not mutate identity links from overlap counts alone. Quantify, sample, preserve provenance and timestamps, then obtain separate approval for destructive work.
- A successful query proves syntax and execution, not semantic correctness. Exact fixture assertions and real-row spot checks are required.
