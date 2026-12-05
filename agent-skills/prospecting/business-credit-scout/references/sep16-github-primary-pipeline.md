# Sep 16, 2026 — GitHub Primary Pipeline Results

> Session: Business Credit Scout via HN Show HN + GitHub commit email extraction.
> Result: 8 new prospects (from 216 profiles checked). All enriched by pipeline.

## Key Finding: GitHub IS the Primary Source

When Reddit (403), Twitter (401), and HN Algolia comment-phrase search are all blocked/saturated:

| Method | Yield | Notes |
|--------|-------|-------|
| HN about-field extraction | ~0.3% per profile | Most profiles empty about; all found emails already in DB |
| HN Show HN author collection | N/A | Collects usernames only |
| **GitHub commit email** | **~4% per Show HN founder** | **PRIMARY working source** — emails differ from HN about-field, often not in DB |

## Pipeline Used (Proven)

1. HN Algolia story search (13 queries: "show hn" founder/bootstrapped/SaaS/business/startup/indie/entrepreneur/small-business/credit/loan/funding/sideproject/product) → 245-381 unique authors
2. HN Firebase about-field check: `https://hacker-news.firebaseio.com/v0/user/{username}.json` → strip HTML, regex email extraction
3. **GitHub commit search**: `https://api.github.com/search/commits?q=author:{username}` (10 req/min unauth, 60/hr profile lookups)
4. Name from GitHub commit author > email local-part parse > HN username derivation
5. DB dedup: pre-load all existing emails into set (single psql call), check locally
6. Insert: person + email with ON CONFLICT DO NOTHING

## HN Algolia User Search is DEAD

`https://hn.algolia.com/api/v2/search/users?query={term}` returns **HTTP 404** for all queries tested. Do not use. HN Algolia story search (`tags=story`) is the correct endpoint.

## Results (8 inserts from 216 profiles)

| Name | Email | Source |
|------|-------|--------|
| Philip Camilleri | philip.v.camilleri@gmail.com | GH |
| Fred Rivett | fred.rvt@gmail.com | GH |
| Volkan Kaya | volkan.kaya@hotmail.co.uk | GH |
| Guillaume Bardet | guillaumeb.bardet@gmail.com | GH |
| Frank Denbow | frank.denbow@gmail.com | GH |
| Brian Thomas | brian.a.thomas@nasa.gov | GH |
| Matt Inouye | matt.inouye@gmail.com | HN about |
| Cheng Soon | cheng.soon@hackermonthly.com | HN about |

## Pitfalls Discovered

- **GitHub name parsing**: Commit author names can be garbled (e.g., "Guillaumeb" from git config "Guillaume Brdet"). Validate before insert.
- **GitHub rate limits**: 10 req/min unauth. Use 7s sleep between calls. Some usernames return 422.
- **Empty HN about fields**: ~50% of Show HN authors have empty about fields. Don't skip — GitHub may have their email.
- **psql -t -A INSERT RETURNING id**: stdout = "ID\nINSERT 0 1". Parse: `stdout.strip().split('\n')[0]`. Do NOT use `.isdigit()` on full output.
- **psql -t -A COUNT for dedup**: Always returns just a number. Without flags, returns headers/footers causing false "already exists" detection.
