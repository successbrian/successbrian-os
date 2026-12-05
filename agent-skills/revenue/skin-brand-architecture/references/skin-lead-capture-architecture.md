# Skin Lead Capture Architecture
## Unified Lead Storage for TrafficStreemz & CryptoStreemz

### Overview
This document describes the lead capture system built for TrafficStreemz and CryptoStreemz skins during the Sep 7, 2026 session.

### Core Design Decision
**Use unified lead storage scheme:**
- Master table: `people_unified.people` (external DB, managed by unified people pipeline)
- Junction tables: `public.trafficstreemz` and `public.cryptostreemz` (skin-specific data + person_id reference)

This avoids data duplication, enables cross-skin analytics, and scales to future skins.

### Table Structures

#### Master Contact Table (people_unified database)
```sql
-- External table, managed by unified people pipeline
people_unified.people (
  id BIGINT PRIMARY KEY,
  first_name VARCHAR(100),
  last_name VARCHAR(100),
  primary_email VARCHAR(255) UNIQUE,
  phone VARCHAR(50),
  source VARCHAR(100),
  -- ... other enrichment fields (deceased, birthdate, occupation, etc.)
)
```

#### Skin-Specific Tables (ecosystem_central database)
```sql
-- TrafficStreemz leads
public.trafficstreemz (
  id SERIAL PRIMARY KEY,
  email VARCHAR(255) NOT NULL,
  person_id BIGINT,  -- Loose reference to people_unified.people.id
  ght_status VARCHAR(20) DEFAULT 'pending',
  gotbackup_status VARCHAR(20) DEFAULT 'pending',
  oliabo_status VARCHAR(20) DEFAULT 'pending',
  systemeio_status VARCHAR(20) DEFAULT 'pending',
  contactflow_status VARCHAR(20) DEFAULT 'pending',
  pool_filter_tags TEXT[],  -- Source tracking (e.g., '{facebook_ad}')
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE(email)
);

-- CryptoStreemz leads (identical structure)
public.cryptostreemz (
  LIKE public.trafficstreemz INCLUDING ALL
);
```

### Lead Capture Flow
1. **POST** to `/capture/<skin>` (trafficstreemz or cryptostreemz)
2. **Extract**: name, email, phone, source, utm_* parameters
3. **Lookup**: Query `people_unified.people` by email to get `person_id`
4. **Insert**: Into appropriate skin table with:
   - Email, person_id (if found, else NULL)
   - Status defaults: all set to 'pending'
   - pool_filter_tags: ARRAY[source]
   - created_at: now()
5. **Return**: `{ok: true, lead_id: <id>, skin: <skin>}` or error

### Implementation Details
- **Handler**: `/home/successbrian/scripts/skin_lead_capture.py`
- **Port**: 8096
- **Endpoints**:
  - `POST http://localhost:8096/capture/trafficstreemz`
  - `POST http://localhost:8096/capture/cryptostreemz`
- **Person ID lookup**: Direct psql query to people_unified database (bypasses problematic foreign table)
- **Validation**: Basic email format check (@ and .), required email field
- **CORS**: Enabled for cross-origin form submissions
- **UTM Support**: utm_source, utm_medium, utm_campaign, utm_content, utm_term

### Test Results (Session Verification)
- TrafficStreemz leads captured: 3
  - test_ts@example.com (source: facebook_ad)
  - new_ts@example.com (source: facebook_ad + UTM)
  - 0001@centrum.cz (source: organic, person_id=231363870)
- CryptoStreemz leads captured: 1
  - new_cs@example.com (source: safelist)

### Future Extensibility
- Add new skin: Duplicate capture handler logic, create new table (e.g., `public.aegeanvedafloat`)
- WhatsApp collection: Planned for nurture sequence opt-in (not initial capture)
- Additional fields: Can be added to skin tables as needed (e.g., whatsapp_opt_in BOOLEAN)

### Key Benefits
1. **Zero duplication**: Contact details stored once in people_unified
2. **Skin-specific tracking**: Each skin maintains its own status fields
3. **Source attribution**: UTM and source tracked per lead
4. **Person linkage**: When available, connects to enriched person data
5. **Fallback**: Works even when person_id is NULL (new leads not yet enriched)
6. **Scalable**: Adding new skins requires only table creation and handler update

### Related Tables
- `public.competitor_leads`: Legacy table from generic lead_capture_handler.py (port 8095)
- `people_unified.people`: Master contact table (external)
- `public.skin_lead_participations`: *Not used* - decided against junction table approach in favor of skin-specific tables with person_id reference