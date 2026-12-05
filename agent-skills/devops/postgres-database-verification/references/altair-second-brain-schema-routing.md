# altair.second_brain Schema Routing (2026-11-23 Verified)

**CRITICAL FIX (2026-11-23):** In `ecosystem_central`, the second_brain table is in the `altair` schema, NOT `public`.

| Database | Schema | Table | Verified |
|----------|--------|-------|----------|
| ecosystem_central | altair | second_brain | 2026-11-23 confirmed `INSERT 0 1` |
| people_unified | public | second_brain | Historical (different copy) |

**Why this matters:** The second-brain skill (v1.0.0, user-owned, not curator-managed) contains incorrect guidance to always use `public.second_brain`. Dream #205 on Sep 16 ran under a different DB context and reported "second_brain does not exist" — it was using the wrong schema.

**Correct query for ecosystem_central:**
```sql
SELECT topic, category, content, confidence, source, verification, confirmed_at, expires_at, tags, session_id
FROM altair.second_brain
WHERE expires_at > now()
  AND (topic ILIKE '%{keyword}%' OR tags && ARRAY['{tag1}','{tag2}'])
ORDER BY confirmed_at DESC;
```

**Fallback:** If `altair.second_brain` fails with "relation does not exist", try `public.second_brain` (may be a different DB).

**Source:** Verified via `SELECT tableoid::regclass FROM altair.second_brain LIMIT 1` returning `second_brain` (confirming `altair` schema). Confirmed via `\d altair.second_brain` showing correct columns including `allm_pointer`, `allm_last_checked_at`, `allm_pointer_status` (not present in `public.second_brain`).

**Brian decision needed:** The second-brain skill needs updating to reflect this routing. Run `hermes curator adopt second-brain` to make it curator-managed, then patch the schema routing in the skill.