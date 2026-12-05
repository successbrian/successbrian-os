# Regional WH Pre-Order + Install Margin Model
**Updated:** 2026-08-29
**Status:** ACTIVE BUILD — Systeme.io + n8n + Node Zero

## The Model (Aug 29, 2026)

Brian's funnel model for MT/ID/WY regional content sites is NOT plumber dispatch. Revenue is TWO-sided:

1. **WH Pre-Order Commission** — Homeowner pre-orders water heater BEFORE failure, ships to garage. Brian earns commission on the unit sale via SupplyHouse.com affiliate.
2. **Installation Margin** — Brian closes the plumbing install job with a local plumber. Plumber shows up with pre-ordered unit already staged. Brian takes margin on the labor.

**No emergency routing. No scoring. No dispatch.** Survey = lead generation + trust building only.

---

## Revenue Math

| Source | Per Unit | At 50/month |
|---|---|---|
| SupplyHouse affiliate (3-5% on $2k avg) | $60-100 | $3,000-5,000 |
| Hearth/Acorn financing bounty | $100-250 | $5,000-12,500 |
| Plumber dispatch fee | $150 | $7,500 |
| **Base Total** | **$310-500** | **$15,500-25,000/mo** |
| **NorthWestern Energy SPIF (MT HPWH jobs)** | **+$500/job** | **+$25,000/mo** |
| **Grand Total w/ SPIF** | **$810-1,000** | **$40,500-50,000/mo** |

---

## Distributor: SupplyHouse.com + Hearth/Acorn

**DO NOT use Bradford White** — wholesale-only, blocks direct-to-consumer.

**WINNER: SupplyHouse.com** — affiliate program, dropships directly to residential garage addresses, carries Rheem/Navien/Takagi. One relationship = access to all brands.

**Financing:** Hearth or Acorn Finance — aggregate multiple lenders, pay $100-500 flat bounty per funded loan, handle all compliance. 70-80% approval rate for homeowners with equity. Embed as external link, NOT native form on page.

---

## Geographic Focus

I-15 and I-90 corridor — 3 zones:

| Zone | Highway | Cities |
|---|---|---|
| MT Hi-Line | I-90 | Missoula, Helena, Bozeman, Billings |
| Central Idaho | I-15 | Idaho Falls, Pocatello, Twin Falls |
| NW Wyoming | I-90 | Cody, Casper |

Key traits: 62% pre-2000 housing, 65-85 mi to Home Depot, -20°F winters, well water dominant.

---

## Code Compliance (Critical for Survey)

### High-Altitude BTU Derating
Formula: **4% BTU loss per 1,000 ft above 2,000 ft** (National Fuel Gas Code / NFPA 54).
- Bozeman (4,820 ft): 11.3% derating on standard sea-level unit
- Jackson (6,300 ft): 17.2% derating
- Helena (4,058 ft): 8.2% derating

Gas units MUST be derated (swap orifices) at altitude. n8n dispatch must flag high-altitude gas units so plumber brings derating kit.

### First Hour Rating (FHR)
UPC Table 501.1 requires minimum FHR based on bathrooms/bedrooms. Survey MUST ask bathroom count — staging wrong FHR unit violates code and exposes plumber to inspection liability.

### Mobile/Manufactured Home Filter (HUD 24 CFR Part 3280)
**CRITICAL:** Standard residential water heaters CANNOT be installed in mobile/manufactured homes. Survey MUST ask home type. If mobile home → filter out standard atmospheric gas tanks from staging options.

### Permits
All three states require permits even for like-for-like tank swap when using a contractor. Pricing page must include permit fee disclaimer to justify labor rate.

---

## Survey Questions (8-Q — Code-Compliant)

1. Water Heater Brand? (dropdown)
2. Serial Number? (text → n8n decoder)
3. Primary Water Source? (City / Private Well — well = sediment risk flag)
4. **Home Type?** (Site-Built / Mobile Home / Modular — **HUD filter, CRITICAL**)
5. **How many bathrooms?** (1 / 1.5 / 2 / 2.5 / 3+ — **FHR compliance**)
6. Is your tank near stored family records/photos? (Got Backup flag)
7. ZIP Code + Mobile Phone
8. Did your tank fail recently? (Immediate dispatch trigger)

---

## Serial Number Age Decoder (n8n Code Node)

