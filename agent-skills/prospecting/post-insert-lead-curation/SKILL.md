---
name: post-insert-lead-curation
description: "Review auto-inserted leads before enrichment or outreach."
version: 1.0.0
author: Altair / SuccessBrianOS
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Post-Insert Lead Curation

> **Use when:** a prospecting script auto-inserted a batch of leads and you need to
> quality-review them before enrichment or outreach.

## Trigger

- Cron/script just inserted N prospects and you need to verify quality.
- Pre-enrichment gate: bad rows waste enrichment budget and create noise.
- Pre-outreach gate: outreach to pseudonyms, corporate employees, or students
  damages sender reputation.

## Workflow

### 1. Query the fresh batch

```sql
SELECT p.id, p.first_name, p.last_name, e.email, p.source, p.tags
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.source = '<source>' AND p.status = 'new'
ORDER BY p.id DESC
LIMIT <batch_size>;
```

### 2. Run quality checks

For each row, evaluate:

| Check | Reject if |
|-------|-----------|
| **Name quality** | Display name is a single handle/pseudonym, or parsed name is garbage (concatenated surname, role words, non-name tokens). |
| **Email match** | Email local part is a role alias (`commits`, `accounts`, `billing`) or doesn't relate to the person name. |
| **Corporate domain** | Domain belongs to a large employer where the person is an employee, not an independent owner. |
| **Edu/gov** | `.edu`, `.ac.`, `.gov`, `.mil` etc. — students and public-sector are off-target for business-credit. |
| **Startup TLD** | `.ai`, `.io`, `.dev`, `.app`, `.tech`, `.co`, `.gg`, `.xyz`, `.vc` — usually funded startups, not SMB owners. |
| **Leading digit** | Email local starts with a digit — typically spam/anonymized. |
| **Hex local** | Local part is 6+ hex chars — anonymized git hash emails. |

### 3. Delete rejected rows (correct order)

Because `people.tasks` may reference the person via trigger-created enrichment tasks,
delete in this order inside one transaction:

```sql
BEGIN;
DELETE FROM people.emails WHERE person_id = <ID>;
DELETE FROM people.tasks WHERE person_id = <ID>;
DELETE FROM people.people WHERE id = <ID>;
COMMIT;
```

> **Never DELETE non-`new` rows.** If enrichment already flipped status to `enriched`,
> update or merge instead of deleting.

### 4. Merge same-person duplicates

If the same person has multiple emails across rows:
- Keep the row with the best email (personal provider > corporate).
- Re-point the secondary email(s) to the surviving person row.
- Set orphan row status to `rejected`.

```sql
-- Example: merge person B into person A
UPDATE people.emails SET person_id = <A_id> WHERE person_id = <B_id>;
DELETE FROM people.tasks WHERE person_id = <B_id>;
UPDATE people.people SET status = 'rejected' WHERE id = <B_id>;
```

### 5. Verify survivors

```sql
SELECT p.id, p.first_name, p.last_name, e.email, p.tags
FROM people.people p
JOIN people.emails e ON p.id = e.person_id
WHERE p.source = '<source>' AND p.status = 'new'
  AND p.id >= <min_id_of_this_batch>
ORDER BY p.id;
```

## Common Pitfalls

- **Boutique-agency employees**: Small agency domains (`spatie.be`, `ivaldi.nl`) are
  often the OWNER themself = KEEP. Large BPO/corporate domains (`ipexia.com`) =
  employee = reject. Distinguish by org size, not domain age.
- **Stage names / handles**: Git display names like "Moon Shadow" or single-word
  handles can be pseudonyms. If the email is name-consistent it may still be real,
  but verify before keeping.
- **3-part names**: Paternal surname usually matches the email local. For
  "First Middle Last", prefer `first_name=First`, `last_name=Last` (paternal).
- **Surname-first order**: Persian/Arabic names may appear as "Surname Given" in
  git. Known given-name markers (Mohammad, Ali, Ahmed, Hassan, Reza) at the end
  of a 2-part name signal reversal — flip to Given Surname.
- **Email-local suffix**: `<name>.officials@gmail.com` is a fan-page/handle, not
  primary — lower quality but not always reject.

## Email Contactability Gap — Ingestion-First Validation
**Critical: 71% of Got Backup leads lack primary emails. Oliabo verified leads show zero emails sent. Lead-capture pipelines may hold 58,657 valid emails but outreach has been shut for 20+ days.**

**Pitfall: treating email validation as a post-insert curation step.** By the time leads reach the curation gate, they are already in the enrichment queue, wasting budget on records that will never be reachable.

**Resolution: enforce email presence as a gatekeeper at ingestion.**

- **Add `primary_email IS NOT NULL` filter** to the lead-insertion SQL/query before records enter the people tables.
- **Reject leads at source** if no valid email format is detectable (simple regex: `^[^@\s]+@[^@\s]+\.[^@\s]+$`).
- **Flag leads with role-local emails** (`commits`, `accounts`, `billing`, `support`, `noreply`) as low-quality — do not defer this check to curation.
- **Log contactability status** in the leads record (e.g., `people.people.contactable = boolean`, `people.emails.contactable = boolean`) so downstream curation can reference it.
- **If email-less leads must be accepted** (e.g., business name-only captures), explicitly tag them `email_pending` and route to a re-engagement workflow rather than the main enrichment pipeline.

**Why this matters:** Wasting enrichment budget (DeepSeek/kilocode quota, Vera cycles) on leads that can never be contacted is the single highest-cost inefficiency in the pipeline. The email contactability gap is systemic — it is not an occasional data quality issue.

## Verification

Always run the survivor query after curation. Confirm:
- Count matches expected clean batch size.
- No corporate/edu/gov domains remain.
- Names are real 2-part names, not handles or role words.
