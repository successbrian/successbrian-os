# Sep 19 Forex Scout — Phase 5 Pipeline Detail

## Context

Mature niche (DB=3614). Reddit/Twitter/YouTube confirmed structurally dead per standing order. GitHub is primary source. This session used a 5-phase pipeline after Phases 1-4 (HN search, GitHub topic search, HN about-field, email derivation) yielded 0 net-new.

## Pipeline Summary

| Phase | Action | Result |
|-------|--------|--------|
| 1 | HN Algolia broad search (5 queries, 97 founders) | Name discovery feed |
| 2 | GitHub topic search (6 queries, 53 repos) | Repo discovery |
| 2A | HN about-field check (12 founders) | 2 emails, 0 names (empty HN name fields) |
| 2B | GitHub search/commits (5 founders) | 0 new (API errors/rate limits) |
| 2C | Clone 15 additional repos | 11 raw emails, 0 names |
| 3 | Name derivation from email | 4 candidates (most had no parseable last name) |
| 4 | DB dedup | 0 net-new (all 4 already in DB) |
| 5 | Re-clone 25 repos with git log name capture | **25 net-new inserts** |

## Phase 5 — The Working Approach

**Key insight**: Email local-part name derivation fails for ~80% of candidates. Must capture names from git log author field.

### Pipeline Script Flow
1. HN founders with >3 GitHub repos → check their repos via API
2. GitHub topic queries (5 broader terms: carry-trade, order-block, ichimoku, forex-robot, swing-trading) → collect repos
3. Combine and dedupe → 25 repos selected (top 15 by stars from HN founders + 10 from topic queries)
4. Clone each: `git clone --quiet --filter=blob:none --no-checkout --depth 50 <repo>`
5. Extract: `git -C <dir> log --all --no-merges --format=%an|%ae`
6. Parse with `line.rsplit('|', 1)` — NOT `split('|', 1)` (mandatory for hyphenated names like "Rouven Weßling")
7. Quality filter: reject corp domains, service emails, .local/.lan, no-name entries
8. DB dedup: check email exists in `people.emails` (any source)
9. Insert via 3-call pattern: person INSERT → SELECT PID → email INSERT → JOIN verify

### Results
- 835 raw name|email pairs extracted from 25 repos
- 25 qualified after quality filter and DB dedup
- All 25 verified via JOIN query (person + email match confirmed)
- IDs: 290772015–290772043
- DB change: people 3614→3639, emails 3538→3563, unique 3355→3380

### Quality Assessment of 25 Inserts
**Viable individual prospects (~10-12):** Piotr Kulpinski, Thomas Landauer, Rouven Weßling, Allan Bogh, John McDole, Richard Michael, Jason Bedard, Peter Darwin, Aaron Brown, Shayne Boyer, James Kyle, binyu li

**Developer-from-trading-repos (~13):** Kent Dodds (React), Matias Niemelä (Meta/Facebook), Igor Minar (Angular/Google), Simon Zünd (Chromium/Google), Will Fong, Martin Vogel, Maciej Gryka, Josh Chao (CareerBuilder), Javier Hernandez, Rob Austin

**REJECTED (should have caught):** Face AI (org email github@faceshapedetectors.org — filter gap: 'github@' not in BAD_PATTERNS), Conny Sjöblom (suspicious email: biohzn@Connys-MBP.vaa-guest.cellre4ctor.com — temp/compromised domain)

## Lessons

1. **Name capture is the binding constraint** at mature scale. Email→name derivation fails on single-word local parts. Git log `--format=%an|%ae` with `rsplit('|',1)` is the reliable method.

2. **Quality filter gaps**: `github@` service prefix not in rejection patterns. Temp/compromised email domains (`cellre4ctor.com`) slip through. Add to filter lists.

3. **HN about-field name resolution confirmed dead** at mature scale — all 12 profiles checked had empty `name` fields (consistent with persistent HN API behavior).

4. **GitHub search/commits API unstable** in cron mode — 403/422 errors on 2 of 5 attempts. Direct repo clone is more reliable.

5. **Phase order matters**: When Phase 1 (HN search) + Phase 2 (email derivation) yield 0 net-new, immediately pivot to git log name capture (Phase 5) rather than trying more of the same.