-- people_unified DATABASE — Complete Schema
-- Created June 12, 2026. One database, 14 tables.
-- Replaces 14 legacy databases, 80+ overlapping tables.

-- PEOPLE — identity + tool status
CREATE TABLE IF NOT EXISTS people.people (
    id              SERIAL PRIMARY KEY,
    first_name      TEXT,
    last_name       TEXT,
    status          TEXT CHECK (status IN ('suspect','prospect','customer','downline','upline','crossline','vendor','other')),
    source          TEXT,
    sources         TEXT[],
    city            TEXT,
    state           TEXT,
    country         TEXT DEFAULT 'US',
    birthdate       DATE,
    deceased        BOOLEAN DEFAULT FALSE,
    occupation      TEXT,
    smoker          BOOLEAN,
    diabetic        BOOLEAN,
    weightloss      BOOLEAN,
    pain            BOOLEAN,
    interests       TEXT[],
    primary_email   TEXT,
    whatsapp        TEXT,
    lead_score      SMALLINT CHECK (lead_score BETWEEN 0 AND 99),
    mlm_companies   TEXT[],
    msv_date        TIMESTAMP,
    msv_result      TEXT CHECK (msv_result IN ('found','not_found','error')),
    maigret_date    TIMESTAMP,
    maigret_result  TEXT CHECK (maigret_result IN ('found','not_found','error')),
    searxng_date    TIMESTAMP,
    searxng_result  TEXT CHECK (searxng_result IN ('found','not_found','error')),
    tags            TEXT[],
    extra_data      JSONB,
    created_date    TIMESTAMP DEFAULT NOW(),
    last_contact    TIMESTAMP
);

-- EMAILS — one per address, holehe-verified independently
CREATE TABLE IF NOT EXISTS people.emails (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    email           TEXT NOT NULL,
    email_type      TEXT,
    holehe_status   TEXT CHECK (holehe_status IN ('valid','invalid','error')),
    source          TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    UNIQUE(person_id, email)
);

