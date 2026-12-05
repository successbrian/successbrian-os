# Sep 11 2026 — Mixed-source acceptance gate

## Why this exists

A live HN pass and a cached GitHub pass produced 11 raw inserts. QA found two false positives:

- A HN `Ask HN: Who wants to be hired?` comment contained a personal email, but the author was a job seeker, not a business-credit prospect.
- A GitHub committer had a surname-in-domain score of 3, but the address was an employee machine address (`mcarr-mac.qualcomm.com`), not an owner contact.

After rejection, 9 prospects remained. The durable lesson is to gate on intent and contact ownership before insertion, then report retained prospects rather than raw insert count.

## Candidate rejection rules

Reject a candidate when the source text contains job-seeking or hiring intent, especially combinations of:

- `who wants to be hired`
- `open to ... roles`
- `willing to relocate`
- `visa sponsorship`
- `resume/CV`
- `seeking work`
- `available for`
- `contract or full-time`
- `currently at <employer>` together with a hiring signal

Reject employee-machine or internal addresses when the domain contains labels such as:

`mac`, `laptop`, `desktop`, `workstation`, `roam`, `vpn`, `corp`, `internal`, `lan`, `local`, `intranet`, `guest`

Keep the existing role-email, university, government, bot, placeholder, and invalid-domain filters active.

## Safe workflow

1. Discover candidates from the requested sources; use the documented free fallback source when a source is unavailable rather than inventing contacts.
2. Apply intent and contact-ownership filters before DB writes.
3. Deduplicate by normalized email.
4. Insert only candidates that pass all gates.
5. Verify each retained row by joining `people.people` to `people.emails` and checking source plus `business_credit` tag.
6. Re-open the raw source evidence for every retained candidate; reject or correct any row whose display name, email, or intent does not match.
7. Report the retained count and names/emails. Do not report the pre-QA insert count as the result.

## Verification SQL pattern

```sql
SELECT p.id, p.first_name, p.last_name, e.email, p.status
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE p.source = 'credit-scout'
  AND p.tags @> ARRAY['business_credit']::text[]
  AND e.source = 'credit-scout'
ORDER BY p.id DESC;
```

## Pitfall

Founder-grade scoring is a ranking signal, not proof of business ownership. A personal-looking address can still belong to an employee, contractor, or job seeker. The source context must pass the intent gate.
