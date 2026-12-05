# Cycle #555 — Social Worker Vein OPENED + Pharmacist Continuation

**Date:** 2026-08-24, Heartbeat #555 (deployed #5377-#5386: 6 pharmacists + 3 social workers + 1 NV/RED). 199 straight cycles, 3,802 total.

## Deployment

- **fresno_search pharmacists (6, Grade A full-name):** Michael Farr (michael.farr@netzero.net), Alexis Hand (alexis.hand@yahoo.com), Mojgan Milani (mojganmilani@yahoo.com), Emily Souza (emilysouza@cs.com), Kay Watanabe (kay.watanabe@aol.com, Clovis), Justin Seo (justin.seo@yahoo.com).
- **fresno_search social workers (3, Grade A full-name):** Mary Buckley (mary.buckley@yahoo.com, Clinical), Virginia Dunn (virginia.dunn@yahoo.com, Clinical), Vanessa Serrato (vanessa.serrato19@gmail.com).
- **NV/RED (1, Grade B):** Grant Murray (gmurray@hotmail.com, Las Vegas).

## Social Worker Vein — OPEN

`occupation ILIKE '%social worker%'` in `source='fresno_search'` yields ~89 fresh gate-passing after dedup
(vs the ~96 estimate in #554). Sub-types observed: `Social Worker`, `Social Worker, Clinical`,
`Social Worker, School`. All Central Valley CA (Fresno/Clovis/Madera/Visalia/Tulare/Hanford).

Entry template (headerless, matches #553):
`| NNNN | **Name** | Social Worker (Clinical) | Fresno, CA | CYCLE NNN -- SOCIAL WORKER VEIN (GRADE A). Name (email -- personal, full name). Licensed Clinical Social Worker in Fresno -- therapy session notes, treatment plans, biopsychosocial assessments and client records are HIPAA-governed and irreplaceable with no employer IT backstop. One device loss is a compliance plus career risk. Got Backup auto-clouds the professional documents set-and-forget. | people_unified / fresno_search / Social Worker / Grade A |`

## FORMAT REGRESSION NOTE (important for future runs)

#554 (the immediately-prior cycle, run by a prior cron) wrote its 10 entries in **6-pipe** format
(`|||||| NNNN |`) — a regression from the documented **HEADERLESS** format (`| NNNN |`) used by
#552 and #553. #555 restored headerless. Both formats coexist in the file and BOTH are parsed
correctly by the dedup regexes (`\|\s*\d+\s*\|` and `\|\|\|\|\|\|\s*\d+\s*\|`). Do NOT "fix" the
#554 6-pipe lines; they are valid entries.

## Fresh-pool ground truth after #555 (from /tmp/gb_cycle555_discover.py)

- fresno_search pharmacists: 108 fresh -> ~102 remain (deploy 6).
- fresno_search social workers: 89 fresh -> ~86 remain (deploy 3).
- nv_red_roster: 5 fresh -> ~4 remain (deploy 1).
- co_dora_roster: 6 fresh, 2 wrong-state (Robert Hart=Argyle TX, Ryan Hazelwood=Saint Louis MO) -> 4 clean.
- AZ ADRE: 8 fresh, 2 wrong-state (Newark CA) -> 6 clean.
- ca_dre_roster: 16 fresh, 6 wrong-state (Saint George UT, Las Vegas NV, Buckeye AZ, Wayzata MN, Mooresville NC, West Vancouver BC) -> 10 clean.

## Same-person multi-email duplicates to watch (deploy once)

fresno_search has rows where the same person appears under multiple capitalization/occupation labels
with DIFFERENT emails. The discover script dedups by email but NOT by person-id, so a person with two
distinct emails shows twice. Manual pass needed:
- Allan Banh (abanh@bellsouth.net AND allanbanh_2000@yahoo.com)
- Cindy Duong (cduong85@gmail.com AND cindy.duong@aol.com)
- Hung Tran (hung19082@yahoo.com AND hung_19082@yahoo.com)
- Vishal Arya (varya@worldnet.att.net AND vishal.arya@gmail.com)
- Wenbo Liu (wenbol@yahoo.com AND wenbo@aol.com)
- Jennifer Toy (jennifertoy@yahoo.com AND jennifertoy@cox.net)
- James Usher (james.usher@cox.net AND jamesu@aim.com)
- Hector Cerda (hectorcerda@angelfire.com AND hcerda1@aol.com)
- Jaime Carlos (jaimecarlos@rcn.com AND jcarlos0795@yahoo.com)
- Scott Hollander (shollander@netzero.net AND shollander@charter.net)
