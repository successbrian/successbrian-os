# Church Staff Vertical Deployment Format

Last updated: Cycle #225 (2026-08-11)

## Entry Format

Church staff entries use **markdown table rows** (`||` prefix), NOT the 6-pipe (`||||||`) format used for Psychology Today entries. This is because church entries are grouped by organization with sub-headings.

```
### Part 1: CHURCH VERTICAL CONTINUATION -- N FRESH

**Christ Presbyterian Church (CPC), Edina -- cpcedina.org**

| # | Name | Role | Email | Why Got Backup |
|---|------|------|-------|----------------|
| 2277 | Katie Olson | Church Staff | katie@cpcedina.org | CPC Edina staff... |
| 2278 | Courtney McKinley | Church Staff | courtney@cpcedina.org | CPC Edina staff... |
```

## Key Differences from Psychology Today Entries

| Aspect | Psychology Today | Church Staff |
|--------|-----------------|-------------|
| Format | `|||||| N | **Name** | ...` | Markdown `||` table rows |
| Organization grouping | Individual | Under org sub-heading with domain |
| Counted in 6-pipe grep? | Yes | No (excluded from `grep -c '^||||||'`) |
| Email verified? | Scraped/not always | Yes (org-domain from oliabo_leads DB) |

## Implications for File Operations

- **6-pipe count** (667 as of Cycle #225) represents Psychology Today + some older entries, NOT the total lead count
- **Total lead count** is in the header line 4 (677 as of Cycle #225)
- **Cross-referencing** must use name-based grep, not pipe-format grep
- **Insertion** appends to end of file as a cycle summary section — no insertion into 6-pipe sequence needed

## Organization Tracking

| Organization | Domain | Total Staff in DB | Deployed | Cycles |
|-------------|--------|------------------|----------|--------|
| CPC Edina | cpcedina.org | 19 | 6 | #224, #225 |
| Mount Olivet Lutheran | mtolivet.org | 17 | 6 | #224, #225 |
| Normandale Lutheran | normluth.org | 2 | 1 | #225 |
| Cross of Glory | crossofglory.church | 8 | 6 | #223 |
| St. Gabriel | stgabrielhopkins.org | 2 | 2 | #223 |
| Hope Church | hopechurchmn.com | 2 | 2 | #223 |

## Future Church Organizations (from oliabo_leads, Cycle #225)

| Organization | Domain | Contacts | Status |
|-------------|--------|----------|--------|
| Oak Knoll Lutheran | oklutheran.org | 5 | UNTOUCHED |
| of the Cross | ofthecross.org | 6 | UNTOUCHED |
| hope-lutheran.org | hope-lutheran.org | 2 | UNTOUCHED |
| friendshipmn.org | friendshipmn.org | 1 | UNTOUCHED |
