# Cycle #534 -- CO DORA + CA DRE + FL/DBPR (10 deployed)

## Deployment (2026-08-24)

- 10 deployed (#5167-#5176), total 3,592, 178 straight cycles.
- **CO DORA (4):** Andrew Hau (Denver), Brittany Thompson (Littleton), Cameron Hardison (Englewood), Kiana Walker (Aurora).
- **CA DRE (4):** Alfonso Hernandez (San Jose), Angela Ornelas (Rancho Cucamonga), Christopher Hill (Riverside), Kristen Nesselrod (Tustin).
- **FL/DBPR (2):** Douglas Kasting (Tampa), Scott Lloyd (St Petersburg).
- All 10 Grade B personal emails, name-matched, deduped by email AND name.

## Correction: AZ source string

The exact AZ track source is `unified_agents|AZ ADRE Individual Licensee` (167 email-bearing rows), NOT `unified_agents|az_adre` (0 rows). The older cycle-504 note listing `az_adre` is wrong.

## Correction: FL/DBPR is NOT fully drawn down

Prior note (#533) said FL had "~1-2 personal-email realtors remain (data-quality rejects)". Re-query surfaced ~17 CLEAN personal-email rows (dkasting, sslloyd, craige, rporter12, brpotter, jledea, etc.). The "drawn down" claim was premature -- final drawdown extends 1-2 more cycles.

## Re-query surfaced deeper reserves than estimated

- CO DORA: ~55 clean personal-email candidates (prior estimate ~24).
- CA DRE: ~45 clean personal-email candidates (prior estimate ~25).
- Cause: a looser name-match gate in the fresh-candidate script lets through more name-matched locals that the prior agent may have over-rejected. Manual eyeball still required before deploy -- the script's gate alone lets through spouse/different-given-name locals (e.g. thoai.le for Alan Le, courtney_carrier for Craig Carrier).

## Entry format (unchanged, confirmed)

`| NNNN | **Name** | Real Estate Agent | City, ST | CYCLE NNN -- <TRACK> REALTOR TRACK (GRADE B). <Name> (<email> -- personal). <why Got Backup fits>. | people_unified / unified_agents|<track> / Real Estate Agent / Grade B |`
