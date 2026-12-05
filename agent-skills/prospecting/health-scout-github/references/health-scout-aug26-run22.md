# Health Scout — Aug 26 run #22 (altair cron, brand-name + peptide angles)

## Result
9 net-new leads + 1 existing-person enrichment (Cole Munz). Niche confirmed ~saturated; brand-name/peptide terms were the only fresh veins.

## Fresh angles that still yield (NOT in prior TERMS)
- `mounjaro` (total=17) — brand name, never searched. → Romain Blachier (dupe), Yannis Karagiannidis (dupe), several new Mounjaro tracker repos.
- `peptide+tracker` (total=22), `peptide+calculator` (total=16) — GLP-1-adjacent biohacking niche. → Jake Thornberry, John Hoedeman, Jim Klonowski, Jose Luis Ojeda De Leon, Cole Munz, Jeremy Weldon, Ardit Mishra.
- `glp-1+tracker` (total=12) → Michal Leiba (glp1-tracker), Tanzeel Baghoor (GLP-1 Tracker iOS).
- `semaglutide+weight+loss` → Del Morgan (peptidesforweightloss guide).
- `metabolic+health+app` → Fady Mondy (health-debug) [also caught by concurrent health-scout run].

`api-evangelist` (Kin Lane) still floods ~90% of date-qualified results — correctly filtered by BIG_ORGS.

## Net-new (DB-verified) IDs 269339299–269339309
Michal Leiba, Fady Mondy, Ardit Mishra, Jake Thornberry, John Hoedeman, Jim Klonowski, Cole Munz, Jose Luis Ojeda De Leon, Tanzeel Baghoor, Del Morgan, Jeremy Weldon.

## Two hard-won lessons (would have gone in SKILL.md but it's over 100K)

### 1. Dedup case-sensitivity bug (COST: 2 cross-scout/race duplicates)
`SELECT COUNT(*) FROM people.emails WHERE lower(email)='Munzzyy1@proton.me'` returns 0 even when the row exists — because the stored email is mixed-case and the VALUE wasn't lowercased. Use `lower(email)=lower('<value>')` on BOTH sides. Post-insert, catch dupes with:
```sql
SELECT lower(email), COUNT(*), COUNT(DISTINCT person_id)
FROM people.emails WHERE lower(email) IN (...) GROUP BY 1 HAVING COUNT(DISTINCT person_id) > 1;
```

### 2. DELETE on people.emails is BLOCKED under live load
`pipelines_email_id_fkey` (pipelines.email_id → emails.id) is `NOT VALID` and has no index, so `DELETE FROM people.emails WHERE id=X` runs an 11.6M-row seq scan (`SELECT 1 FROM ONLY people.pipelines x WHERE $1 = email_id FOR KEY SHARE`) — the production watchdog terminates the connection (~60s, "terminating connection due to administrator command"). And you can't re-point a *duplicate* email via UPDATE (unique `(person_id,email)`). Net: cross-scout duplicate emails are effectively non-deletable in-cron. Accept + note them; the offline fix is `CREATE INDEX ... ON people.pipelines(email_id)` then `ALTER TABLE ... VALIDATE CONSTRAINT pipelines_email_id_fkey`.

### Cole Munz cross-scout dedup
`munzzyy/coacheck` (peptide CoA parser) author = Cole Munz, email Munzzyy1@proton.me — ALREADY in DB as crypto-scout lead 237029383 (monero-project). Correct action: re-point the NEW email (colemunz@gmail.com) to 237029383 + add `health` tag (done). The duplicate person/email could not be deleted (lesson #2).
