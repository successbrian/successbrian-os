# Session 2026-09-01 — Round 6 filter hardening

## Run result
- `blog_scout_personal_blogs.py` (859 repos discovered, ~50 min total incl. GitHub
  unauthenticated search rate-limit windows of 65s each).
- **49 net-new** inserted (IDs 283994038–283994086), 0 duplicate emails, 49/49 `primary_email` populated.
- 3 non-persons marked `status='bad'`: "Kira Blog Pipeline", "Klinchapp CI", "MCP Automation".

## Filter gap found
Role-suffixed non-persons slipped `NON_PERSON_SUFFIXES` because `pipeline`, `automation`,
and `ci` were not in the list.

- **Fix applied:** added `automation` + `pipeline` to `NON_PERSON_SUFFIXES` in
  `blog_scout_topic_search_v3.py` (the shared filter module imported by
  `blog_scout_personal_blogs.py`).
- **Deliberately NOT added `ci`:** the matcher is `name.lower().endswith(suffix)`, so a
  bare `'ci'` would false-positive real Italian surnames (Bonacci, Cianci, Pucci, Luci).
  Rule: a role token that is also a valid name fragment should NOT be a bare suffix —
  match it as a standalone word, or leave it to post-insert cleanup.

## Name/email mismatch noise (git `%an|%ae`)
`git log --format=%an|%ae` pairs an author NAME with the email configured on that
commit. Occasionally the name belongs to one person and the email to another
(e.g. `Michael Rattray` → `heidigriffiths@proton.me`, `Otávio Miranda` → `luizomf@gmail.com`).
These are real names + real emails but the pairing may be wrong; the enrichment
pipeline decides. Flag, don't auto-reject.

## Post-insert cleanup pattern (recurring)
After the pipeline commits, re-scan the batch by
`created_date > now() - interval '15 minutes'` and eyeball role-suffixed last names;
`UPDATE ... SET status='bad' WHERE id IN (...)`.
