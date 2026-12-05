# Cycle #543 -- NV/AZ FINISH + CO/CA Continuation + Expanded Whitelist Round 2

## Deployment (2026-08-24)

10 deployed (#5257-#5266), total 3,682, 187 straight cycles.
- **NV/RED (3):** Robert Mills, Vanessa Avila, Xiaohong Li -- the #542 carry-forward reserves.
- **AZ/ADRE (1):** Stamatios Benetos -- the #542 carry-forward reserve.
- **CO DORA (3):** Sandra Hill (Evergreen), Charles Townsend (Denver), Dee Brown (Pueblo).
- **CA DRE (3):** Matthew Rice (Laguna Niguel), Arsenio Rivera (San Jose), Sylvia Martinez (La Mirada).

## KEY FINDING -- the rosters are NOT near-exhausted

The #542 summary estimated "~3 NV / ~1 AZ / ~10 CO / ~7 CA remain". The EXPANDED whitelist
(cycle #538) plus a second round of legacy-domain additions surfaced FAR more fresh candidates:
- nv_red_roster: 19 fresh (was "~3 remain")
- AZ ADRE: 27 fresh (was "~1 remain")
- co_dora_roster: 28 fresh (was "~10 remain")
- ca_dre_roster: 34 fresh (was "~7 remain")

Root cause: the original whitelist missed legacy ISP/webmail domains that these late-90s/early-2000s
real estate registrations overwhelmingly use. Round-2 additions beyond cycle #538:

```
usa.net (NetAddress), snet.net (SNET/SBC), bellatlantic.net (Verizon predecessor),
rcn.com, flash.net, webtv.net, myway.com, mac.com, zoominternet.net, centurytel.net,
alltel.net, blackplanet.com, compuserve.com, eudoramail.com, lycosmail.com, gateway.net,
knology.net, consolidated.net, suscom.net, voyager.net, stargate.net, remarq.com,
flex.net, ibm.net, inbox.com, hushmail.com, jps.net, netcom (ix.netcom.com)
```

## Name-match gate REFINEMENT (prefix-based Case 2)

The cycle #541 token gate had a false-reject for initial+lastname concatenations and a
false-ACCEPT for different-given-name+lastname (johnharris for Jason Harris). Refined logic:

For a local-part that starts with first-initial AND contains the last name, strip the last
name to get the prefix, then:
- prefix == '' or prefix == first -> accept (pure lastname or full first+last)
- prefix.startswith(first) and remainder <= 2 chars -> accept (first + middle initial, e.g. "sarahl" = Sarah L.)
- prefix length >= 3 -> REJECT (different given name, e.g. "johnharris" for Jason Harris)
- prefix length 1-2 -> accept (initials, e.g. "sbenetos" = S. Benetos)

This correctly rejects johnharris@wowway.com (Jason Harris) while accepting sbenetos@flash.net
(Stamatios Benetos) and x0li@snet.net (Xiaohong Li).

## Manual rejections still required (residual false positives)

The script output still requires a manual pass for:
- **Wrong-state cities:** AZ track has Newark CA rows (Paul Anderson, Michelle Fenstermaker,
  Baggio Saldivar); CO track has Saint Louis/Memphis/Argyle; CA track has Las Vegas NV, Saint
  George, Mooresville, West Vancouver BC, Buckeye (AZ), Wayzata (MN).
- **Spouse/couple local-parts (from cycle #538):** eallenparker (Parker) for Elliot Allen,
  xyangjess (Jess) for Xiao Yang, seantawnibrown (Tawni), patrickmaddenschmidt (Phyllis Schmidt).
- **Nickname/joke local-parts:** rdkingtut (Ron King), kangarakaroo (Keesok Kang), sksommerutah
  (Steven Sommer -- "utah" suffix + wrong state signal).
- **Institutional domains:** mail.house.gov (Michael Bell) -- reject .gov/.mil/.edu.

## Working script

`/tmp/gb_filter_543.py` (this cycle's filter+dedup, reusable). Dump CSVs via:
`psql -d people_unified -c "COPY (SELECT id, first_name, last_name, city, state, primary_email,
lead_score, status FROM people.people WHERE source='unified_agents|<track>' AND primary_email
LIKE '%@%') TO STDOUT WITH CSV HEADER"`.

Tracks: nv_red_roster, "AZ ADRE Individual Licensee" (space), co_dora_roster, ca_dre_roster.
