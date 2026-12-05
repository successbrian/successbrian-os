# Cycle 33 Pitfalls (Aug 26, 2026)

## DELETE from people.emails Kills the Connection

`DELETE FROM people.emails WHERE person_id = ...` triggers a FK check on `people.pipelines.email_id` (`FOR KEY SHARE`) that runs against the massive `people.pipelines` table and gets killed by `terminating connection due to administrator command` — the whole transaction rolls back silently.

**Never DELETE from `people.emails`.** To discard a bad prospect:
```sql
UPDATE people.people SET status='invalid', primary_email=NULL WHERE id=...;
```
No FK trigger, instant. The orphan email row is harmless.

## Brand-Handle Recovery Failure Mode

Handle-recovery from email local-part (`wolfi.laem@gmail.com` → "Wolfi Laem") is ONLY valid when the git author is a *personal* handle (`axstahmer`) or a first name (`Carlo`). When the git author is a **brand/project name** (`QuantDojoAi`), the account is a company/brand — mark invalid, do NOT recover from the email.

Before trusting any recovery, check the raw `git log --format='%an|%ae'` author:
- single-token personal handle (`axstahmer`) → OK to recover from email
- first-name-only (`Carlo`) → OK if email local-part is unambiguous first.last
- brand/organization handle (`QuantDojoAi`) → SKIP / mark invalid

## Re-Clone-Always Rule

Do NOT `if os.path.exists(target): continue` past cached clones. Always re-run `git log` extraction on every cached repo — otherwise a mid-script crash silently loses all prior candidates (cycle 33 lost 16 net-new this way before the fix).

Robust pattern:
1. Cache search-result repo list to a JSON file.
2. Merge it with on-disk clone dir names (so GitHub rate-limit misses don't drop already-cloned repos).
3. Re-extract `git log --format='%an|%ae'` unconditionally for every repo (clone only if dir missing).

## Unauthenticated Search Rate Limit (~10 req/min)

GitHub unauthenticated search is rate-limited to ~10 req/min. With 20 search angles, use `time.sleep(6.5)` between calls — NOT 0.5s, or later angles return `total_count=0` silently. Merging the on-disk clone list into the repo set is the safety net for missed angles.

## Name-Split Dedup Gap

Name dedup by `first_name ILIKE 'X' AND last_name ILIKE 'Y'` misses duplicates when the git-author name splits differently. Cycle 33 re-inserted "Nadir Ali Khan" as ("Nadir", "ALi Khan") because the existing record was ("Nadir Ali", "Khan"). Multi-word names need fuzzy full-name matching, not exact first+last column match. Consider checking `(first_name || ' ' || last_name) ILIKE '%<fullname>%'` OR the reverse before insert.

## Cycle 33 Results

- 8 valid prospects inserted (IDs 236467732, 236467770-236467778).
- 3 marked invalid: Trade Vectors (company), Nadir Ali Khan dup (garbage `.com.com` email + mis-split), Wolfi Laem (brand handle QuantDojoAi).
- Sources: awesome-systematic-trading re-mine (4 net-new — still accrues contributors), implied-vol-surface-svi, monte-carlo-option-pricing, Volterra, OptionStratLib.
- Total options-scout DB: 542.
