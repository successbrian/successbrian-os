-- CFCRM Trial Engine Tables (Created Aug 23, 2026)
-- Shared by TrafficStreemz and CryptoStreemz for 90-day ContactFlowCRM trials

-- Core accounts table
CREATE TABLE IF NOT EXISTS cfcrm_accounts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    system TEXT NOT NULL CHECK (system IN ('trafficstreemz', 'cryptostreemz')),
    email TEXT NOT NULL,
    plan TEXT DEFAULT 'trial_90_day',
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'suspended', 'cancelled', 'converted')),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(user_id, system)
);

-- Trial state machine
CREATE TABLE IF NOT EXISTS cfcrm_trials (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    trial_status TEXT DEFAULT 'active' CHECK (trial_status IN ('active', 'expired', 'converted', 'cancelled')),
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ends_at TIMESTAMPTZ NOT NULL,
    converted_at TIMESTAMPTZ,
    conversion_tier TEXT,
    prerequisites_met BOOLEAN DEFAULT FALSE,
    prerequisite_details JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Lead capture pages
CREATE TABLE IF NOT EXISTS cfcrm_lead_pages (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    funnel_template TEXT DEFAULT 'trafficstreemz_3stream',
    utm_params JSONB DEFAULT '{}',
    subdomain TEXT,
    custom_domain TEXT,
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'paused', 'archived')),
    leads_captured INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Video summarization pipeline
CREATE TABLE IF NOT EXISTS cfcrm_video_summaries (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    video_url TEXT NOT NULL,
    video_title TEXT,
    video_duration_seconds INTEGER,
    status TEXT DEFAULT 'queued' CHECK (status IN ('queued', 'processing', 'completed', 'failed', 'archived')),
    report_markdown TEXT,
    report_tokens INTEGER,
    error_message TEXT,
    queued_at TIMESTAMPTZ DEFAULT NOW(),
    processing_started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    monthly_quota_used INTEGER DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Pipeline stages per user
CREATE TABLE IF NOT EXISTS cfcrm_pipelines (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    contact_id INTEGER,
    external_contact_id TEXT,
    contact_name TEXT NOT NULL,
    contact_email TEXT,
    contact_phone TEXT,
    stage TEXT DEFAULT 'new' CHECK (stage IN ('new', 'contacted', 'presented', 'followup', 'closed_won', 'closed_lost', 'nurture')),
    tags TEXT[] DEFAULT '{}',
    owner_agent TEXT DEFAULT 'contactflowcrm',
    source_system TEXT,
    source_campaign TEXT,
    last_activity_at TIMESTAMPTZ,
    next_action_at TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Downline/duplication tracking
CREATE TABLE IF NOT EXISTS cfcrm_team_tracking (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    downline_user_id INTEGER,
    relationship TEXT DEFAULT 'personal' CHECK (relationship IN ('personal', 'spillover', 'upline')),
    level INTEGER DEFAULT 1,
    metrics_json JSONB DEFAULT '{}',
    status TEXT DEFAULT 'active' CHECK (status IN ('active', 'inactive', 'compressed')),
    joined_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Compliance reports
CREATE TABLE IF NOT EXISTS cfcrm_compliance (
    id SERIAL PRIMARY KEY,
    account_id INTEGER NOT NULL REFERENCES cfcrm_accounts(id) ON DELETE CASCADE,
    report_type TEXT NOT NULL CHECK (report_type IN ('income_claims', 'testimonials', 'recruiting', 'advertising', 'data_privacy', 'full_audit')),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'in_review', 'passed', 'failed', 'waived')),
    findings_json JSONB DEFAULT '{}',
    severity TEXT DEFAULT 'info' CHECK (severity IN ('info', 'warning', 'critical', 'blocker')),
    reviewer_agent TEXT,
    reviewed_at TIMESTAMPTZ,
    generated_at TIMESTAMPTZ DEFAULT NOW(),
    next_review_at TIMESTAMPTZ
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_cfcrm_accounts_user_system ON cfcrm_accounts(user_id, system);
CREATE INDEX IF NOT EXISTS idx_cfcrm_trials_account_status ON cfcrm_trials(account_id, trial_status);
CREATE INDEX IF NOT EXISTS idx_cfcrm_trials_ends_at ON cfcrm_trials(ends_at) WHERE trial_status = 'active';
CREATE INDEX IF NOT EXISTS idx_cfcrm_lead_pages_account ON cfcrm_lead_pages(account_id);
CREATE INDEX IF NOT EXISTS idx_cfcrm_video_summaries_account_status ON cfcrm_video_summaries(account_id, status);
CREATE INDEX IF NOT EXISTS idx_cfcrm_pipelines_account_stage ON cfcrm_pipelines(account_id, stage);
CREATE INDEX IF NOT EXISTS idx_cfcrm_pipelines_contact ON cfcrm_pipelines(contact_id);
CREATE INDEX IF NOT EXISTS idx_cfcrm_team_tracking_account ON cfcrm_team_tracking(account_id);
CREATE INDEX IF NOT EXISTS idx_cfcrm_compliance_account_type ON cfcrm_compliance(account_id, report_type);

-- Grants
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_accounts TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_trials TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_lead_pages TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_video_summaries TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_pipelines TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_team_tracking TO successbrian;
GRANT SELECT, INSERT, UPDATE, DELETE ON cfcrm_compliance TO successbrian;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO successbrian;