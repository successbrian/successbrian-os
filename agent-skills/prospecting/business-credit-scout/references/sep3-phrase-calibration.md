# Business Credit Scout — Sep 3 2026 Session Notes

## Working phrase list (HN Algolia comment search)

Short keyword-style queries yield emails. Full sentence phrase patterns return 0
results even when valid comments exist with emails.

**Working phrases (Sep 2026):**
- `"email me at"` — most productive, ~24 hits in 30-day window
- `"reach me at"` — low yield but clean
- `"contact me at"` — low yield
- `"drop me an email"` — good yield
- `"shoot me an email"` — good yield
- `"my email is" "gmail"` — useful for personal domains

**Phrases that returned 0 prospects (despite HN comments existing):**
- `"my business" "email me"`
- `"my startup" "email me"`
- `"i own a business" "email"`
- `"i run a business" "email"`
- `"my company" "reach me"`
- `"started a business" "my email"`
- `"built a business" "my email"`

## Root cause

The cutoff timestamp calculation was correct (`int((datetime.now() - timedelta(days=30)).timestamp())`).
The problem was phrase selection: HN Algolia's full-text search on comments matches
keyword adjacency, not natural language sentences. "email me at" finds the pattern
in context; "my business" "email me" as a two-word phrase pair fails because
HN's indexed comment text doesn't preserve that exact proximity pattern.

## Canonical script

Use `scripts/credit_scout_hn.py` — it has the correct phrase list, indexed
email dedup, and proper DB insert pattern. The old scripts in `/home/successbrian/`
(`business_credit_scout.py`, `business_credit_scout_simple.py`) have stale phrase
lists and should not be run directly.

## SKILL.md note

SKILL.md is at the 100K char limit. The Aug 29 notes reference non-existent
`references/` files (`aug29-hn-api-learnings.md`, `post-insert-verification-checklist.md`,
`hn-limitations-and-alternatives.md`, `pivot-github-cache-harvest-aug29.md`,
`aug30-incremental-bookmark-phrase-calibration.md`). These should be created or
those references removed to make room for new learnings. The curator should trim
the SKILL.md body and move the Aug 29 notes here as a reference.
