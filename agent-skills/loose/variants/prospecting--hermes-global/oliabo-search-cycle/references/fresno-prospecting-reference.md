# Fresno Prospecting — Quick Reference

Extracted from nashville-search-cycle skill (see `references/fresno-cycle-c001-report.md` for full cycle log).

## Territory — 75-mile radius of Fresno, CA
- Core: Fresno, Clovis, Madera, Visalia, Tulare, Hanford
- Extended: Sanger, Reedley, Selma, Dinuba, Porterville, Chowchilla, Kerman, Coalinga, Firebaugh, Mendota, Auberry, Prather, Shaver Lake, Lakeshore, Kingsburg, Orosi, Orange Cove, Parlier

## Event Target
**Dream Big Fresno** — Saturday, August 15, 2026. Joe Morton (COO) speaking.

## NPI API Parameters (Highest-Yield Source)
```python
state=CA&city=fresno&taxonomy_description=[taxonomy]&limit=200&skip=[N]&enumeration_type=NPI-1
```
⚠️ **Taxonomy field is in `taxonomies[0].desc`, NOT in `basic.taxonomy_description`** (confirmed bug: basic field returns None in NPI v2.1).

## Known Yields (Jul 13, 2026)
- NPI Registry: 4,100 wellness providers, phone-only
- Echovita: 7 Fresno-area obituaries (name-only)
- DuckDuckGo: 0 useful results (confirmed useless for Fresno person discovery)
