# Table Schemas Reference

Complete DDL for the staging validation pipeline tables.

## marketplace_listings (Production Table)

```sql
-- Main production table that downstream consumers read
CREATE TABLE public.marketplace_listings (
    id integer NOT NULL DEFAULT nextval('marketplace_listings_id_seq'::regclass),
    source text NOT NULL,
    source_id text NOT NULL,
    title text NOT NULL,
    price numeric(10,2),
    price_text text,
    url text,
    condition text,
    location text,
    category text,
    subcategory text,
    scraped_via text,
    status text DEFAULT 'active'::text,
    last_seen timestamp with time zone DEFAULT now(),
    created_at timestamp with time zone DEFAULT now(),
    market_value numeric(10,2),
    discount_pct numeric(5,2),
    deal_tier text,
    deal_flags jsonb,
    body_text text,
    body_fetched_at timestamp with time zone,
    city text,
    ai_processed boolean DEFAULT false,
    ai_processed_at timestamp with time zone,
    deal_score text,
    total_market_value numeric(10,2),
    deal_notes text,
    high_value_parts text[],
    strategic_tags text[],
    parsed_specs jsonb,
    parsed boolean DEFAULT false,
    excluded_reason text,
    confidence_score integer,
    flip_score integer DEFAULT 0,
    flip_score_updated_at timestamp without time zone,
    market_value_updated_at timestamp without time zone,
    
    PRIMARY KEY (id),
    UNIQUE (source, source_id) WHERE url IS NOT NULL AND url <> ''::text
);

-- Key indexes for consumers
CREATE INDEX idx_marketplace_discount_pct ON marketplace_listings(discount_pct);
CREATE INDEX idx_marketplace_status ON marketplace_listings(status);
CREATE INDEX idx_marketplace_source ON marketplace_listings(source);
CREATE INDEX idx_marketplace_source_id ON marketplace_listings(source_id);
```

---

## marketplace_listings_staging (Staging Table)

```sql
-- Staging table mirrors production + tracking columns
CREATE TABLE public.marketplace_listings_staging (
    staging_id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_id TEXT NOT NULL,
    title TEXT NOT NULL,
    price NUMERIC(10,2),
    price_text TEXT,
    url TEXT,
    condition TEXT,
    location TEXT,
    category TEXT,
    subcategory TEXT,
    scraped_via TEXT,
    status TEXT DEFAULT 'active',
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    market_value NUMERIC(10,2),
    discount_pct NUMERIC(5,2),
    deal_tier TEXT,
    deal_flags JSONB,
    body_text TEXT,
    body_fetched_at TIMESTAMPTZ,
    city TEXT,
    ai_processed BOOLEAN DEFAULT FALSE,
    ai_processed_at TIMESTAMPTZ,
    deal_score TEXT,
    total_market_value NUMERIC(10,2),
    deal_notes TEXT,
    high_value_parts TEXT[],
    strategic_tags TEXT[],
    parsed_specs JSONB,
    parsed BOOLEAN DEFAULT FALSE,
    excluded_reason TEXT,
    confidence_score INTEGER,
    flip_score INTEGER DEFAULT 0,
    flip_score_updated_at TIMESTAMP WITHOUT TIME ZONE,
    market_value_updated_at TIMESTAMP WITHOUT TIME ZONE,
    
    -- Staging-specific columns
    received_at TIMESTAMPTZ DEFAULT NOW(),
    processed_at TIMESTAMPTZ,
    promotion_status VARCHAR(20) DEFAULT 'pending',
    rejection_reason TEXT,
    source_scraper VARCHAR(50)
);

-- Indexes for pipeline performance
CREATE INDEX idx_staging_status ON marketplace_listings_staging(promotion_status, received_at);
CREATE INDEX idx_staging_source ON marketplace_listings_staging(source, source_id);
CREATE INDEX idx_staging_scraper ON marketplace_listings_staging(source_scraper, received_at);
```

**promotion_status values**: `'pending'`, `'promoted'`, `'rejected'`

---

## listing_rejection_log (Audit Trail)

```sql
-- Complete audit trail of every rejected listing
CREATE TABLE public.listing_rejection_log (
    id SERIAL PRIMARY KEY,
    staging_id INT REFERENCES marketplace_listings_staging(staging_id),
    source VARCHAR(50),
    source_id TEXT,
    title TEXT,
    price NUMERIC(10,2),
    deal_tier VARCHAR(50),
    rejection_rule VARCHAR(100),
    rejection_reason TEXT,
    rejected_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for lookup by staging item
CREATE INDEX idx_rejection_staging ON listing_rejection_log(staging_id);
CREATE INDEX idx_rejection_rule ON listing_rejection_log(rejection_rule);
CREATE INDEX idx_rejection_time ON listing_rejection_log(rejected_at);
```

---

## Pipeline Query Patterns

### Fetch Pending Items (Pipeline)
```sql
SELECT staging_id, source, source_id, title, price, deal_tier, source_scraper
FROM marketplace_listings_staging
WHERE promotion_status = 'pending'
ORDER BY received_at ASC
LIMIT 500;
```

### Promote to Production (Upsert)
```sql
INSERT INTO marketplace_listings 
    (source, source_id, title, price, deal_tier, status, last_seen, created_at)
VALUES (%s, %s, %s, %s, %s, 'active', NOW(), NOW())
ON CONFLICT (source, source_id) DO UPDATE SET
    title = EXCLUDED.title,
    price = EXCLUDED.price,
    deal_tier = EXCLUDED.deal_tier,
    last_seen = NOW(),
    status = 'active';
```

### Update Staging Status
```sql
-- Mark promoted
UPDATE marketplace_listings_staging SET
    promotion_status = 'promoted',
    processed_at = NOW()
WHERE staging_id = %s;

-- Mark rejected
UPDATE marketplace_listings_staging SET
    promotion_status = 'rejected',
    processed_at = NOW(),
    rejection_reason = %s
WHERE staging_id = %s;
```

### Log Rejection
```sql
INSERT INTO listing_rejection_log
    (staging_id, source, source_id, title, price, deal_tier, rejection_rule, rejection_reason)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
```

---

## Reprocessing Queries

### Reset All for Re-validation
```sql
UPDATE marketplace_listings_staging 
SET promotion_status = 'pending', rejection_reason = NULL, processed_at = NULL
WHERE promotion_status IN ('promoted', 'rejected');
```

### Reset Specific Rule Rejections
```sql
UPDATE marketplace_listings_staging 
SET promotion_status = 'pending', rejection_reason = NULL, processed_at = NULL
WHERE promotion_status = 'rejected'
  AND rejection_reason ILIKE '%RAM under 16GB%';
```

---

## Monitoring Queries

### Staging Queue Health
```sql
SELECT 
    promotion_status, 
    COUNT(*) as count,
    MIN(received_at) as oldest,
    MAX(received_at) as newest
FROM marketplace_listings_staging
GROUP BY promotion_status;
```

### Rejection Summary
```sql
SELECT 
    rejection_rule,
    COUNT(*) as count,
    MIN(rejected_at) as first_rejected,
    MAX(rejected_at) as last_rejected
FROM listing_rejection_log
GROUP BY rejection_rule
ORDER BY count DESC;
```

### Pipeline Lag
```sql
SELECT 
    NOW() - MAX(received_at) as max_lag,
    NOW() - MIN(CASE WHEN promotion_status = 'pending' THEN received_at END) as pending_lag
FROM marketplace_listings_staging
WHERE promotion_status = 'pending';
```