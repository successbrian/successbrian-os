# Cycle 41 — Aug 11, 2026

**Method:** GitHub clone depth 100 (bitcoin) + depth 50 (anchor, go-multihash)

**DB state:** 637 records at start → 648 at end (+11)

## Repos Mined

| Repo | Raw | Filtered | New | Status |
|------|-----|----------|-----|--------|
| `coral-xyz/anchor` | 27 | 9 | 2 | ~2 remaining |
| `multiformats/go-multihash` | 35 | 7 | 0 | **SATURATED** |
| `bitcoin/bitcoin` (depth 100) | 1,321 | 419 | 9 | ~170 remaining |

## Leads Inserted

| Name | Email | Repo |
|------|-------|------|
| Hernan Marino | hernanmarino@protonmail.com | bitcoin |
| Thomas Giudici | thomas.giudici@proton.me | bitcoin |
| Wladimir J. van der Laan | laanwj@protonmail.com | bitcoin |
| Abhinav Gautam | abgautam1017@gmail.com | anchor |
| Ebrahim Eldesoky | at264939@gmail.com | anchor |
| Alex van der Peet | alex.van.der.peet@gmail.com | bitcoin |
| Alfonso Roman Zubeldia | alfonsoromanz24@gmail.com | bitcoin |
| Andriy Voskoboinyk | andriivos@gmail.com | bitcoin |
| Arnab Sen | arnabsen1729@gmail.com | bitcoin |
| Aseem Sood | asood123@yahoo.com | bitcoin |
| Ashley Holman | dscvlt@gmail.com | bitcoin |

## ProtonMail captures: 3 (Hernan Marino, Thomas Giudici, Wladimir van der Laan)

## Cross-repo dedup
- 1,383 raw across 3 repos
- 359 unique after email dedup
- 205 not in DB (617 existing emails checked)
- 187 passed strict name quality filter
- 11 selected for insertion (prioritized ProtonMail + diverse repos)

## Lessons
- `go-multihash` is fully saturated — retire from rotation
- `anchor` still has ~2 remaining — one more cycle worth doing
- `bitcoin/bitcoin` depth 100 is the gift that keeps giving — 9 leads from a single cycle, ~170 remaining
- Strict name filtering (uppercase first letter, 2+ char names, skip pseudonyms) reduces 205→187 but yields higher quality
