# Session 2026-09-01 — Round 9 (Fresh Curated Blog-List Repos via GitHub Search Discovery)

## Run result
- **158 net-new clean** inserted (IDs 285030801–285030958), 0 bad, 0 duplicate
  emails, 0 NULL primary_email after separate backfill.
- Source `blog-scout`, tags `['blogger']`, status `new`, `created_date=now()`.

## Method
GitHub search API discovery (4 queries, search rate-limit intact at 10/10) →
direct clone of 8 fresh curated blog-list repos at depth 2000 →
`clone-extract.py` → `filter-dedupe.py` → `insert-netnew.py`.

## Repos harvested (contributors = self-submitted bloggers)
| Repo | Authors | Yield |
|------|---------|-------|
| markodenic/awesome-tech-blogs | 390 | **TOP YIELD — 875 stars, 390 authors** |
| Yegorov/awesome-ruby-blogs | 31 | solid |
| endymion1818/awesome-developer-blogs | 29 | solid (NOTE: different from endymion1818/awesome-personal-blogs which FAILED in Round 7) |
| ChristoWolf/awesome-testing-blogs | 6 | small |
| outcoldman/hackernews-personal-blogs | 5 | low (list is single-maintainer; the LIST contents, not contributors, are the bloggers) |
| abdelhai/awesome-dev-blogs | 4 | small |
| mikeyny/awesome-python-blogs | 2 | tiny |
| antoinebrl/awesome-ml-blogs | 2 | tiny |

231 raw candidates after name/email filter → 163 net-new → 5 dropped (brands/bot/dup/corrupted) → **158 inserted**.

## Drops this session (added to insert-netnew.py drop_names)
- "Learn Computer Academy" (brand), "Node Code Formatter" (bot formatter@1337z.ninja),
  "Unbiased Coder" (handle), "PariSh KhAn" (dup of "Parish Khan", same email),
  corrupted git author name ("Mariusz Koziel'git config --global user.email …").

## Durable script fixes
1. **`insert-netnew.py` now OMITS the `id` column** and relies on
   `people.people.id` DEFAULT `nextval('people.people_id_seq')` (verified the
   DEFAULT exists). Removed the `setval(MAX(id))` guard — it raced the msv swarm.
2. **`insert-netnew.py` drop_names now seeded** with the 5 above.
3. **primary_email backfill still broken in-script** (reports 158 but leaves NULL).
   MUST run as separate `UPDATE … FROM people.emails` after insert. Confirmed again.

## Verification technique (general, reusable)
**Verify "token removed from script" claims with `ast`, not `grep`.** When
confirming an edit removed a token (e.g. "did I remove `setval`/`nextval` from
`insert-netnew.py`?"), grepping the raw source for the token false-fails because
the token still appears in comments/docstrings (your own "avoids setval+nextval
race" note). The first ad-hoc verifier produced 4 false failures this way.

Fix: `ast.parse(src)` + `ast.walk` and inspect only real code, e.g.
```python
import ast
tree = ast.parse(open(path).read())
has_setval = any(isinstance(n, ast.Call) and getattr(n.func, "id", "") == "setval"
                 for n in ast.walk(tree))
```
Or grep only non-comment lines. Related: after rewriting a script's behavior,
update its module docstring too — a stale docstring ("Guards sequence drift with
setval… never rely on DEFAULT") will contradict the new code and mislead the next
session (this actually happened here; the docstring had to be corrected).

## Next run (rotation)
- `markodenic/awesome-tech-blogs` now harvested at depth 2000 — do NOT re-sweep soon.
- Fresh candidates from the same discovery queries (not yet harvested):
  `sumodirjo/engineering-blogs` (1678 stars, company blogs — lower ICP fit),
  `theArjun/awesome-django-blogs`, `androiddevnotes/awesome-google-engineering-blogs`,
  `MartinsOnuoha/company-engineering-blogs`, `antoinebrl/awesome-ml-blogs` (done),
  `shumengliu/awesome-personal-blogs`, `existed-name/Personal-Blogs`.
- GitHub search API works fine for 1–4 discovery requests (search limit 10/hr,
  core 60/hr); use it to find NEW curated lists each session, then direct-clone.