-- PHONES
CREATE TABLE IF NOT EXISTS people.phones (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    phone           TEXT NOT NULL,
    phone_type      TEXT,
    last_tried      TIMESTAMP,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- ADDRESSES
CREATE TABLE IF NOT EXISTS people.addresses (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    street          TEXT,
    city            TEXT,
    state           TEXT,
    zip             TEXT,
    country         TEXT DEFAULT 'US',
    address_type    TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- URLS — websites, blogs, articles
CREATE TABLE IF NOT EXISTS people.urls (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    url             TEXT NOT NULL,
    url_type        TEXT,
    title           TEXT,
    source          TEXT,
    last_checked    TIMESTAMP,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- SOCIAL PROFILES — Instagram, Twitter, YouTube, etc.
CREATE TABLE IF NOT EXISTS people.social_profiles (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    platform        TEXT NOT NULL,
    profile_url     TEXT,
    handle          TEXT,
    username        TEXT,
    followers       INTEGER,
    following       INTEGER,
    bio             TEXT,
    last_scraped    TIMESTAMP,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- BIOS — biography, AI summary
CREATE TABLE IF NOT EXISTS people.bios (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    bio_text        TEXT NOT NULL,
    source          TEXT,
    summary         TEXT,
    confidence      SMALLINT,
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);

-- MLM AFFILIATIONS — company, dates, roles, ranks
CREATE TABLE IF NOT EXISTS people.mlm_affiliations (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    company         TEXT NOT NULL,
    role            TEXT,
    date_joined     DATE,
    date_left       DATE,
    is_current      BOOLEAN DEFAULT FALSE,
    rank            TEXT,
    source          TEXT,
    confidence      SMALLINT,
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);

-- SOCIAL CONNECTIONS — followers, following from Instagram/Twitter
CREATE TABLE IF NOT EXISTS people.social_connections (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    platform        TEXT NOT NULL,
    connection_name TEXT NOT NULL,
    connection_handle TEXT,
    connection_url  TEXT,
    relation_type   TEXT,
    source          TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- PERSONAL CONNECTIONS — relatives, survivors, acquaintances
CREATE TABLE IF NOT EXISTS people.personal_connections (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    connected_name  TEXT NOT NULL,
    connected_person_id INTEGER REFERENCES people.people(id),
    source          TEXT,
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- PIPELINES — status per opportunity (Oliabo, Le-Vel, etc.)
CREATE TABLE IF NOT EXISTS people.pipelines (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    pipeline        TEXT NOT NULL,
    status          TEXT NOT NULL CHECK (status IN (
                        'suspect','prospect','customer','downline','upline','crossline',
                        'closed_won','closed_lost','dormant','never_approached'
                    )),
    date_entered    DATE,
    date_exited     DATE,
    entry_method    TEXT,
    exited_reason   TEXT,
    lead_score      SMALLINT,
    city            TEXT,
    state           TEXT,
    country         TEXT DEFAULT 'US',
    email_id        INTEGER REFERENCES people.emails(id),
    phone_id        INTEGER REFERENCES people.phones(id),
    preferred_contact TEXT,
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW()
);

-- CONVERSATIONS — every interaction across all channels
CREATE TABLE IF NOT EXISTS people.conversations (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    channel         TEXT NOT NULL,
    direction       TEXT NOT NULL,
    subject         TEXT,
    body            TEXT,
    summary         TEXT,
    sentiment       TEXT,
    conversation_date TIMESTAMP,
    duration_minutes INTEGER,
    follow_up_needed BOOLEAN DEFAULT FALSE,
    follow_up_date  TIMESTAMP,
    metadata        JSONB,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- TASKS — work items for agents
CREATE TABLE IF NOT EXISTS people.tasks (
    id              SERIAL PRIMARY KEY,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    task_type       TEXT NOT NULL,
    event_date      TEXT,
    due_date        TIMESTAMP,
    status          TEXT DEFAULT 'pending',
    priority        SMALLINT DEFAULT 5,
    assigned_to     TEXT,
    notes           TEXT,
    created_at      TIMESTAMP DEFAULT NOW(),
    completed_at    TIMESTAMP
);

-- EMAIL TRACKING — every send, open, bounce, reply
CREATE TABLE IF NOT EXISTS people.email_tracking (
    id              SERIAL PRIMARY KEY,
    email_id        INTEGER NOT NULL REFERENCES people.emails(id) ON DELETE CASCADE,
    person_id       INTEGER NOT NULL REFERENCES people.people(id) ON DELETE CASCADE,
    event_type      TEXT NOT NULL,
    event_date      TEXT,
    source          TEXT,
    ip_address      TEXT,
    user_agent      TEXT,
    metadata        JSONB,
    created_at      TIMESTAMP DEFAULT NOW()
);

-- INDEXES
CREATE INDEX IF NOT EXISTS idx_people_name ON people.people(last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_people_city ON people.people(city);
CREATE INDEX IF NOT EXISTS idx_people_state ON people.people(state);
CREATE INDEX IF NOT EXISTS idx_people_status ON people.people(status);
CREATE INDEX IF NOT EXISTS idx_people_msv ON people.people(msv_date) WHERE msv_date IS NULL;
CREATE INDEX IF NOT EXISTS idx_people_extra ON people.people USING GIN(extra_data jsonb_path_ops);
CREATE INDEX IF NOT EXISTS idx_people_tags ON people.people USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_emails_person ON people.emails(person_id);
CREATE INDEX IF NOT EXISTS idx_emails_holehe ON people.emails(holehe_status) WHERE holehe_status IS NULL;
CREATE INDEX IF NOT EXISTS idx_phones_person ON people.phones(person_id);
CREATE INDEX IF NOT EXISTS idx_addresses_person ON people.addresses(person_id);
CREATE INDEX IF NOT EXISTS idx_urls_person ON people.urls(person_id);
CREATE INDEX IF NOT EXISTS idx_social_person ON people.social_profiles(person_id);
CREATE INDEX IF NOT EXISTS idx_bios_person ON people.bios(person_id);
CREATE INDEX IF NOT EXISTS idx_mlm_person ON people.mlm_affiliations(person_id);
CREATE INDEX IF NOT EXISTS idx_mlm_company ON people.mlm_affiliations(company);
CREATE INDEX IF NOT EXISTS idx_sc_person ON people.social_connections(person_id);
CREATE INDEX IF NOT EXISTS idx_pc_person ON people.personal_connections(person_id);
CREATE INDEX IF NOT EXISTS idx_pc_connected ON people.personal_connections(connected_person_id);
CREATE INDEX IF NOT EXISTS idx_pipe_person ON people.pipelines(person_id);
CREATE INDEX IF NOT EXISTS idx_pipe_name ON people.pipelines(pipeline);
CREATE INDEX IF NOT EXISTS idx_pipe_status ON people.pipelines(status);
CREATE INDEX IF NOT EXISTS idx_pipe_active ON people.pipelines(pipeline, status) WHERE status NOT IN ('closed_won','closed_lost','dormant');
CREATE INDEX IF NOT EXISTS idx_conv_person ON people.conversations(person_id);
CREATE INDEX IF NOT EXISTS idx_conv_channel ON people.conversations(channel);
CREATE INDEX IF NOT EXISTS idx_conv_followup ON people.conversations(follow_up_needed) WHERE follow_up_needed = TRUE;
CREATE INDEX IF NOT EXISTS idx_tasks_person ON people.tasks(person_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON people.tasks(status) WHERE status = 'pending';
CREATE INDEX IF NOT EXISTS idx_et_email ON people.email_tracking(email_id);
CREATE INDEX IF NOT EXISTS idx_et_person ON people.email_tracking(person_id);
CREATE INDEX IF NOT EXISTS idx_et_type ON people.email_tracking(event_type);
