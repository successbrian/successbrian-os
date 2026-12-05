# HN "Who is hiring" — Algolia API

Free source of (company name → ATS URL) pairs across the full monthly archive. Builds a
cross-company recruiting-source index — "who else recruits via Greenhouse/Lever/Ashby".

## Endpoints
- Stories: `https://hn.algolia.com/api/v1/search?query=%22who+is+hiring%22&tags=story&hitsPerPage=100&page=N`
  (paginate until you've got all — ~500+ threads incl. variants).
- Comments: `https://hn.algolia.com/api/v1/search?tags=comment,story_{id}&hitsPerPage=200&page=N`

## CRITICAL: HTML-unescape comment text first
`comment_text` has URLs HTML-escaped, e.g. `http:&#x2F;&#x2F;boards.greenhouse.io&#x2F;scribd`.
Do `html.unescape(text)` then strip tags (`re.sub(r'<[^>]+>', ' ', text)`) BEFORE any URL
regex, or you extract zero ATS links.

## Extraction
- Name = first line, split on ` | ` / ` - ` / ` – `, or regex `^Name (YC...)? is hiring`.
- ATS patterns (after unescape):
  - `boards.greenhouse.io/([a-z0-9_-]+)` → greenhouse
  - `jobs.lever.co/([a-z0-9_-]+)` → lever
  - `jobs.ashbyhq.com/([a-z0-9_-]+)` → ashby
  - `([a-z0-9_-]+).workable.com` → workable
  - `grnh.se/[a-z0-9]+` → greenhouse shortlink (needs resolving to get the token)

## Notes
- Same company posts every month → dedup at query time (GROUP BY lower(name), token).
- "Who is hiring" skews toward big/well-known companies — it's NOT a 50–200 employee
  sweet-spot source; pair it with the YC directory for that.
