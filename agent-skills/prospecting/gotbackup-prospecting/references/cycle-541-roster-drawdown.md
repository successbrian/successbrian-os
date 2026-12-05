# Cycle #541 — Roster Track Draw-Down (NV/AZ + CO/CA) — Working Technique

> ⚠️ **STALE CODE WARNING (Cycle #552):** The `name_match()` token-split code in section 3 below
> is OUTDATED. Its lead-token check over-rejects `fi+last` (`gbatth`) and `first+li` (`evelink`)
> concatenations, making rosters look near-exhausted. Use the **reduced-local-part EQUALITY gate**
> instead: `norm(local) in {first, first+last, last+first, fi+last, first+li}`. See
> `cycle-552-gate-correction-pharmacist-vein.md`.

Proven end-to-end pipeline for pulling clean personal-email realtor candidates from the four active
roster tracks in `people_unified.people.people`, filtering them, deduping, and deploying.

## 1. Dump candidates from the DB

The `people.people` table has ONE ROW PER (person, status, email). `primary_email` is spread across
many rows per person, so a `WHERE primary_email LIKE '%@%'` dump returns one row per (id, email) combo.
That is exactly what candidate extraction wants.

```bash
for t in "nv_red_roster" "co_dora_roster" "ca_dre_roster" "AZ ADRE Individual Licensee"; do
  fname=$(echo "$t" | tr ' ' '_' | tr -d "'")
  sudo -u postgres psql -d people_unified -c \
    "COPY (SELECT id, first_name, last_name, city, state, primary_email, lead_score, status
     FROM people.people WHERE source='unified_agents|${t}'
     AND primary_email LIKE '%@%' AND primary_email IS NOT NULL)
     TO STDOUT WITH CSV HEADER" > "/tmp/gb_${fname}.csv"
done
```

Track sizes (rows WITH email): nv_red_roster ~131, co_dora_roster ~533, ca_dre_roster ~592,
AZ ADRE ~167. (The full tables are 31K-483K rows; almost all have NULL email.)

`source` values: `unified_agents|nv_red_roster`, `unified_agents|co_dora_roster`,
`unified_agents|ca_dre_roster`, `unified_agents|AZ ADRE Individual Licensee` (note the SPACE, not a pipe).

## 2. Personal-domain whitelist (EXPANDED)

Standard webmail + legacy ISP/webmail. Reject anything else (business/catch-all domains).

Standard: gmail.com, yahoo.com, hotmail.com, outlook.com, live.com, aol.com, icloud.com, me.com,
protonmail.com, proton.me, pm.me, msn.com, ymail.com, hotmail.co.uk.
Legacy ISP/webmail: cs.com, netscape.net, latinmail.com, juno.com, netzero.net, netzero.com,
sbcglobal.net, bellsouth.net, comcast.net, att.net, verizon.net, earthlink.net, cox.net, charter.net,
roadrunner.com, rr.com, twc.com, optonline.net, nyc.rr.com, mindspring.com, peoplepc.com, excite.com,
lycos.com, mail.com, embarqmail.com, centurylink.net, q.com, windstream.net, frontier.com,
suddenlink.net, mediacombb.net, spectrum.net, sprynet.com, flash.net, ameritech.net, pacbell.net,
swbell.net, bellsouth.com, insightbb.com, wowway.com, cableone.net, bresnan.net, comcast.com.

Also accept any `*.rr.com` and `*.aol.com` suffix (hawaii.rr.com, cinci.rr.com, kc.rr.com,
san.rr.com, rochester.rr.com, austin.rr.com, etc.).

Reject corrupted domains: `@gmail.comu`, `@yahoo.comm` pass a naive `@(gmail|yahoo|...)\.` regex
because only the PREFIX is matched. Verify the FULL domain and skip trailing-letter corruption.

## 3. Name-match local-part gate (token-based, Cycle #541 fix)

The naive `if first in local_norm` (bare substring) false-positives when the first name is a substring
of the LAST name (Denis -> denisov). Match the first name as a TOKEN instead:

```python
import re
def norm(s):
    return re.sub(r'[^a-z]', '', s.lower())

def name_match(first, last, email):
    first, last = norm(first), norm(last)
    if not first or not last:
        return False
    local = email.split('@')[0].lower()
    # leading token = word before first ./_/digit
    lead = re.split(r'[._\-\d]', local)[0]
    lead_norm = norm(lead)
    # REJECT: leading token is a DIFFERENT >=3-char given name (spouse/other person)
    if len(lead_norm) >= 3 and lead_norm != first:
        return False
    # first name present as a TOKEN (bounded by separator/digit/string edge), not bare substring
    tokens = re.split(r'[._\-\d]+', norm(local))
    if first in tokens:
        return True
    # OR local-part starts with first initial AND last name present
    if norm(local).startswith(first[0]) and last in norm(local):
        return True
    return False
```

Known false positive to keep rejecting: Denis Denisov -> `irene.denisov@gmail.com` (leading token
"irene" is a different given name; "denis" only matches inside "denisov").

## 4. Dedup

Build `deployed_emails` (lowercased) and `deployed_names` (lowercased, norm'd) from the leads file.
Only match on DEPLOYED-entry lines: `re.match(r'^\|+\s*\d+\s*\|', line)`. **CRITICAL (Cycle #594):**
the regex MUST use `\|+` (one-or-more pipes), NOT `\|` (single pipe). The leads file holds BOTH the
headerless `| NNNN |` format (~3,154 rows) AND the legacy `|||||| NNNN |` 6-pipe format (~1,022 rows).
A single-pipe regex `^\|\s*\d+\s*\|` silently MISSES the 1,022 legacy rows, falsely surfacing already-deployed
people as "fresh" -- #594 nearly re-deployed Rahul Golani (already #5662) and Miroslav Stanic (already #5664)
from Cycle #583 before email-grep caught it. Emails via
`([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})`; names via `\*\*(.+?)\*\*`. Normalize BOTH sides
with `norm()` (strip all non-alpha) before comparing names — `"amyalvarez"` vs `"amy alvarez"` was a
prior false-fresh bug (Cycle #524).

## 5. Status semantics (do NOT over-filter)

`status` values observed: `` (NULL/unprocessed), `no_contact_found`, `enriched`, `verified_msv`,
`discovered`, `suspect`, `prospect`, `dead_domain`, `migrated_clean`, `bad`. `lead_score` 0/39/50/55.

`status=dead_domain` + `lead_score=0` is a BATCH-VERIFICATION ARTIFACT, not a live verdict — many
clean personal-webmail rows (gmail/aol/att) are flagged dead_domain. Cycle #540 and #541 both deployed
dead_domain rows fine. Do NOT use `dead_domain` as a filter.

## 6. Wrong-state city contamination (reject)

Known contaminants by track (city is not in the track's state):
- co_dora_roster: Saint Louis (MO), Memphis (TN), Raleigh (NC), Minneapolis (MN), Bozeman (MT)
- ca_dre_roster: Honolulu (HI), Saint George (UT), Las Vegas (NV)
- az_adre: Bloomington (MN), Newark (CA)
- fl_dbpr: Minneapolis (MN)

Prefer candidates whose `city` is real for the track's state.

## 7. Deploy via SAFE-APPEND (never write_file on the leads file)

```bash
cd /home/successbrian/gotbackup-agent-output
cp leads-found.md leads-found.md.bak.cycleNNN
# patch the 2 header lines (line 3 "Last updated" + line 4 "Total leads")
# write the new-cycle block to /tmp/gb_cycleNNN.md (ASCII only, no emoji)
cat /tmp/gb_cycleNNN.md >> leads-found.md
# verify: grep -E '^\| 52XX \|' leads-found.md  (confirm IDs + count)
```

Current row format (headerless 6-column, from Cycle #540/541):
`| NNNN | **Name** | Real Estate Agent | City, ST | CYCLE NNN -- TRACK TAG (GRADE B). Name (email -- personal, full name). Licensed <state agency> agent in <city>, <market> -- commission-only with contracts, disclosures and a client book on personal hardware and no brokerage IT. A device loss mid-transaction wipes the record. Got Backup keeps the whole book protected automatically. | people_unified / unified_agents|<track> / Real Estate Agent / Grade B |`

State agency names: NV = Nevada Real Estate Division, AZ = Arizona Department of Real Estate,
CO = Colorado Division of Real Estate (DORA), CA = California Department of Real Estate (DRE).
