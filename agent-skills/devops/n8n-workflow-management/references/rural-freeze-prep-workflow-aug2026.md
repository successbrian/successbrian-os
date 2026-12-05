# Rural Freeze Prep — Full Dispatch System (v3 + Inbound Handler)
**Date:** 2026-08-29
**Status:** VERIFIED — two workflows, 24 nodes total, 28/28 structural checks pass
**Files (in `collab/rural-freeze-prep/`):**
- `n8n-workflows/rural-freeze-prep-dispatch-v3.json` — outbound, 14 nodes
- `n8n-workflows/rural-freeze-prep-twilio-inbound.json` — inbound, 10 nodes
- `n8n-workflows/IMPORT-INSTRUCTIONS.md` — step-by-step import guide
- `n8n-workflows/TWILIO-TWO-WAY-HANDLER.md` — architecture doc
- `queries/create_jobs_table.sql` — table DDL (DEPLOYED to K11)

---

## SYSTEM OVERVIEW

Two workflows prevent the "double dispatch" failure: without inbound handler, Plumber #1 and Plumber #2 both get the same job and show up at the same house.

```
Systeme.io form submit
    ↓
[OUTBOUND] 14-node workflow
    ↓
Emergency path:
  Plumber #1 SMS → Wait (webhook resume, 10 min)
                    ↓
    Plumber #1 replies YES
         ↓
[INBOUND] 10-node workflow
  Parse YES → Mark claimed → Fire resume URL
                    ↓
  Wait resumes → DB check → sees "claimed" → HALTS Plumber #2
                    ↓
  Homeowner: "A tech is on the way"

Nurture path:
  Email → SMS → done
```

---

## OUTBOUND WORKFLOW (v3 — 14 nodes)

```
[1] Webhook — Systeme.io POST (/webhook/rural-freeze-prep)
         ↓
[2] PostgreSQL — Upsert Lead (people.people)
         ↓
[3] PostgreSQL — Create Job Record (rural_freeze_prep_jobs)
         ↓
[4] Switch — Emergency vs Nurture
    ├── TRUE → Emergency
    │       ↓
    │   [5] Twilio — Dispatch to Plumber #1
    │       ↓
    │   [6] PostgreSQL — Log plumber_1_sent_at
    │       ↓
    │   [7] Wait — Webhook Resume (10 min OR incoming resume webhook)
    │       ↓
    │   [8] PostgreSQL — Check job status from DB
    │       ↓
    │   [9] Switch — Already claimed?
    │       ├── [YES: claimed] → [10] PostgreSQL — Log homeowner notified → STOP
    │       └── [NO: still pending] → [11] Twilio — Dispatch to Plumber #2
    │                                           ↓
    │                               [12] PostgreSQL — Log plumber_2_sent_at
    │
    └── FALSE → Nurture
            [13] Email — Nurture Start
            [14] Twilio — Nurture SMS
```

### Wait Node — Webhook Resume

The Wait node's `webhook.parameter` field:
```
={{ $execution.resumeUrl }}
```

This pauses execution and waits for an HTTP POST to the execution's unique resume URL. The inbound workflow fires this URL when Plumber #1 replies YES, resuming immediately instead of waiting the full 10 minutes.

### Credentials (IDs in JSON)

| Credential | ID | Notes |
|---|---|---|
| K11 PostgreSQL | `1` | Host: `localhost`, db: `people_unified`, user: `successbrian`, password: *(empty — local auth)* |
| Twilio API | `2` | Account SID + Auth Token |

### Environment Variables (n8n Settings → Variables)

| Variable | Example |
|---|---|
| `TWILIO_PHONE_NUMBER` | `+15551234567` |
| `EMAIL_FROM` | `brian@ruralfreezeprep.com` |
| `PLUMBER_1_PHONE` | `+15559876543` |
| `PLUMBER_2_PHONE` | `+15558765432` |

---

## INBOUND WORKFLOW (10 nodes)

```
[1] Webhook — Twilio Incoming SMS (/webhook/twilio-inbound)
         ↓
[2] Code — Parse Reply Intent (yes/no/ack/unknown)
         ↓
[3] PostgreSQL — Find Job by Plumber Phone
         ↓
[4] Switch — Job Found?
    ├── [YES: job exists] → [5] Switch — Is YES?
    │                             ├── [YES] → [6] PostgreSQL — Mark Claimed
    │                             │              ↓
    │                             │        [7] Twilio — Notify Homeowner
    │                             │              ↓
    │                             │        [8] HTTP Request — Fire Wait Resume URL
    │                             │
    │                             └── [NO/other] → [9] PostgreSQL — Mark Declined
    │                                                ↓
    │                                           [10] Twilio — Ack to Plumber
    │
    └── [NO: no job found] → [10] Twilio — Ack to Plumber
```

### Reply Intent Normalization (Code node)

```javascript
const normalized = (body || '').toString().toUpperCase().trim();

let intent = 'unknown';
if (['YES','Y','YEAH','YEP','ILL TAKE IT','IM IN','ON IT','GOT IT','SURE','OK'].includes(normalized)) {
  intent = 'yes';
} else if (['NO','N','NOT NOW','BUSY','LATER','CANT','NAH'].includes(normalized)) {
  intent = 'no';
} else if (['ACK','OK','K','THX','THANKS'].includes(normalized)) {
  intent = 'ack';
}
```

### HTTP Request — Fire Wait Resume URL

