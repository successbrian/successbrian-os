# Business Credit Scout — Aug 17, 2026 Session

## Summary

**7 leads found (6 clean, 1 pending fix)** | DB total: ~123 → ~130 | Email yield: 4.3%

## Pipeline Stats

| Metric | Value |
|--------|-------|
| HN query terms used | 15 (pass 1) + 5 (pass 2) = 20 total (all fresh, no Aug 12/14 overlap) |
| Tags per query | 4 (comment, ask_hn, story, show_hn) |
| Total searches | 80 |
| Unique authors surfaced | 577 (408 pass 1 + 169 pass 2) |
| Profiles checked | 577 |
| Emails found | 25 (4.3%) |
| GitHub primary match | 3 (recovery from 0% Aug 14!) |
| GitHub alt derivations | 2 |
| Domain extraction | 2 |
| Name mismatches (skipped) | 2 |
| Duplicates already in DB | 3 |
| Net yield | 7 leads (1.2% of profiles) |

## Fresh Query Terms

**Pass 1 (10 terms, all new):**
business financing, EIN business credit, need capital business, business credit score, get a business loan, merchant cash advance, first business launched, self employed funding, entrepreneur financing, business funding gap

**Pass 2 (5 terms, all new):**
startup line of credit, working capital loan, business owner funding, corporate credit building, freelancer business credit

## Leads Found

| Name | Email | HN User | Pool | Method | Status |
|------|-------|---------|------|--------|--------|
| Alex Krupp | alex.krupp@gmail.com | AlexKrupp | — | github | ✅ inserted |
| David Chouinard | david@davidchouinard.com | davidchouinard | — | github | ✅ inserted |
| Ben Tilly | btilly@gmail.com | btilly | — | github | ✅ inserted |
| Chuck Mcmanis | chuck.mcmanis@gmail.com | ChuckMcM | — | domain | ✅ inserted |
| Sebastian Marshall | sebastian@sebastianmarshall.com | — | — | github-alt:sebastianmarshall | ✅ inserted |
| Nico Mee | nico@nicomee.com | — | — | github-alt:nicomee | ✅ inserted |
| Bill Patrianakos | bill@chooseclever.com | billpatrianakos | — | domain (HN username) | ⚠️ pending DB fix |

**Pool split:** 5 from posts (story/ask_hn/show_hn), 0 from comments, 2 GitHub alt (pool unknown)

## GitHub Primary Recovery

After hitting 0% on Aug 14, GitHub primary matched 3 leads this cycle:
- **AlexKrupp** → GitHub "Alex Krupp" ✓ (not previously surfaced)
- **davidchouinard** → GitHub "David Chouinard" ✓
- **btilly** → GitHub "Ben Tilly" ✓

Fresh query terms surfaced authors who hadn't been in earlier searches — the primary pool isn't fully exhausted, it's query-dependent.

## GitHub Pseudonym Trap (NEW PITFALL — Aug 17)

`billpatrianakos` on GitHub returned display name **"Mild Bill"** — a joke/pseudonym, not a real name. The correct name is **"Bill Patrianakos"** derived from the HN username itself via CamelCase split (`bill` + `Patrianakos`).

**Detection:** The GitHub name "Mild Bill" doesn't look like a real name — "Mild" is an adjective, not a common first name. When GitHub returns a name like this, distrust it and fall back to splitting the HN username.

**Fix:** DELETE "Mild Bill" (person_id 234965349), INSERT "Bill Patrianakos". Queued but stuck behind DB locks from other agent activity.

## Chuck Mcmanis Recovery

Previously caught as name-mismatch (Aug 11: GitHub returned "Chuck Hagenbuch" ≠ email domain). This cycle, domain-based extraction from `chuck.mcmanis@gmail.com` correctly produced "Chuck Mcmanis" by splitting the local part on `.`. The name-mismatch pitfall worked correctly — GitHub was rejected and domain extraction succeeded.

## Name-Mismatch Rejections (2 caught)

| HN User | Email | GitHub Name | Why |
|---------|-------|-------------|-----|
| CharlesW | cwiltgen@gmail.com | Charles Weld | "Weld" ≠ domain/email |
| Jem | jem@jemjabella.co.uk | Jacob Mattingley | "Mattingley" ≠ domain |

## Key Observations

- **GitHub primary recovered from 0%** — fresh query terms tapped untapped authors. The pool isn't fully exhausted, it's query-dependent.
- **Comment pool contributed 0 leads** — unusual drop from 40-57% in prior sessions. May be query-term dependent.
- **Email yield continues declining:** 4.3% vs 4.7% (Aug 14), 6.3% (Aug 12), 6.3% (Aug 11), 8% (Aug 6).
- **17 fresh query terms used — still finding untapped authors.**
- **DB congestion issue:** Heavy agent activity on the DB caused query timeouts. Multiple DELETE statements for the Mild Bill fix are stuck behind locks.
