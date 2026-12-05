# Cycle #718 — New Source Verticals (2026-08-28)

10 deployed (#6430–#6439). **254 running total leads.** 3 new source verticals unlocked.

## New Source #1: `npi_nashville_Social_Worker` — ⭐ HIGHEST BACKUP NEED FOUND

| Field | Value |
|-------|-------|
| Size | 5,722 records (3,318 Clinical + 2,328 General + 76 Case Mgr) |
| Profession | Clinical Social Worker, Social Worker, Case Manager/Care Coordinator |
| Location | Nashville TN metro |
| Email | Unknown — check primary_email AND people.emails |
| Why top-tier | HIPAA-protected therapy notes + case management records. Independent private-practice clinicians. Highest device-loss liability exposure of any vertical found so far. |
| Query | `source = 'npi_nashville_Social_Worker'` + occupation filter |

**Sample records:**
```
231284925 | Maryam Abdallah  | Social Worker, Clinical  | Nashville | TN
231284929 | Waleska Acevedo | Social Worker, Clinical | Nashville | TN
231284932 | Emmanuel Adebola| Social Worker, Clinical | Nashville | TN
231284933 | Kristin Adkins  | Social Worker, Clinical | Nashville | TN
231284935 | Deanna Aguiar   | Social Worker, Clinical | Nashville | TN
```

**Fit description template (Clinical Social Worker):**
> Clinical social workers handle sensitive patient therapy notes, mental health treatment plans, case management records, and HIPAA-protected documentation. As independent practitioners or small private-practice clinicians, they typically lack enterprise IT backup and are especially vulnerable to data breaches and hardware loss. One device loss could mean lost client records, HIPAA compliance violations, and career-ending liability exposure. Got Backup provides automatic cloud protection for their confidential clinical records at minimal cost.

**Also in this source (lower priority):**
- `Social Worker` (2,328) — similar HIPAA backup need
- `Case Manager/Care Coordinator` (76) — healthcare coordination records
- `Counselor, Mental Health` (70) — therapy notes, HIPAA
- `Counselor, Addiction` (55) — substance use disorder records, HIPAA

---

## New Source #2: `unified_agents|fl_dbpr` — FLORIDA REAL ESTATE

| Field | Value |
|-------|-------|
| Size | 344,228 records |
| Profession | Real Estate Agent (Florida DBPR licensing roster) |
| Location | FL (Jupiter, St. Augustine, Jacksonville, Navarre, Lilburn, etc.) |
| Email | Likely in people.emails or primary_email |
| Why valuable | FL = 3rd largest US housing market. High transaction volume = high device-loss exposure. Independent contractors, no employer IT backup. |
| Query | `source = 'unified_agents|fl_dbpr'` + first_name IS NOT NULL |

**Sample records:**
```
170276 | America    | ABAD          | Real Estate Agent | Jupiter        | FL
170762 | Aaron      | AARON-RIVERA  | Real Estate Agent | St. Augustine  | FL
170800 | Aaron      | AARON         | Real Estate Agent | Jacksonville  | FL
170888 | VICTORIA   | AARON         | Real Estate Agent | Navarre        | FL
170997 | ABAC       | ZACARIAS      | Real Estate Agent | Lilburn        | FL
```

**Fit description template (FL Real Estate Agent):**
> Real estate agents and brokers handle client contracts, listing agreements, transaction files, marketing materials, and sensitive client information that are critical to their livelihood. As independent contractors, they often lack employer IT backup for their business data. One device loss could mean lost contracts, missed commissions, and damaged client relationships. Got Backup provides automatic cloud protection for their real estate files and client data at minimal cost.

**Note:** Many FL real estate agents have ALL-CAPS names from official DBPR roster. First-name/null guards still apply.

---

## New Source #3: `atlanta_church_staff` — ATLANTA MINISTRY STAFF (SPECIFIC ROLES)

| Field | Value |
|-------|-------|
| Size | ~40 records with clean ministry-role occupations |
| Profession | Senior Pastor, Associate Pastor, Student Pastor, Children's Ministry Director, etc. |
| Location | Atlanta GA |
| Email | Unknown — check primary_email AND people.emails |
| Why better than generic church sources | Direct ministry roles, not generic "Staff". Higher specificity = higher conversion signal. |
| Filter | `occupation IN ('Senior Pastor','Pastor','Associate Pastor','Lead Pastor','Executive Pastor','Youth Pastor','Children And Families Pastor','Student Pastor')` |

**Sample records:**
```
231156995 | Thomas     | Sundermeier | Senior Pastor       | Atlanta | GA
231157016 | Shea       | Hartman    | Associate Pastor    | Atlanta | GA
231295081 | Caroline   | Moore      | Student Pastor      | Atlanta | GA
```

**Occupation variants in this source:**
- `Senior Pastor` — 1 record
- `Associate Pastor` — 1 record
- `Student Pastor` — 1 record
- `Children and Families Pastor` — 1 record
- `Children's Ministry Director` — 1 record
- `Youth Director` — 1 record
- `Music Director` — multiple
- `Minister of...` variants — multiple
- `Staff` — 13 records (LOW priority — too generic)

---

## Other Under-Utilized Sources (Worth Exploring)

### `npi_atlanta_suburb` — Atlanta Metro Healthcare
- Size: 10,456 records, 442 cities
- Already has NPs but also: **Physician Assistants**, **Chiropractors**, **Dietitians**
- High-value: PAs are independent practitioners with prescriptive authority records
- Query: `source = 'npi_atlanta_suburb'` + occupation ILIKE '%Physician Assistant%'

### `npi_individual_minneapolis` — Minneapolis Metro (Mixed)
- Size: 3,081 records
- Contains: PAs, NPs, some unusual titles like `Healthcare Professional`
- Note: `occupation` often ends with `(PA-C)` suffix — strip for clean display
- Also has: Personal Trainers, Nutrition Coaches (wellness small biz)

### `unified_agents|ny_socrata_roster` — NEW YORK REAL ESTATE
- Size: 132,628 records
- NY = highest US real estate transaction volume
- Query: same pattern as `fl_dbpr` — source = `'unified_agents|ny_socrata_roster'`

---

## Deployment Summary — Cycle #718

| # | Name | Profession | Location | Source | Status |
|---|------|------------|----------|--------|--------|
| 1 | Thomas Sundermeier | Senior Pastor | Atlanta, GA | atlanta_church_staff | NEW SOURCE |
| 2 | Shea Hartman | Associate Pastor | Atlanta, GA | atlanta_church_staff | NEW SOURCE |
| 3 | Caroline Moore | Student Pastor | Atlanta, GA | atlanta_church_staff | NEW SOURCE |
| 4 | Maryam Abdallah | Clinical Social Worker | Nashville, TN | npi_nashville_Social_Worker | NEW SOURCE |
| 5 | Waleska Acevedo | Clinical Social Worker | Nashville, TN | npi_nashville_Social_Worker | NEW SOURCE |
| 6 | Emmanuel Adebola | Clinical Social Worker | Nashville, TN | npi_nashville_Social_Worker | NEW SOURCE |
| 7 | Kristin Adkins | Clinical Social Worker | Nashville, TN | npi_nashville_Social_Worker | NEW SOURCE |
| 8 | Deanna Aguiar | Clinical Social Worker | Nashville, TN | npi_nashville_Social_Worker | NEW SOURCE |
| 9 | America ABAD | Real Estate Agent | Jupiter, FL | unified_agents\|fl_dbpr | NEW SOURCE |
| 10 | Aaron AARON-RIVERA | Real Estate Agent | St. Augustine, FL | unified_agents\|fl_dbpr | NEW SOURCE |

### Category Breakdown

| Category | Count |
|----------|-------|
| Clinical Social Worker | 5 |
| Associate Pastor | 1 |
| Real Estate Agent | 2 |
| Senior Pastor | 1 |
| Student Pastor | 1 |

### Source Breakdown

| Source | Count | Status |
|--------|-------|--------|
| atlanta_church_staff | 3 | NEW SOURCE |
| npi_nashville_Social_Worker | 5 | NEW SOURCE |
| unified_agents\|fl_dbpr | 2 | NEW SOURCE |

### Geographic Distribution

| State | Count |
|-------|-------|
| FL | 2 |
| GA | 3 |
| TN | 5 |

---

## Source Priority Order (Updated for Cycle #719+)

| Priority | Source | Profession | Geo | Notes |
|----------|--------|------------|-----|-------|
| 1 | npi_nashville_Social_Worker | Clinical Social Worker | TN | NEW — HIPAA, highest need |
| 2 | unified_agents\|fl_dbpr | Real Estate Agent | FL | NEW — 3rd largest market |
| 3 | atlanta_church_staff (specific roles) | Pastors | GA | NEW — direct ministry titles |
| 4 | npi_atlanta_suburb | Physician Assistant | GA | Underexplored — PAs |
| 5 | npi_nashville_Social_Worker | Counselor, Mental Health | TN | HIPAA, therapy notes |
| 6 | unified_agents\|ny_socrata_roster | Real Estate Agent | NY | NEW — highest volume market |
| 7 | npi_individual_minneapolis | PA-C / Healthcare | MN | Mixed — check for clean records |
| 8 | npi_fresno_metro | NPs/RNs | CA | Still has capacity |
| 9 | church_staff_nashville | Ministry Staff | TN | High email rate |
| 10 | plsas_staff_directory | Teachers | MN | Still has capacity |

**MAX_PER_SOURCE = 2** for diversity. **TARGET_COUNT = 10** fresh leads per cycle.
