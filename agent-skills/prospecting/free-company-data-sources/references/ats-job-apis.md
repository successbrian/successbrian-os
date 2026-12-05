# ATS Job-Board APIs (Greenhouse / Lever / Ashby)

Free JSON endpoints that return a company's open jobs + departments. The ops-pain /
"who's hiring for what" signal, and a way to detect WHERE a company recruits.

## Endpoints (clean 200/404 semantics — prefer these over HTML)
- **Greenhouse**: `https://boards-api.greenhouse.io/v1/boards/{token}/jobs`
  - `/departments` gives department → job-count breakdown (e.g. "Engineering": 19,
    "Customer Support": 5) — exactly the ops-pain ratio input.
  - Valid → 200 with `{"jobs":[...]}`; invalid → 404 `{"status":404,"error":"Job not found"}`.
- **Lever**: `https://api.lever.co/v0/postings/{token}?mode=json`
  - Valid → 200 JSON array of postings (each has `text` title + `categories.department`);
    invalid → 200 `{"ok":false,"error":"Document not found"}`.
  - Distinguish by `body.strip().startswith("[")`.
- **Ashby**: `https://api.ashbyhq.com/posting-api/job-board/{token}`
  - Valid → 200 `{"jobs":[...]}`; invalid → 404 "Not Found".

## FALSE-POSITIVE TRAP (important)
Do NOT detect ATS via the HTML sites (`jobs.ashbyhq.com/{slug}`, `{slug}.workable.com`,
`{slug}.recruitee.com`, `{slug}.breezy.hr`). They are JS SPAs that return HTTP 200 for
NONEXISTENT slugs — the "company not found" renders client-side. "200 + keyword in body"
mislabels every fake slug as a real ATS. Use only the JSON endpoints above.

## Recruiting-source detection pattern
1. Probe `{token}` = company slug against the 3 JSON APIs, in order.
2. Slug matching is low-coverage (~12%): company slug usually ≠ ATS token.
3. Domain-base + variants (`inc`/`com`/`app`/`get`/`hq`) is slow AND ~4% yield — skip it.
4. Real fallback: fetch the company website → find the "careers"/"jobs" link → follow →
   the destination URL reveals the ATS (greenhouse.io / lever.co / ashbyhq.com / ...).

## Categorizing jobs → ops-pain (ops/support/clerical ratio)
Classify by department/title keywords. OPS = support, customer success, operations,
admin, accounting, accounts-payable, data-entry, clerk, finance, hr, legal, claims,
billing, onboarding, bdr, sdr. ENG = engineer, developer, software, ai, machine-learning,
data, product, design, research, platform, infrastructure, analyst, scientist. GTM =
sales, marketing, account-executive, account-manager, business-development, growth,
partnership, revenue. High OPS/(total) ratio = high automation pain = good AI-services
prospect.
