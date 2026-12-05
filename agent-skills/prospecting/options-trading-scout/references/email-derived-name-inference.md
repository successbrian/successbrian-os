# Email-Derived Name Inference for Options Scout (Sep 18, 2026)

## Problem
`git log --format='%an|%ae'` often exposes only a username in the author name field, while the commit email reveals a real name. Inserting usernames as `first_name`/`last_name` creates low-quality, hard-to-search records.

## Pattern
When the author name is a username but the email local-part contains a real name, derive the name from the email:

| Git Author (username) | Commit Email | Derived first_name | Derived last_name |
|-----------------------|--------------|--------------------|--------------------|
| alias pillar1989 | baozhu.zuo@gmail.com | Baozhu | Zuo |
| JrSKYworkerlucas | chu_yisheng@hotmail.com | Yisheng | Chu |
| vn.py | xiaoyou.chen@foxmail.com | Xiaoyou | Chen |
| KeKe | zhangyangffff@gmail.com | Yang | Zhang |
| siaosing | jingsiaosing@gmail.com | Jingsiao | Li |

## Extraction Rules
1. Split the email local-part on `.`, `_`, or `-`
2. Map the first token to `first_name`, the last token to `last_name`
3. Skip emails where the local-part is still a pure username (e.g., `kzhdev@gmail.com`, `raikiriww@gmail.com`) unless the person genuinely goes by that name
4. Preserve the original git author name in notes if the mapping is uncertain
5. **Never fabricate** a name — only use email-derived names when the email structure clearly indicates a real name

## Verified Cycle (Sep 18)
- 167 unique candidates extracted from 16 clones (microsoft_qlib, vnpy_vnpy, skfolio, yfinance, etc.)
- 25 were net-new against the full `people.emails` table (2.65M records)
- 7 had email-derived real names and were inserted with `status='new'`
- All 7 inserts verified via direct `psql` with `RETURNING id` + `primary_email` backfill

## DB Write Pattern (Verified Working)
```sql
INSERT INTO people.people (first_name,last_name,source,tags,status)
VALUES ('Xu','Yang','options-scout',ARRAY['options_trading'],'new')
RETURNING id;

INSERT INTO people.emails (person_id,email,source)
VALUES (ID,'peteryang@vip.qq.com','options-scout')
ON CONFLICT DO NOTHING;

UPDATE people.people SET primary_email = e.email
FROM people.emails e
WHERE e.person_id = people.people.id AND primary_email IS NULL;
```

## Reference
See `references/session-2026-09-18-options-scout-cycle-report.md` for the full cycle report, source status, and DB state snapshot.