Brand-by-brand Regex logic:
- **Rheem/Ruud:** MMYY format (e.g., "0418" = April 2018)
- **AO Smith/State:** YYWW format (e.g., "1812" = 2018, week 12) OR letter cycle (A=2024)
- **Bradford White:** Letter cycle (A=2024, 20-year repeating)
- **Navien:** MMYY or YYWW date code

Output: mfg_year, age_years, risk_level (low/moderate/high/critical), risk_score, recommendation, critical_message.

File: `collab/rural-freeze-prep/n8n-serial-decoder.js`

---

## BTU Calculator (Systeme.io Embed)

Single-file HTML/JS, mobile-optimized. Inputs: city dropdown + WH type + BTU rating. Output: actual derated output, risk level, recommendation, CTA to survey.

City elevation lookup for all MT/ID/WY corridor towns.

File: `collab/rural-freeze-prep/btu-calculator.html`

---

## Plumber Acquisition Script (Supercharged)

**Zero-Risk Script:**
> "I have an emergency customer for you. You take the job, send me $150. If you don't close, you owe nothing."

**NorthWestern Energy SPIF Bump (MT plumbers):**
> "Not only do I hand you a labor job with the tank already staged in the garage — I also push high-efficiency heat pump water heaters. NorthWestern Energy pays a $500 SPIF check directly to the installer for every qualifying HPWH unit. On top of your labor fee, you get a $500 rebate check from the utility. It's a $650+ job before you've even left the driveway."

**Objection stack:**
- "I'm too busy" → You're not too busy for a guaranteed $650+ job
- "I don't know you" → Customer has the unit staged. You just do the swap.
- "My truck isn't stocked" → The unit is already at the house in their garage.
- "I don't want another middleman" → I deliver you a paid job + utility rebate check.

---

## Cross-Sell Sequence

| Day | Action | Product | Angle |
|---|---|---|---|
| Day 0 | Thank-you + Freeze Guide | Lead magnet | Value first |
| Day 2 | Got Backup pitch | Got Backup $9.97/mo | "50 gallons of rusty water destroying your family legacy" |
| Day 5 | Oliabo Prima pitch | Oliabo Prima | "Grid-down winter resilience / cellular energy" |
| Day 7 | Pre-Order Reminder | SupplyHouse staging | "Lock in 2026 pricing before winter" |
| Ongoing | Emergency footer | Plumber dispatch | "Reply EMERGENCY for immediate local dispatch" |

---

## Content Pillars (Voice: Self-Reliance, Family, Local Community)

**Do NOT use:** political branding, MyPillow-style, MAGA references, direct religious language.

**DO use:** self-reliance, family protection, local community, common-sense preparedness, ranching/farm values.

**Regional psychographic:**
- MT Hi-Line: 58-60% Trump, lower church attendance, secular rural
- Idaho Falls/Pocatello: 65-70% Trump, **30-40% LDS/Mormon** — family messaging + church referral network
- Wyoming Cody/Casper: 70-75% Trump, lowest US church attendance, ranching culture

---

## Phase 1 Content (30 Ideas)

See `collab/rural-freeze-prep/RURAL-STAGING-STRATEGY.md` — full list with distribution sequence.

Phase 1 (Weeks 1-4): Utility/infrastructure (#20-24) + travel prep (#1) + pricing (#29)
Phase 2 (Weeks 5-8): Restaurant guides (#10-14) + sports (#15-19)
Phase 3 (Weeks 9-12): Deep dives (#6-9, #25-30)

---

## Pilot: Lewis & Clark County, MT

Week 1: Build BTU Calculator on Systeme.io + n8n webhook
Week 2: SQL extract 1,000 FEC donors in Lewis & Clark County
Week 3: SMS/email blast — plain text, direct
Week 4: Measure conversion, refine pitch

**SQL:** `collab/rural-freeze-prep/queries/lc_county_outreach.sql`

---

## Key Files

| File | Purpose |
|---|---|
| `collab/rural-freeze-prep/RURAL-STAGING-STRATEGY.md` | Full strategy doc |
| `collab/rural-freeze-prep/btu-calculator.html` | BTU derating calculator (Systeme.io embed) |
| `collab/rural-freeze-prep/n8n-serial-decoder.js` | Serial number age decoder (n8n Code node) |
| `collab/rural-freeze-prep/queries/lc_county_outreach.sql` | Lewis & Clark County extraction query |
| `collab/rural-freeze-prep/n8n-workflows/ruralfreezeprep-dispatch-v1.json` | n8n workflow (needs rebuild for staging model) |
