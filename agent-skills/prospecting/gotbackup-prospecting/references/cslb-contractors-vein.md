# cslb_contractors Vein — Complete Extraction Pattern (PRIMARY small-biz-owner source)

Current sole active vein as of cycle #631 (~2,549 fresh name-matched candidates). This is the
"Licensed Contractor (small-biz-owner)" pipeline. Every candidate is a CSLB license principal
— a 1099 independent contractor with contracts/bids/project files and zero employer IT.

## Source location & schema

- Table: `people_unified.people.people` (schema `people`, NOT `public`)
- Columns: `primary_email` (NOT `email`), `city`/`state` (NOT `location`)
- Filter: `source='cslb_contractors'`
- `extra_data` jsonb keys: `notes`, `source`, `metadata.notes`, `metadata.lead_id`,
  `metadata.source_url`, `quality_score`, `dead_domain_reason`, `mirror_from`

## `extra_data->>'notes'` format (parse with regex)

```
CSLB contractor principal | Business: <COMPANY NAME> | License: <N> | Role: <Sole Owner|...> | Email from TX Notary Public Commissions (Socrata).
```

- `Role:\s*([^|]+)` → role (can be COMPOUND: `Sole Owner| Sole Owner| Responsible Managing Officer/Chief Executive Officer/President`)
- `Business:\s*([^|]+)` → business/DBA name
- `License:\s*([^|]+)` → license number
- **Trade is DERIVED from the business name** (e.g. `GATES GARAGE DOOR SERVICES` → "Garage Door Services").
  It is not stored as its own column — hand-label the trade per candidate for the entry text.

## Dump query (Unix socket, trust auth)

```
psql -h /var/run/postgresql -U successbrian -d people_unified -t -A -F $'\t' \
  -c "SELECT id, first_name, last_name, city, state, primary_email, extra_data->>'notes' AS notes
      FROM people.people WHERE source='cslb_contractors' AND primary_email ~ '@';" > /tmp/cslb_NNN.tsv
```

~21,994 rows carry emails (Aug 2026). Do NOT `COUNT(*)`/`GROUP BY` the full table — dump to TSV and filter in Python.

## Filter gates (apply in this order)

1. **Domain whitelist** — exact full-domain match against a personal/ISP/webmail set. cslb rows
   carry legacy ISP domains, so keep it BROAD:
   gmail/googlemail/yahoo(.ca/.es/.co.uk)/hotmail(.co.uk/.ca)/outlook/live(.ca)/msn/aol/icloud/me/mac,
   protonmail/pm.me/proton.me, comcast.net, att.net, sbcglobal.net, bellsouth.net, netzero.com,
   juno.com, swbell.net, earthlink.net, verizon.net, charter.net, cox.net, roadrunner.com,
   centurytel.net, frontier(.net), embarqmail.com, wowway.com, windstream.net, pacbell.net, cs.com,
   suddenlink.net, lycos/excite/peoplepc/mindspring/mediaone/angelfire/netscape/latinmail,
   mail.com, zoho.com, hey.com, fastmail(.com/.fm), tutanota/tutamail/tuta.io/keemail.me/cock.li,
   riseup.net, disroot.org.
   Verify the FULL domain (reject trailing-letter corruption like `gmail.comu`).

2. **Name-strength gate (reduced-local-part EQUALITY)** — the PRIMARY quality signal:
   - strength A: `norm(local) == norm(first)+norm(last)` OR `norm(last)+norm(first)`
   - strength B: `norm(local) == norm(first)[0]+norm(last)` OR `norm(first)+norm(last)[0]`
   - else REJECT. `norm()` strips all non-alpha and lowercases (drops digits, dots, underscores).

3. **Dedup email** — exact lowercased email match against deployed set.

4. **Dedup name** — normalized `first+last` AND `last+first` against deployed name set.

5. **City contamination** — reject wrong-state cities (BAD_CITIES): reno, yakima, sandy, mclean,
   cave junction, las vegas, alpharetta, asheville, raleigh, memphis, saint louis, minneapolis,
   bozeman, miami, orlando, atlanta, portland, seattle, phoenix, denver, houston, dallas, austin,
   san antonio, nashville, chicago.

6. **Role filter** — reject `responsible managing employee`; reject PURE `responsible managing officer`
   unless an owner keyword is also present.

## Rank (highest conversion first)

owner (`sole owner`/`chief executive`/`ceo`/`president`/`managing member`/`general partner`/`partner`/`member`/`officer`)
+ strength A first, then owner+B, then non-owner+A/B. Prefer **Sole Owner** over combined RMO/CEO roles
when possible; a candidate with `Sole Owner| Sole Owner| Responsible Managing Officer` is still owner-level.

## Deployed entry format (headerless 6-column markdown)

```
| NNNN | **Name** | Licensed Contractor (TRADE) | City, CA | 🆕 CYCLE NNN — SMALL-BIZ-OWNER VEIN (SOURCE: cslb_contractors, Grade A). Name (email — personal, name-matched local-part: "reducedlocal" = first + last). CSLB-licensed contractor principal — Sole Owner of BUSINESS (License #N) in City. 1099 license-holder with client contracts, bids, project files, and business records — no employer IT, no safety net. One device loss = lost contracts plus client trust. Got Backup auto-clouds the business archive set-and-forget. CSLB license #N. | people_unified.people.people / cslb_contractors / Licensed Contractor / Grade A |
```

Quote the REDUCED local-part in the entry (digits/dots stripped), e.g. `silverio.garcia.2003@gmail.com` → `"silveriogarcia"`.

## New pitfalls (cycle #631)

- **Name-grep cross-name false positive:** `grep -ciE "James.*Beck"` returned 1, but it matched
  "James" (a SURNAME in a held-reserve list) + "Lembeck" on the SAME line — not a real "James Beck".
  Rule: when name grep >0 but EMAIL grep ==0, read the actual context line before treating it as a
  duplicate. **Email-level dedup is ground truth; name-level is a belt-and-suspenders signal only.**

- **patch-tool "modified by sibling subagent" warning is often a false alarm** from stale bookkeeping.
  When it fires, re-verify actual state instead of panicking: (a) `ps aux | grep gotbackup` for a
  concurrent process, (b) last lead number `grep -oE '^\| [0-9]+ \|' ... | grep -oE '[0-9]+' | tail -1`,
  (c) candidate-email `grep -cF` against the live file. If no concurrent process AND candidates are
  still 0-hit AND last-lead-number still equals the prior cycle's tail, proceed with the append.
