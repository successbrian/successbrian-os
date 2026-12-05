# Twilio Two-Way Webhook Patterns — Rural Freeze Prep
**Date:** 2026-08-29
**Source:** rural-freeze-prep-dispatch-v3.json + rural-freeze-prep-twilio-inbound.json

---

## Pattern: Two-Way Twilio Webhook (Collision Prevention)

### The Problem

Naive dispatch workflows fire SMS to Plumber #1, wait 10 minutes, fire SMS to Plumber #2. If Plumber #1 is available and responds YES, the workflow has no way to know — so Plumber #2 may also respond and both show up at the same house.

### The Architecture

```
[Systeme.io Form Submit]
  → POST /webhook/rural-freeze-prep
  → n8n OUTBOUND WORKFLOW
      ├── Insert rural_freeze_prep_jobs (status='pending')
      ├── SMS to Plumber #1 (Twilio)
      ├── Wait 10 min
      └── PostgreSQL IF: SELECT status FROM rural_freeze_prep_jobs WHERE id=$job_id
          ├── IF 'pending' → SMS to Plumber #2
          └── IF 'claimed' → SMS homeowner: "A tech is on the way"

[Twilio SMS Reply from Plumber #1]
  → POST /webhook/twilio-inbound-reply
  → n8n INBOUND WORKFLOW
      ├── Parse 'From' phone number
      ├── Find pending job WHERE plumber_1_phone = $from
      ├── UPDATE rural_freeze_prep_jobs SET status='claimed', plumber_claimed_at=NOW()
      └── (Optionally) Twilio POST to suppress second SMS
```

### Job Tracking Table

```sql
CREATE TABLE rural_freeze_prep_jobs (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER REFERENCES people.people(id),
    customer_name   TEXT, customer_phone TEXT, customer_email TEXT,
    city            TEXT, state        TEXT, zip_code    TEXT,
    brand           TEXT, btu_rating  INTEGER, age_years  NUMERIC,
    status          TEXT DEFAULT 'pending',
    plumber_1_id   INTEGER, plumber_1_name  TEXT,
    plumber_1_phone TEXT,
    plumber_2_id   INTEGER, plumber_2_name  TEXT,
    plumber_2_phone TEXT,
    plumber_claimed_id   INTEGER,
    plumber_claimed_at   TIMESTAMPTZ,
    notes           TEXT,
    consent_sms     BOOLEAN DEFAULT FALSE,  -- TCPA REQUIRED
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT chk_status CHECK (status IN ('pending','claimed','dispatched','completed','cancelled'))
);

CREATE INDEX idx_rfp_status ON rural_freeze_prep_jobs(status);
CREATE INDEX idx_rfp_plumber1 ON rural_freeze_prep_jobs(plumber_1_phone);
CREATE INDEX idx_rfp_plumber2 ON rural_freeze_prep_jobs(plumber_2_phone);
CREATE INDEX idx_rfp_created ON rural_freeze_prep_jobs(created_at DESC);
```

### TCPA Consent Field (MANDATORY)

Every webhook POST from Systeme.io **must** include a `consent_sms` boolean. The form builder must have an UNCHECKED checkbox:

> "I agree to receive text messages regarding my water heater inspection and emergency dispatch services. Reply STOP to opt-out. Msg & Data rates may apply."

- The checkbox must be **unchecked by default** — implicit consent does NOT exist under TCPA or Montana law.
- The n8n outbound workflow **MUST** check `consent_sms = TRUE` before firing any SMS node.
- If `consent_sms = FALSE`, fall back to email nurture sequence only.

### Plumber Reply Keywords

Inbound workflow matches on `Body` after normalize: uppercase, trimmed:

| Keyword | Action |
|---|---|
| YES, YEP, YA, OOH, ON MY WAY, I'LL TAKE IT, ACCEPT | `status = 'claimed'` |
| NO, NOPE, NAH, PASS, NOT AVAILABLE | `status = 'declined'` |

Non-matching replies are logged to `notes` as-is without changing status.

### Env Vars to Set in n8n Credentials

| Variable | Purpose |
|---|---|
| `TWILIO_PHONE_NUMBER` | Outbound SMS caller ID |
| `PLUMBER_1_PHONE` | Primary plumber (Helena area) |
| `PLUMBER_2_PHONE` | Fallback plumber |

---

## Pattern: Serial Number Decoder — Brand Coverage

### Big 3 (Always Decode)

| Brand | Format | Example |
|---|---|---|
| Rheem | `M<YY><WW><plant><serial>` | M1241823456 |
| AO Smith / State / Reliance | `<YY><WW><plant><serial>` | 12418234 |
| Bradford White | `B<YY><WW><plant><serial>` | B2418234 |

State, Reliance, US Craftmaster, Whirlpool = all manufactured by AO Smith — same decoding logic.
Kenmore = mix of State and Rheem depending on year.

### Photo Fallback (Unknown Brands)

```
IF brand = 'Unknown' OR brand = 'Not Listed' OR brand = "I'm Not Sure"
  → Email: "Please text a photo of your water heater's rating plate to [number]"
  → serial_number = 'photo_pending'
  → priority = 'manual_review'
  → Alert Brian via Telegram
```
Photo-submitting leads are 10/10 high-intent — they crawled into the basement to photograph the plate.

### Elevation Derating (Always Calculate for MT/ID/WY)

```python
btu_multiplier = 1 - (0.03 * (elevation_ft / 1000))
# 6,000 ft → 1 - 0.18 = 0.82 (requires 82% of rated BTU)
# Any unit ordered for MT/ID/WY without this = wrong unit
```

---

## Workflow Files (Aug 29 Build)

- `rural-freeze-prep-dispatch-v3.json` — outbound 14-node, 18 checks passing
- `rural-freeze-prep-twilio-inbound.json` — inbound 10-node, 11 checks passing
- `create_jobs_table.sql` — live on K11 people_unified
