-- Intel Discovery Pipeline Schema
-- Run this to create all 8 tables

-- 1. Knowledge Sources Registry
CREATE TABLE IF NOT EXISTS intel_sources (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    source_type VARCHAR(50) NOT NULL,
    url VARCHAR(1000),
    config JSONB DEFAULT '{}',
    credibility_score INT DEFAULT 50,
    tags TEXT[],
    entity_id BIGINT,
    enabled BOOLEAN DEFAULT true,
    last_fetched_at TIMESTAMPTZ,
    last_error TEXT,
    fetch_interval_minutes INT DEFAULT 60,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 2. Entities (Players in AI World)
CREATE TABLE IF NOT EXISTS intel_entities (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    entity_type VARCHAR(50),
    aliases TEXT[],
    primary_url VARCHAR(1000),
    social_handles JSONB,
    influence_score INT DEFAULT 0,
    tags TEXT[],
    description TEXT,
    parent_entity_id BIGINT REFERENCES intel_entities(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Entity Relationships
CREATE TABLE IF NOT EXISTS intel_entity_relations (
    id BIGSERIAL PRIMARY KEY,
    source_entity_id BIGINT REFERENCES intel_entities(id),
    target_entity_id BIGINT REFERENCES intel_entities(id),
    relation_type VARCHAR(50),
    strength INT DEFAULT 50,
    evidence_urls TEXT[],
    notes TEXT,
    discovered_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Captured Intel Items
CREATE TABLE IF NOT EXISTS intel_items (
    id BIGSERIAL PRIMARY KEY,
    source_id BIGINT REFERENCES intel_sources(id),
    entity_id BIGINT REFERENCES intel_entities(id),
    url VARCHAR(1000) NOT NULL,
    url_hash VARCHAR(64) UNIQUE NOT NULL,
    title TEXT,
    content TEXT,
    summary TEXT,
    published_at TIMESTAMPTZ,
    fetched_at TIMESTAMPTZ DEFAULT NOW(),
    category VARCHAR(50),
    tags TEXT[],
    relevance_score INT DEFAULT 0,
    novelty_score INT DEFAULT 0,
    actionability_score INT DEFAULT 0,
    cost_impact_score INT DEFAULT 0,
    performance_impact_score INT DEFAULT 0,
    view_count BIGINT,
    like_count BIGINT,
    share_count BIGINT,
    comment_count BIGINT,
    processed BOOLEAN DEFAULT false,
    processed_at TIMESTAMPTZ,
    embeddings_json JSONB,
    raw_json JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_intel_items_fetched ON intel_items(fetched_at DESC);
CREATE INDEX IF NOT EXISTS idx_intel_items_category ON intel_items(category);
CREATE INDEX IF NOT EXISTS idx_intel_items_scores ON intel_items(relevance_score, novelty_score, actionability_score);
CREATE INDEX IF NOT EXISTS idx_intel_items_entity ON intel_items(entity_id);

-- 5. Search Phrases That Led to Discovery
CREATE TABLE IF NOT EXISTS intel_search_phrases (
    id BIGSERIAL PRIMARY KEY,
    phrase TEXT NOT NULL,
    source_id BIGINT REFERENCES intel_sources(id),
    items_found INT DEFAULT 0,
    high_value_items INT DEFAULT 0,
    last_used_at TIMESTAMPTZ DEFAULT NOW(),
    success_rate NUMERIC(5,2),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 6. Daily Knowledge Evaluation
CREATE TABLE IF NOT EXISTS intel_daily_evaluation (
    id BIGSERIAL PRIMARY KEY,
    eval_date DATE UNIQUE NOT NULL,
    items_captured INT DEFAULT 0,
    items_high_relevance INT DEFAULT 0,
    items_actionable INT DEFAULT 0,
    items_cost_saving INT DEFAULT 0,
    items_perf_gain INT DEFAULT 0,
    new_entities_discovered INT DEFAULT 0,
    new_search_phrases INT DEFAULT 0,
    top_categories TEXT[],
    top_entities TEXT[],
    bar_moved BOOLEAN DEFAULT false,
    bar_moved_notes TEXT,
    bottlenecks_identified TEXT[],
    opportunities_identified TEXT[],
    brian_discoveries_shared TEXT[],
    saturday_brief_generated BOOLEAN DEFAULT false,
    brief_delivered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 7. Saturday Briefing Content
CREATE TABLE IF NOT EXISTS intel_saturday_brief (
    id BIGSERIAL PRIMARY KEY,
    brief_date DATE UNIQUE NOT NULL,
    bar_movers JSONB,
    cost_savers JSONB,
    perf_gainers JSONB,
    system_improvements JSONB,
    competitor_moves JSONB,
    brian_insights JSONB,
    emerging_tech JSONB,
    risks JSONB,
    total_items_reviewed INT,
    items_selected INT,
    generation_model VARCHAR(100),
    generated_at TIMESTAMPTZ DEFAULT NOW(),
    delivered_at TIMESTAMPTZ,
    brian_feedback TEXT
);

-- 8. Delivery Log
CREATE TABLE IF NOT EXISTS intel_delivery_log (
    id BIGSERIAL PRIMARY KEY,
    content_type VARCHAR(50),
    content_id BIGINT,
    channel VARCHAR(50),
    recipient VARCHAR(100),
    status VARCHAR(20),
    sent_at TIMESTAMPTZ DEFAULT NOW(),
    delivered_at TIMESTAMPTZ,
    read_at TIMESTAMPTZ,
    metadata JSONB
);

-- Scraper stats table
CREATE TABLE IF NOT EXISTS intel_scraper_stats (
    id BIGSERIAL PRIMARY KEY,
    hour VARCHAR(50),
    sources_checked INT,
    items_found INT,
    items_high_priority INT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);