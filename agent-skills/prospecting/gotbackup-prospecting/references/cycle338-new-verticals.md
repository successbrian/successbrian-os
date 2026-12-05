# New Verticals & Sources — Cycles #337-#338

## 🔥 ICF Coaches (Cycle #338)

**Source:** `people.people` with `source = 'icf_minnesota'`

The International Coach Federation Minnesota chapter is a brand-new data source discovered in Cycle #338. These are certified professional coaches — solo operators with no employer benefits. The `source` column in `people.people` tracks this explicitly.

**Query pattern:**
```sql
SELECT id, first_name, last_name, occupation, city, state, primary_email, tags, source
FROM people.people 
WHERE primary_email IS NOT NULL
AND state ILIKE 'MN'
AND source = 'icf_minnesota'
ORDER BY id DESC;
```

**Yield:** 9 fresh coaches discovered. 7 deployed in Cycle #338, 2 held in reserve.

**Why this matters:** Professional coaching associations exist in every city. Each chapter is a potential goldmine of self-employed professionals with no benefits. This source diversification proves we can expand beyond `oliabo_edina_*` sources.

**Deployed (Cycle #338):**
- Jalaal Madyun (Golden Valley) — madyunja@gmail.com
- Christina Meinberg (Edina) — cmeinbergcoaching@gmail.com
- Kathryn Senn (Eden Prairie) — kathryndsenn@outlook.com
- Sarah Vanasek (Edina) — sarah@smvcoaching.com
- Heather Galli (Hopkins) — Galli@gvtel.com
- Jan Williams (Hopkins) — sixdirectionsllc@gmail.com
- Angie Schott (Minnetonka) — angie.schott@hotmail.com

## 🦷 Dental Vertical (Cycle #338)

**First lead:** Karl Anderson — Sedation Implant Dentist, St. Paul MN — karidanderson@hotmail.com — Source: `fec_donor`

Dentists are the highest-value Got Backup prospect type discovered:
- Self-employed ✓
- Physically demanding (back/neck/hands) ✓
- High income ✓
- No employer STD/LTD ✓

**Expansion path:** Dental associations, dental society directories, DDS/DMD databases. One lead now, massive untapped reservoir.

## 💄 Esthetics Vertical (Cycle #338)

**First lead:** Deanna — PMU Artist / Skin Rejuvenation, Edina MN — ezinabeauty24@yahoo.com — Source: `web_search_direct`

Solo beauty professionals are pure gig economy workers: self-employed, physically precise hands-on work, no benefits, no safety net.

**Held in reserve (fresh, verified emails):**
- Restart Day Spa — Massage Therapist / Esthetician, Edina — restart1.edina@gmail.com
- Dani Klath — Massage Therapist & Esthetician, Edina — daniklath@yahoo.com

## 🪡 Acupuncture (Cycles #337-#338)

5 acupuncturists deployed across 2 cycles. Vertical is maturing. Reservoir: ~25 fresh remaining in `people.people`.

## Cross-Reference Dedup Pattern

Before deploying any lead, verify against the leads file to avoid duplicates:

```python
# In execute_code, batch-check names:
from hermes_tools import terminal

names_to_check = ["Name One", "Name Two", ...]
for name in names_to_check:
    cmd = f"grep -c '{name}' /home/successbrian/gotbackup-agent-output/leads-found.md 2>/dev/null || echo '0'"
    r = terminal(cmd, timeout=5, workdir="/home/successbrian")
    count = int(r.get("output", "0").strip() or "0")
    if count > 0:
        print(f"DEPLOYED: {name} ({count}x)")
    else:
        print(f"FRESH: {name}")
```

**Note:** Single quotes in grep patterns are safe for names. For names containing apostrophes (O'Brien), use double-quote wrapping: `grep -c "O'Brien"`.

## DB Query Performance Notes

- **ILIKE on `occupation` column times out** on broad patterns (naturopath/homeopath query timed out at 30s in Cycle #338). Use exact-match or `source`-based queries instead.
- **`source = 'icf_minnesota'`** is fast (< 1s) — prefer source-based queries over occupation ILIKE.
- **Batch queries via `execute_code`** — run multiple targeted queries in parallel rather than one broad ILIKE. Each query is a separate `terminal()` call but they run in sequence within the Python script.
- **`people.people` column is `primary_email`** NOT `email`. Column is `city`/`state` NOT `location`.
