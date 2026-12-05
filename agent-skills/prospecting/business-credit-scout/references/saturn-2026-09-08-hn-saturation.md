# HN Algolia Saturation — 2026-09-08 Session

**Status**: HN Algolia comment search and Show HN + GitHub commit extraction are fully saturated as of this session (2026-09-08). All phrase variations tested yielded 0 new prospects after standard filtering (job posts, duplicates, corporate domains, bad names).

## Session Summary

- **Phrases tested**: 30+ variations across multiple categories:
  - Founder/owner targeted: `"founder" "bootstrapped"`, `"owner" "profitable"`, `"small business owner"`, `"entrepreneur" "email me"`
  - Business targeted: `"my business" "email"`, `"my startup" "email"`, `"startup funding" "email"`, `"business funding" "email"`
  - Phrase sets from prior runs: `BC_PHRASES` (14 phrases), broader set, owner-targeted set
  - All returned 150+ hits per phrase but ~95%+ were job posts, duplicates, or invalid

- **Total hits processed**: ~1,300+ across all phrase variations
- **New prospects inserted**: 1 (Franco Zanolin <franco@traction.la> from `"revenue" "email me"`)
- **Duplicate rate**: ~38% historical alignment confirmed
- **Job post filter**: 237+ hits filtered as job-seeking/contractor language
- **Corp domain filter**: STARTUP_TLDS (.ai, .io, .dev, .app, .tech, .co) + CORP_DOMAINS active
- **Name derivation**: derive_name() function exercised extensively; email-local `firstname.lastname@` parse works for gmail-based prospects

## Only Working Prospect This Session

| Name | Email | Source Phrase | DB Status |
|------|-------|--------------|-----------|
| Franco Zanolin | franco@traction.la | `"revenue" "email me"` | enriched |

## Source Saturation Confirmation

- **HN Algolia comment search**: Saturated — no new prospects viable via this source
- **HN Show HN + GitHub**: Rate-limited at 10 req/min; 24-author cap enforced; 0 finds in this session
- **Reddit**: IP-blocked (403 across all business/startup subreddits)
- **Twitter v2**: 401 without bearer token; SearXNG returns generic results only
- **GitHub clone scripts**: Active path forward — clone22 verticals (law, medical, real-estate, etc.) but high dedup due to existing DB entries

## Recommended Pivot

The active prospecting path forward is **fresh SMB repo mining via clone scripts** (scout_credit_clone*.py), not HN Algolia search. Each new clone script must supply a NEW repo list — committer emails from mined repos do not change fast enough for re-mining.

## Key Filters Active

- `CORP_DOMAINS`: kagi.com, github.com, gitlab.com, workos.com, stripe.com, square.com, paypal.com, automattic.com, odoo.com, woocommerce.com, and 40+ more
- **STARTUP_TLDS**: `.ai`, `.io`, `.dev`, `.app`, `.tech`, `.co` — block these as funded-startup employee domains
- `BAD_EMAIL_SUBSTR`: noreply, .local, .lan, 192.168, macbook, example, users.noreply
- `BAD_LOCAL_PREFIX`: noreply, no-reply, bounce, webmaster, hostmaster, postmaster, hello, kontakt, comments, contact, team, careers, jobs, press, sales, help, root, feedback, freestyle, their, our, my
- `NON_NAMES`: winter, fellow, frontend, backend, fullstack, cloud, site, drop, dear, hello, contact, admin, support, team, staff, user, customer, client, member, business, company, startup, venture, product, project, tech, dev, engineer, manager, founder, owner, solutions, services, systems, labs, studios, gmail, yahoo, hotmail, outlook, proton, icloud, gmx, aol, me, mail, info, news, blog, email, new, old, my, our, your, the, and, or, for, with, inc, llc, ltd, corp, com, org, net

## Next Steps

1. Run clone23 with a fresh repo list targeting underrepresented SMB verticals
2. Discover new repo sets via `discover_clone*.py` scripts
3. Pivot to alternative sources (SearXNG when available, Got Backup lead gen, etc.)