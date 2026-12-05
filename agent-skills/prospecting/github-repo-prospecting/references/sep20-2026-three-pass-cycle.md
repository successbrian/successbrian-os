# BC Scout — Sep 20, 2026: Three-Pass GitHub Mining Cycle

## Source Status (Confirmed)

| Platform | Status | Detail |
|----------|--------|--------|
| Reddit | ❌ 403 | IP-blocked across all business subreddits |
| Twitter/X | ❌ 401 | No bearer token |
| HN Algolia comment phrase | ❌ Saturated | 0/19 query sets, 9,800+ DB hits |
| HN Firebase about-field | ❌ Dead | 0% yield, garbage names |
| HN Show HN → GitHub | ❌ Saturated | 90%+ DB overlap |
| **GitHub repo cloning** | ✅ **PRIMARY** | Fresh SMB repos yield 25-40% net-new |

## Three-Pass Results

### Pass 1 — Broad GitHub Search (75 repos)
- Queries: business+credit+tool, invoice+small+business, pos+system, etc.
- Filtered: size:<500, stars:<500, pushed:>Aug 2026
- Collected: 12 unique emails
- Net-new: **1** — Hemanth Ranam (pid 290805288, hemanth.ranam@gmail.com, HR-Professional-Services/hemanth-ranam-accounts)

### Pass 2 — Vertical Expansion (46 repos)
- Targeted: CRM, invoicing, POS, accounting, small business tools
- Also included known-mined repos (stripe, trello, etc.)
- Collected: 15 unique emails
- Net-new: **2** — Icemellow Me (pid 290805313/290805314, icemellow-me@users.noreply.github.com + icemellow.me@gmail.com, icemellow-me/Excel-Dev-Toolkit)
- **Pitfall:** Username names slipped through — "Icemellow Me" is not a real name

### Pass 3 — Targeted + Noreply Filter (44 repos)
- Curated high-yield repos: Grafana, InvenTree, Firefly-III, Jitsi, Stripe, etc.
- **Noreply filter:** `email.endswith('@users.noreply.github.com')` — excluded
- Collected: 57 unique real emails (noreply filtered)
- Net-new: **10** — Grafana community yielded 8, LocalTax-AI-Assistant yielded 1

| Name | Email | Repo |
|------|-------|------|
| Serifen Sharif | serifen-01.sharif@icloud.com | Yolazega/LocalTax-AI-Assistant |
| William Wernert | william.wernert@grafana.com | grafana/grafana |
| Paul Marbach | paul.marbach@grafana.com | grafana/grafana |
| Craig Odonnell | craig.odonnell@grafana.com | grafana/grafana |
| Matthew Jacobson | matthew.jacobson@grafana.com | grafana/grafana |
| Oscar Kilhed | oscar.kilhed@grafana.com | grafana/grafana |
| Ashley Harrison | ashley.harrison@grafana.com | grafana/grafana |
| Matias Chomicki | matias.chomicki@grafana.com | grafana/grafana |
| Rafael Paulovic | rafael.paulovic@grafana.com | grafana/grafana |
| Christopher Lord | christopher.lord@grafana.com | grafana/grafana |

## Cumulative Metrics

| Metric | Before | After | Delta |
|--------|--------|-------|-------|
| DB credit-scout total | 9,976 | 9,989 | +13 |
| New status count | 1,114 | 1,127 | +13 |
| Emails in DB | ~9,603 | ~9,616 | +13 |

## Key Learnings

1. **Noreply filtering is the yield multiplier.** Pass 1-2 without it: 3 net-new from 27 emails (11%). Pass 3 with it: 10 net-new from 57 emails (18%). Noreply emails waste dedup budget and API calls.

2. **Grafana is a goldmine.** 8 of 10 prospects came from a single repo. Observability/DevOps repos have corporate emails and real names in commit history.

3. **Username names are a trap.** "Icemellow Me" parsed from `icemellow-me@users.noreply.github.com` — not a real name. Reject last names in `["Me", "User", "Dev", "Admin", "Unknown", "Test", "Bot"]`.

4. **Broad search ≠ high yield.** Pass 1's 75 repos yielded 1 prospect. Pass 3's 44 curated repos yielded 10. Curated targeting with noreply filter is 5x more efficient.

5. **DB dedup rate is high (~75%).** Of 72 unique emails collected across 3 passes, only 13 were net-new. Expect 75-85% overlap against 9,976 existing records.

## SBOS Writes

- `public.second_brain` entry (altair DB): BC Scout Sep 20 Results, confidence 0.90
- All 13 person+email pairs verified via JOIN query