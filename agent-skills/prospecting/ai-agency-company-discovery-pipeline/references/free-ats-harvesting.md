# Free ATS Job Harvesting + ops-pain signal (verified Sep 2026)

The HN-header-scrape + heuristic-default enrichment path in the parent skill is BROKEN in
practice: it throws away URL/role/location, writes fake firmographics, and needs a web-search
backend that returns garbage for ambiguous names. The working, free replacement is below.

## Core rule: don't web-search for company URLs
Extract ATS URLs directly from the HN comment, then hit the free public ATS JSON APIs.
HN comments already contain Greenhouse/Lever links — you just have to decode them.

## Free ATS APIs (no keys, no auth)
- Greenhouse: `https://boards-api.greenhouse.io/v1/boards/{token}/jobs` → title + location.
  `.../departments` → department name → nested job list (the ops-pain source).
  Verified: `intercom` → 119 jobs across 25 departments (Engineering 19, AI Group 15, Customer Success 18, Support 5).
- Lever: `https://api.lever.co/v0/postings/{token}?mode=json` → list with `text` (title) and
  `categories.department` / `.team` / `.location` / `.commitment`.
  Verified: `wealthfront` → 24 postings.
- Tokens are the slug in `boards.greenhouse.io/{slug}` / `jobs.lever.co/{slug}`.

## HN Algolia gotcha (cost us a full re-scrape pass)
`comment_text` is HTML-escaped. URLs come back as `http:&#x2F;&#x2F;grnh.se&#x2F;gr84t3` and
`<a href="...">` tags. You MUST `html.unescape(text)` then strip tags before URL regex, or
you extract zero URLs. Also: many HN ATS links are STALE (lever returns `{"ok":false,"error":"Document not found"}`, greenhouse 404) — treat the ATS fetch as best-effort and skip empty boards.

## ops-pain scoring — the real AI-need signal (free)
The strongest "will buy AI automation" signal is a high ratio of manual/operational openings.
`ops_pain = OPS_openings / total_openings`. Classify each job by department+title:
- OPS: support, customer success, operations, admin, accounting, accounts payable, data entry,
  clerk, g&a, finance, hr, people ops, facilities, legal, claims, billing, onboarding, bdr, sdr
- ENG: engineer, developer, software, ai, machine learning, data, product, design, research,
  platform, infrastructure, analyst, scientist, devops, sre
- GTM: sales, marketing, gtm, business development, growth, partnership, account executive,
  account manager, revenue
- OTHER: everything else
Check OPS before ENG before GTM (so "Data Entry" → OPS not ENG, "Account Executive" → GTM not OTHER).
Full weighted model (free-only, from Gemini): `0.45*ops_pain + 0.25*hiring_friction + 0.20*location + 0.10*tech_stack`.

## "Too big" problem
HN "Who is hiring" skews to big/late-stage companies (neuralink, gitlab, instacart, atlassian,
adyen, brex, linear, wealthfront) — wrong for the 50-200 emp / $1M-$10M ARR / Seed-Series A ICP.
Better free source for the ICP: YC Directory Algolia
(`POST https://45bwzj1sgc-dsn.algolia.net/1/indexes/YCCompany_production/query`, filter by team_size + funding stage).
Also SEC EDGAR Form D for $1M-$10M funding amounts (free official API).

YC directory facts (VERIFIED Sep 2026 — see references/yc-directory-algolia.md): 6,208
companies total. Records are company-level ONLY — name, website, team_size, batch, status,
industry, subindustry, all_locations, regions, isHiring, one_liner, tags. There is NO
founders/people field (probed explicitly). The Algolia search-only key is NOT lost: it is
embedded in the live page's own request as a Base64 blob in the `x-algolia-api-key` URL param —
capture it with a headless browser and pass the Base64 form (NOT the decoded string). Full
recipe + pagination workaround in references/yc-directory-algolia.md.

## Free firmographics (no Clearbit/ZoomInfo)
- DNS/HTTP inspection: SPF/MX/TXT records reveal Google Workspace vs M365, HubSpot
  (`v=spf1 include:hubspotemail.net`), Zendesk, Intercom.
- SEC EDGAR API: Form D = exact funding amount + revenue bracket.

## FREE-ONLY constraint (Brian, hard rule)
NO paid search/enrichment APIs: Serper, Brave Search, Tavily, Exa, Proxycurl, Clearbit, ZoomInfo.
Everything must be free and keyless.

## Data-hygiene pitfalls (each one bit us this session)
1. Never write heuristic DEFAULT firmographics (50 employees / $10M / "Series A" / "Unknown"
   city). The `needs enrichment` WHERE (`field IS NULL`) stops matching, so real companies stay
   permanently stuck on fake data.
2. Purge test records. `source_board='test_data'` rows (Acme Corp, Beta LLC, Gamma Inc...) sat in
   the table flagged as "ideal targets" and polluted the ranking. Check source_board and delete.
3. A `first_seen >= now - 1 day` window silently skips companies older than 24h — either drop it
   or key enrichment off `last_seen`.
