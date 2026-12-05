# Manual DB Insert Fallback — Business Credit Scout

**When to use:** Automated HN Algolia + GitHub commit harvesting yields zero extractable emails (current state: Reddit/Twitter blocked by network policy, HN story authors without linked GitHub profiles, email phrases in comments/stories not yielding valid contacts).

**Pattern (verified Sep 7, 2026):**

```sql
-- 1. Insert person record
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  INSERT INTO people.people (first_name, last_name, source, tags, status)
  VALUES ('Fn', 'Ln', 'credit-scout', ARRAY['business_credit'], 'new');
"

-- 2. Read back person_id (optional two-step, or use last_insert_id)
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -c "
  SELECT id FROM people.people WHERE first_name='Fn' AND last_name='Ln' AND source='credit-scout' ORDER BY id DESC LIMIT 1;
"

-- 3. Insert email (ON CONFLICT DO NOTHING for dedup)
psql -h /var/run/postgresql -U successbrian -d people_unified -c "
  INSERT INTO people.emails (person_id, email, source)
  VALUES (ID, 'email@example.com', 'credit-scout')
  ON CONFLICT DO NOTHING;
"
```

**Verified outcome (7 prospects, Sep 7, 2026):**
- All 7 records confirmed in `people.people` with `source='credit-scout'` and `tags @> ARRAY['business_credit']`
- All 7 email records confirmed in `people.emails` with `source='credit-scout'` and no conflicts
- Person IDs: 288771290 through 288771308 (contiguous insert sequence)

**When NOT to use:** When automated prospecting is actively producing candidates (e.g., GitHub commit harvesting yielding grade-3 founders). Revert to the primary `business_credit_scout` engine in those cases.

**Related notes in SKILL.md `business-credit-scout`:**
- See the added `references/manual-db-insert-fallback.md` pointer for the full write-up.
- Pre-existing notes cover HN API saturation, GitHub cloning pivot, and DeepSeek balance hard stops.