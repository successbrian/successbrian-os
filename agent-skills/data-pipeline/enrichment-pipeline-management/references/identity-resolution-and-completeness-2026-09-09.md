# Identity resolution & enrichment completeness (Sep 9 2026)

## The finding: name-only matching lumps distinct people 21×

Diagnosed against `people_unified`:

- `people.addresses`: 1,119,595 rows but only 38,827 distinct `person_id`.
- True distinct entities (lower name + city + state): **824,310** — so ~824K real
  people are collapsed into ~39K person rows (a 21× lump).
- ~77% of address rows sit on people with 51+ addresses each; 1,594 people hold 100+.
- Example: `fec_donor` "AMY ROY" = 249 addresses across 40 states (LA + MI + …);
  "PAUL GREENBERG" = 239 across 37.

Worst sources by avg addresses/person: `frazer_cms_funeral` ~136, `fec_donor` ~126,
`tracey_biller:hot_list` ~74, and a family of `msv-relative:<name>` rows at ~70–80.

## Key attribution fact (counter-intuitive)

MSV did NOT write these addresses. `grep -r "INSERT INTO people.addresses"` across
the whole MSV scraper tree (incl. `.bak`/`.v2`/`.truncated`) returns nothing — the MSV
scraper parks addresses in raw JSON and never touches `people.addresses`. The address
writers are throwaway one-off import/migration scripts (`/home/python_unsorted/*.py`,
`migrate_all.py`) and bulk imports (FEC donors, funeral guestbook, hot list) that
matched on NAME ONLY. MSV-created people are the biggest *victims* (most numerous →
most name collisions), not the culprits.

MSV's own name-only weakness is in `_seed_relatives`
(`WHERE LOWER(TRIM(first||' '||last)) = LOWER(name) LIMIT 1`) — it only creates a
separate person when there is NO name match; a same-named existing person gets linked
instead.

## Diagnostic queries (bounded, index-safe)

```sql
-- distribution of addresses per person
SELECT cnt, count(*) AS people
FROM (SELECT person_id, count(*) cnt FROM people.addresses GROUP BY person_id) x
GROUP BY cnt ORDER BY cnt DESC LIMIT 20;

-- lumping signal: people whose addresses span many cities/states
SELECT count(*) FROM (SELECT person_id FROM people.addresses
                      GROUP BY person_id HAVING count(DISTINCT state)>1) x;  -- multi-state
SELECT count(*) FROM (SELECT person_id FROM people.addresses
                      GROUP BY person_id HAVING count(DISTINCT city)>=3) x; -- 3+ cities

-- true-people estimate (what a re-link would produce)
SELECT count(*) FROM (
  SELECT lower(trim(p.first_name||' '||p.last_name)), lower(trim(a.city)), lower(trim(a.state))
  FROM people.addresses a JOIN people.people p ON p.id=a.person_id
  GROUP BY 1,2,3
) x;

-- source breakdown of the lumping
SELECT p.source, count(DISTINCT a.person_id) people, count(*) addr_rows,
       round(avg(c.per_person),1) avg_per_person
FROM people.addresses a
JOIN people.people p ON p.id=a.person_id
JOIN (SELECT person_id, count(*) per_person FROM people.addresses GROUP BY person_id) c
  ON c.person_id=a.person_id
GROUP BY p.source ORDER BY addr_rows DESC;
```

## The fix

1. One shared **identity resolver** keyed on name + city + state (+ zip where
   available) — never name alone — used by every scraper/import, MSV relatives
   included.
2. Route all bulk/one-off imports through it; forbid name-only `LIMIT 1` matching on
   `people.people`.
3. Re-link the existing lumped addresses by running the resolver as a **dry-run
   first** (produce the split map, no writes) before committing the ~1.1M-row re-link.
4. Fix the success metric: `msv_date` write-count is DISCOVERY, not enrichment.
   Measure % of people with ≥1 email/phone/canonical address, not raw write volume.
   (Live numbers that day, fresh MSV cohort: 15% email, 10% phone, 0% canonical
   address.)
