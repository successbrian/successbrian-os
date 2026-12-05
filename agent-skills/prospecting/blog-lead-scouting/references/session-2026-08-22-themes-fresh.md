# Session 2026-08-22 — Fresh theme/SSG repo harvest (cron)

Technique: GitHub blog-theme/SSG repo harvest (PRIMARY). 9 fresh repos cloned
`--depth=200` after `git ls-remote --heads` pre-check (all OK; none auth-gated).

## Repo yields (raw authors → net-new)

| Repo | Raw authors | Verdict |
|------|-------------|---------|
| hexojs/hexo-theme-landscape | 78 | **Best find** — default Hexo theme, untapped, heavy net-new |
| apvarun/blist-hugo-theme | 29 | Hugo theme, personal-email rich |
| daviddarnes/alembic | 24 | Jekyll theme |
| zerostaticthemes/hugo-hero-theme | 17 | Hugo theme |
| yihui/hugo-xmin | 13 | Hugo theme (author Yihui Xie himself) |
| TryGhost/Journal | 12 | Ghost theme |
| TryGhost/Lyra | 8 | Ghost theme |
| HugoBlox/hugo-blox-builder | 7 | Formerly wowchemy |
| gohugoio/hugoThemes | 4 | **Thin meta-repo — skip next time** |

Result: 74 qualified after filters → **20 net-new** after DB dedupe (email + name).
DB IDs 249779363–249779382, source=blog-scout, tags={blogger}, status=new.

## Insert path that worked

psycopg2 (system python3 2.9.x) + `INSERT ... RETURNING id` (id auto via nextval
DEFAULT) + email `ON CONFLICT DO NOTHING`. No `setval` needed this session —
sequence `last_value` == `MAX(id)` == 249776788 (no drift at scan time). Verify
after insert with the JOIN query (people × emails) to catch name/email corruption.

## New pitfall — comma surname-first git names

`git log --format=%an` can emit `Austin, Robert` ("Surname, First"). If clean_name
does not split on `, ` and reorder, `first_name` becomes `"Austin,"` (trailing
comma) and a phantom dupe person is created (the same author under `Robert Austin`
already exists or gets a second row). **Fix in clean_name:**
```python
if ", " in name:
    parts = [p.strip() for p in name.split(",")]
    if len(parts) == 2 and parts[1]:   # "Surname, First" -> "First Surname"
        name = f"{parts[1]} {parts[0]}"
```

## Environment notes (Aug 22 2026)

- `python3 -c "..."` **works in cron mode** (parsed JSON, ran inline one-liners
  repeatedly). `execute_code` not retested. Canonical multi-step pattern is still
  write_file → `python3 /tmp/script.py`.
- `people.people.id` has a `nextval('people.people_id_seq')` DEFAULT — confirmed
  via `information_schema.columns`. `INSERT ... RETURNING id` works without
  explicit NEXTVAL; sequence drift under concurrent msv swarm is the real risk.
