# Cycle #523 -- CO DORA TRACK OPENED + Name-Gate Refinement (10 deployed)

## Deployment (2026-08-22)

- 10 deployed (#5050-#5059), total 3,475, 167 straight cycles.
- **CO DORA OPENED (5):** Robert Anderson (Denver), Jessica Brown (Denver), Cindie Day (Centennial), Debra Gonzales (Walsenburg), Jacob Gordon (Lakewood).
- **FL/DBPR continued (5):** Jim Ball (St. Pete Beach), Ellen Barber (Melbourne), Wade Dease (Plant City), Jessica Gaines (Ft Lauderdale), Henry Guillen (Hollywood).
- All 10 Grade B personal emails, name-matched, deduped by email AND name against leads-found.md.

## Name-match gate refinement (the courtney_carrier case)

The #517 gate's second branch (`local.startswith(first_initial) AND lastname in local`) is too permissive: it admitted `courtney_carrier@yahoo.com` for "Craig Carrier" -- starts with 'c', contains 'carrier', but 'courtney' is a full DIFFERENT given name (a spouse email, same class as irene.denisov / john.frisby / jharvey74 / lilmtnchill).

Fix: reject any local-part whose LEADING token (word before the first `.`/`_`/digit) is a >=3-char plausible given name that does NOT match the prospect's first name. Legit initial+lastname concatenations carry no separate given-name token: `aselimi`=A. Selimi, `acarnago`=A. Carnago, `ahajirnia`=A. Hajirnia.

## Data-quality rejects observed this cycle

- **Corrupted domains that PASS the personal-domain regex:** `janiceworldwide@gmail.comu` and `pjohnson@yahoo.comm`. The `@(gmail|yahoo|...)\.` regex matches the prefix only; trailing junk survives. Verify the full domain, skip trailing-letter corruption.
- **Wrong-state cities on rosters:** `co_dora_roster` has Raleigh/Memphis/Saint Louis/Minneapolis/Bozeman city values; `fl_dbpr` has Minneapolis. State is correct (these are realtor rosters keyed by state), but city is stale/contaminated -- prefer candidates whose city is a real municipality in the correct state.

## Fresh-candidate script pattern (proven this cycle)

write /tmp/gb_fresh.py, then `python3 /tmp/gb_fresh.py`:
1. Load all deployed emails + names from leads-found.md (regex the `| NNNN | **Name** | ...` headerless rows).
2. For each track (`co_dora_roster`, `fl_dbpr`, `ca_dre_roster`), run `subprocess.run(["psql","-h","/var/run/postgresql","-U","successbrian","-d","people_unified","-t","-A","-F","\t","-c", sql])` filtering `source='unified_agents|<track>'` AND `primary_email ~ personal-domain-regex`.
3. Apply name-match gate (with the leading-token refinement above), dedup email+name, print FRESH only.

Never select from raw psql output -- only from the script's FRESH output (the #518 cross-label-dup lesson).