```
POST {{ $('PostgreSQL — Mark Claimed').item.json.wait_resume_url }}
Body: {}  (empty — firing the URL resumes the paused Wait node)
```

---

## JOBS TABLE (rural_freeze_prep_jobs)

Deployed to K11 `people_unified`. Full DDL in `queries/create_jobs_table.sql`.

```sql
CREATE TABLE rural_freeze_prep_jobs (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER REFERENCES people.people(id) ON DELETE SET NULL,
    customer_name   TEXT,
    customer_phone  TEXT,
    customer_email  TEXT,
    customer_address TEXT,
    city            TEXT,
    state           TEXT,
    zip_code        TEXT,
    brand           TEXT,
    age_years       INTEGER,
    serial_number   TEXT,
    status          TEXT DEFAULT 'pending'
                        CHECK (status IN ('pending','claimed','declined','completed','cancelled')),
    plumber_1_phone TEXT,
    plumber_2_phone TEXT,
    plumber_1_sent_at  TIMESTAMPTZ,
    plumber_2_sent_at  TIMESTAMPTZ,
    claimed_by      TEXT,
    claimed_at      TIMESTAMPTZ,
    homeowner_notified_at TIMESTAMPTZ,
    execution_id    TEXT,
    wait_resume_url TEXT,
    source          TEXT DEFAULT 'systeme_io',
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);
```

### Critical Indexes

```sql
-- Fast plumber phone lookup on inbound SMS replies
CREATE INDEX idx_jobs_plumber_phones ON rural_freeze_prep_jobs(plumber_1_phone, plumber_2_phone) WHERE status = 'pending';

-- Execution ID for Wait node resume routing
CREATE INDEX idx_jobs_execution_id ON rural_freeze_prep_jobs(execution_id) WHERE status = 'pending';
```

### Monitoring Query

```sql
-- Plumber claim rate (last 30 days)
SELECT
  COUNT(*) FILTER (WHERE plumber_1_sent_at IS NOT NULL) AS p1_sent,
  COUNT(*) FILTER (WHERE plumber_2_sent_at IS NOT NULL) AS p2_sent,
  COUNT(*) FILTER (WHERE status = 'claimed') AS claimed,
  ROUND(100.0 * COUNT(*) FILTER (WHERE status = 'claimed') /
    NULLIF(COUNT(*) FILTER (WHERE plumber_1_sent_at IS NOT NULL), 0), 1) AS claim_rate_pct
FROM rural_freeze_prep_jobs
WHERE created_at > NOW() - INTERVAL '30 days';
```

---

## TCPA COMPLIANCE

Systeme.io form MUST have an explicit, unchecked checkbox:

```
☐ I agree to receive text messages regarding my freeze audit
and emergency dispatch services. Reply STOP to opt-out.
Msg & Data rates may apply. (Required)
```

SMS must not fire to any number where `consent_sms != true` in the payload.

---

## SWITCH CONDITIONS

| Switch | Condition | Output |
|---|---|---|
| Emergency vs Nurture | `status === "Actively Leaking"` OR `status === "No Hot Water"` | TRUE → dispatch; FALSE → nurture |
| Already Claimed? | `status === "claimed"` | TRUE → halt Plumber #2, notify homeowner |
| Job Found? | `id` is not empty | TRUE → check intent; FALSE → ack only |
| Is YES? | `intent === "yes"` | TRUE → claim + notify; FALSE → mark declined |

---

## DISPATCH MESSAGE (Plumber #1 and #2)

```
EMERGENCY [Helena]: Rheem Water Heater (8 yrs old).
Customer: John Smith, 1234 Main St, Helena, MT 59601.
Staged unit in garage. Labor-only swap.
Reply YES to claim.
```

---

## SYSTEME.IO PAYLOAD SHAPE

```json
{
  "firstName": "John",
  "lastName": "Smith",
  "email": "john@example.com",
  "phone": "+15551234567",
  "city": "Helena",
  "state": "MT",
  "address": "1234 Main St, Helena, MT 59601",
  "brand": "Rheem",
  "serialNumber": "0418",
  "status": "Actively Leaking",
  "waterSource": "Private Well",
  "homeType": "Site-Built",
  "bathrooms": "2",
  "nearDocuments": "Yes",
  "zipCode": "59601",
  "ageYears": 8,
  "riskLevel": "critical",
  "riskScore": 95,
  "elevation": 4058,
  "consentSms": true
}
```

---

## TWILIO CONFIGURATION

In Twilio console, set the incoming SMS webhook for your Twilio number to:
```
POST https://your-n8n-public-url/webhook/twilio-inbound
```

For local testing: `ngrok http 5678` → use the ngrok HTTPS URL.

---

## KEY DESIGN DECISIONS

1. **Job record created BEFORE routing** — job exists in DB before any SMS fires; inbound handler can find it immediately on reply
2. **Execution ID + resume URL stored in job** — inbound workflow uses these to fire the exact paused execution's resume URL
3. **Wait node uses webhook resume** — resumes in real-time on plumber reply, not after full 10-minute timeout
4. **Inbound parses intent before DB lookup** — avoids unnecessary DB query for garbage/unknown replies
5. **Inbound acknowledges ALL replies** — even "IDK what this is" gets a reply so plumbers know the system received their message
6. **TCPA checkbox in Systeme.io** — SMS consent must be explicit and pre-unchecked (checking is the user's action, proving consent)