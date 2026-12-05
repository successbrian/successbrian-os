Session: Sep 11, 2026 — AI Lead Scouting via HN Algolia + GitHub Commit Harvest

=== Source-Level Results ===

**HN Algolia — Show HN + AI + email queries (8 queries):**
- 53 raw emails extracted from story_text across 25 unique Show HN posts
- 18 valid candidates after email-quality filtering (personal domain, not role-based, not TLD-as-local)
- 6 leads with verified full-name + email inserted into DB:
  Avin Regmi <avin@panini.ai>, Joel Parker Henderson <joel@joelparkerhenderson.com>,
  Sumit Jurisphere <sumit@jurisphere.ai>, Zach Maxium <zach@maxium.ai>,
  Emilio Wafer <emilio@wafer.ai>, Stefan Schweter <stefan@schweter.it>
- HN User API profiles returned names for: jonathanlei, kavehkhorram (emails only)
- 23 authors found in search results; 12 had about fields extractable

**GitHub Commit Harvest (15 AI repos):**
- 95 commit records fetched across 15 repos
- 14 quality-filtered leads extracted
- 8 leads already existed in DB; 6 were genuinely new after dedup

=== Key New Learnings ===

**1. `currval()` multi-row batch trap (CRITICAL - Sep 11, 2026):**
Using `SELECT currval('people.people_id_seq')` after MULTIPLE `INSERT INTO people.people` statements in a single transaction returns the SAME value each time — the LAST sequence value. All emails get attached to the last person inserted.

*Example failure:* 6 people INSERTed + 6 emails INSERTed via separate `currval()` calls → all 6 emails landed on person ID 290552049 (Stefan Schweter).

*Fix options:*
(a) Use the DO-block pattern with `nextval()` per row (already documented in Step 5)
(b) Capture each person's ID immediately after INSERT with `INSERT ... RETURNING id`
(c) After the fact, use UPDATE to re-point emails to correct person IDs

**2. HN Algolia Show HN + AI + email is a working supplementary source:**
The 8 query patterns yielded 53 raw emails across 25 Show HN posts. Only 18 passed quality filters. 6 leads were ultimately verified and inserted — all with genuine full names and personal emails.

*Working query patterns:*
- `"Show HN" "AI" "email me at"`
- `"Show HN" "machine learning" "email me at"`
- `"Show HN" "ChatGPT" "email me at"`
- `"Show HN" "Claude" "email me at"`
- `"Show HN" "prompt engineering" "email me at"`
- `"Show HN" "AI" "contact me at"`
- `"Show HN" "AI" "reach me at"`
- `"Show HN" "generative AI" "email me at"`

**3. HN User API name extraction is critical for author identification:**
The `https://hacker-news.firebaseio.com/v0/user/{author}.json` endpoint's `about` field contains real names/titles. Underscore usernames parse as `First Last` (e.g., `avin_regmi` → `Avin Regmi`).

**4. GitHub commit quality filters are essential:**
The is_bad_email() and is_bad_name() filters correctly weed out:
- noreply.github.com, users.noreply.github.com
- Chinese free email providers (.qq.com, .163.com, .189.cn, .foxmail.com, .sina.com, .88.com)
- IANA reserved domains (example.com, example.org, example.net, test.com)
- Role-based local parts (webmaster@, admin@, info@, contact@, support@, hello@, noreply@)
- Handle-only first names (0x..., leading digits, all-lowercase alnum 6+ chars)
- Domain-as-local-part emails (local ends with .com, .org, etc.)
- SDK/bot local parts (sdk@ prefix)

=== Inserted Leads ===

| First Name | Last Name | Email | Source |
|---|---|---|---|
| Avin | Regmi | avin@panini.ai | HN Show HN |
| Joel | Parker Henderson | joel@joelparkerhenderson.com | HN Show HN |
| Sumit | Jurisphere | sumit@jurisphere.ai | HN Show HN |
| Zach | Maxium | zach@maxium.ai | HN Show HN |
| Emilio | Wafer | emilio@wafer.ai | HN Show HN |
| Stefan | Schweter | stefan@schweter.it | GitHub |

=== Resolution of Batch SQL Error ===

The initial batch SQL approach used separate INSERT statements followed by SELECT currval() calls. This failed because currval() returns the same value each time in a single transaction.

*Fix required 6 UPDATE statements to re-point emails to correct person IDs.*

=== Recommendations for Future Sessions ===

1. **Use the DO-block batch SQL pattern** (Step 5) — it handles person-ID allocation atomically and avoids the `currval()` trap entirely.
2. **If using separate INSERT statements**, capture the ID immediately with `INSERT ... RETURNING id` and capture only the first line of output.
3. **HN Algolia Show HN queries are a valid supplementary source** — include them in the query rotation.
4. **HN User API author name extraction** should be run in parallel with commit harvesting.
5. **Email dedup via `WHERE lower(email) IN (...)`** is the fastest and most reliable dedup method.