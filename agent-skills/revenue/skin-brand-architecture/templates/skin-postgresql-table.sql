-- Skin PostgreSQL Table Template
-- Replace: skinname, SkinName, SkinName_30 with actual values
-- Run against: ecosystem_central database, blog_manager schema

CREATE TABLE IF NOT EXISTS blog_manager.skinname (
    id SERIAL PRIMARY KEY,
    member_id UUID DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(50),

    -- Membership
    membership_tier VARCHAR(50) DEFAULT 'SkinName_30',
    membership_status VARCHAR(50) DEFAULT 'active',
    stripe_customer_id VARCHAR(100),
    stripe_subscription_id VARCHAR(100),
    joined_at TIMESTAMPTZ DEFAULT NOW(),
    cancelled_at TIMESTAMPTZ,

    -- Traffic source tracking
    traffic_source VARCHAR(100),
    ght_member_id VARCHAR(100),
    traffic_purchased_at TIMESTAMPTZ,
    traffic_clicks_purchased INTEGER DEFAULT 0,
    traffic_clicks_delivered INTEGER DEFAULT 0,

    -- Funnel analytics
    funnel_page_views INTEGER DEFAULT 0,
    funnel_optins INTEGER DEFAULT 0,
    funnel_conversions INTEGER DEFAULT 0,

    -- Four income streams tracking
    gotbackup_customer_id VARCHAR(100),
    gotbackup_status VARCHAR(50) DEFAULT 'none',
    gotbackup_joined_at TIMESTAMPTZ,

    oliabo_customer_id VARCHAR(100),
    oliabo_status VARCHAR(50) DEFAULT 'none',
    oliabo_joined_at TIMESTAMPTZ,

    leval_customer_id VARCHAR(100),
    leval_status VARCHAR(50) DEFAULT 'none',
    leval_joined_at TIMESTAMPTZ,

    ght_downline_status VARCHAR(50) DEFAULT 'none',
    ght_downline_joined_at TIMESTAMPTZ,

    -- Recruiting metrics
    personally_referred_count INTEGER DEFAULT 0,
    matrix_position VARCHAR(100),
    matrix_members_count INTEGER DEFAULT 0,

    -- Community engagement
    zoom_sessions_attended INTEGER DEFAULT 0,
    last_zoom_attended TIMESTAMPTZ,
    webinars_attended INTEGER DEFAULT 0,
    last_webinar_attended TIMESTAMPTZ,

    -- Engagement scoring
    engagement_score INTEGER DEFAULT 0,
    last_activity_at TIMESTAMPTZ DEFAULT NOW(),

    -- UTM attribution
    utm_source VARCHAR(100),
    utm_medium VARCHAR(100),
    utm_campaign VARCHAR(100),
    utm_content VARCHAR(100),
    utm_term VARCHAR(100),

    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_skinname_email ON blog_manager.skinname(email);
CREATE INDEX IF NOT EXISTS idx_skinname_status ON blog_manager.skinname(membership_status);
CREATE INDEX IF NOT EXISTS idx_skinname_ght ON blog_manager.skinname(ght_member_id);
CREATE INDEX IF NOT EXISTS idx_skinname_joined ON blog_manager.skinname(joined_at);

-- Comment
COMMENT ON TABLE blog_manager.skinname IS 'SkinName skin members — $30/mo paid membership with 4 income streams, 2x weekly Zoom, crypto/forex webinars';