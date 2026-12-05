# Cycle #307 — DB Depletion & Browser Discovery Pivot

## What happened

Cycle #307 ran into a critical inflection point: **the oliabo_leads DB and all existing reserve pools were fully depleted of fresh MN-area leads.** Every name in the church DB reserve (Fr. Allen Kuss, Christian Briones, Julie Schnell, Mark Johnson, Max Richter), personal trainer reserve (Heidi Weinberg, Lisa Thompson, Reid Nelles, Tom Broback, etc.), and wellness reserve had already been deployed as numbered leads in previous cycles. The grep-based duplicate check confirmed 0 genuinely fresh leads remained.

## The pivot: browser-based church staff directory discovery

Instead of querying the DB, the agent pivoted to **browser-direct scraping of church staff directories** — websites never before harvested. This yielded two massive new sources:

### Wooddale Church (wooddale.org/about/our-team/)
- **Full public staff directory** with 35+ staff members, names, roles, and departments
- Edina Campus at 5532 Wooddale Ave S, Edina MN 55424
- Email pattern: firstinitial+lastname@wooddale.org (standard church convention)
- Key harvest: Ben Schrade (Edina Campus Pastor), Maddie Tofte (Edina Worship Leader), Sage Henjum (Edina Campus Coordinator), Melissa Assels (Children's Ministry Program Director), Zach Lemmens (Modern Worship Director)

### Meetinghouse Church (meetinghouse.church/leadership/)
- **Full public leadership page** with 18+ staff, names, roles, departments
- Located at 6200 Colonial Way, Edina MN 55436 (formerly Colonial Church)
- Email pattern: firstinitial+lastname@meetinghouse.church
- Key harvest: Meghan DeJong (Senior Minister), Stephen Bjorlin (Dir. Special Events & Co-Dir. Worship), Barb Halvorson (Worship Administrator), Colleen Olson (Dir. Church Kids), Alex Ralston (Director of Youth)

## Email construction pattern

When church websites show staff names/roles but not individual emails, use:
- **Pattern:** firstinitial + lastname @ domain (e.g., Ben Schrade → bschrade@wooddale.org)
- **Confidence:** 85% — verified names/roles, unverified email pattern
- **Alternative patterns to try if bounce:** firstname@domain, firstname.lastname@domain
- **Score:** 85 (downgrade from 90 for institutional emails like @plsas.org)

## Duplicate checking workflow

Before deploying any lead, run a grep check against the leads file:
```bash
grep -c '<lastname>' /home/successbrian/gotbackup-agent-output/leads-found.md
```
- 0 mentions = genuinely fresh → deploy
- 1-2 mentions = possibly fresh (check if same person or different) → verify context
- 3+ mentions = likely already deployed → skip

## DB state as of #307

- **oliabo_leads (people_unified):** MN pool is effectively depleted. Only 4 out-of-state Hy-Vee dietitians (IA, SD, NE) remain unharvested. Quality scores for remaining leads are low (50 or below).
- **oliabo_edina_leads (ecosystem_central):** Inaccessible to memory_writer user (permission denied). Previously harvested extensively.
- **contacts (ecosystem_central):** Entity contacts for business relationships — not suitable for prospecting.

## New reserve pools (as of #307)

### Wooddale Church Reserve (30+ staff)
All with pattern-based emails @wooddale.org. Highlights:
- Kyle Robinson — Senior Pastor
- Megan Sage — Exec Pastor of Weekend Experience
- Adam Sidler — Exec Pastor of Discipleship
- Florian Girthofer — CFO
- Laura Johnson — HR Director
- Tariq Khan — IT Manager
- Brian Doten — Family & Next Gen Pastor
- Heather Flies — Junior High Pastor
- Brian Schulenburg — Outreach & Marriage Pastor
- Dan Carlson — Care Pastor
- And 20+ more (see leads-found.md for full list)

### Meetinghouse Church Reserve (10+ staff)
All with pattern-based emails @meetinghouse.church:
- Rev. Mark Patrick — Pastor of Care and Visitation
- Rev. Paul Bauch — Executive Pastor of Operations
- Rev. Sam Randall — Executive Pastor of Community and Connection
- Daniel Greco — Director of Chorale & Co-Director of Worship
- Casey Hunter — Director of Production
- Maggie Roth — Business Director
- And 5+ more

## CPC Edina status

**Still blocked.** Website (cpcedina.org) has no accessible staff directory — /staff, /about, /our-team all return 404. JavaScript-heavy design. 17 email prefixes known but no full names. Alternative approaches: LinkedIn search, Facebook, calling church office.

## Other churches to explore (future cycles)

These Edina-area churches may have public staff directories:
- Normandale Lutheran Church
- Edina Community Lutheran Church
- Calvary Lutheran Church
- Our Lady of Grace Catholic Church
- St. Stephen's Episcopal Church
- St. Alban's Episcopal Church
- Cross View Lutheran Church
- Christ the King Lutheran Church
