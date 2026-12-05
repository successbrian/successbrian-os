-- SBOS Universal Webhook Gateway — Database Migrations
-- Run on ecosystem_central (primary) or Node Echo PostgreSQL

-- ============================================================
-- 1. WEBHOOK SOURCES — Source Configuration
-- ============================================================
CREATE TABLE IF NOT EXISTS public.webhook_sources (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  display_name TEXT,
  hmac_secret_hash TEXT,
  hmac_header TEXT DEFAULT 'X-Signature',
  idempotency_header TEXT DEFAULT 'X-Delivery-ID',
  event_type_header TEXT DEFAULT 'X-Event-Type',
  rate_limit_rpm INT DEFAULT 60,
  enabled BOOLEAN DEFAULT TRUE,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Default sources
INSERT INTO public.webhook_sources (name, display_name, description) VALUES
  ('dealsdesk', 'DealsDesk', 'Marketplace grading, vision, sales'),
  ('github', 'GitHub', 'PR, issues, releases, deployments'),
  ('stripe', 'Stripe', 'Payments, subscriptions, invoices'),
  ('telegram', 'Telegram', 'Bot messages, commands, callbacks'),
  ('email', 'Email', 'Inbound email via webhook'),
  ('n8n', 'n8n', 'Workflow callbacks, triggers'),
  ('generic', 'Generic', 'Catch-all for unknown sources')
ON CONFLICT (name) DO UPDATE SET
  display_name = EXCLUDED.display_name,
  description = EXCLUDED.description,
  updated_at = NOW();

-- ============================================================
-- 2. WEBHOOK ROUTES — Declarative Routing Rules
-- ============================================================
CREATE TABLE IF NOT EXISTS public.webhook_routes (
  id SERIAL PRIMARY KEY,
  name TEXT NOT NULL UNIQUE,
  source_id INT REFERENCES public.webhook_sources(id) ON DELETE CASCADE,
  match_event_types TEXT[],              -- ['deal.graded', 'vision.analyzed'] or ['*']
  match_payload JSONB,                   -- JSONPath-like conditions
  match_headers JSONB,                   -- Header conditions
  actions JSONB NOT NULL,                -- Array of action objects
  priority INT DEFAULT 0,
  enabled BOOLEAN DEFAULT TRUE,
  description TEXT,
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_webhook_routes_source_enabled ON public.webhook_routes (source_id) WHERE enabled;

-- Default routes for DealsDesk
INSERT INTO public.webhook_routes (name, source_id, match_event_types, match_payload, actions, priority, description) VALUES
  (
    'dealsdesk-high-grade-to-n8n-alert',
    (SELECT id FROM public.webhook_sources WHERE name = 'dealsdesk'),
    ARRAY['deal.graded'],
    '{"grade": ["A", "A+"]}'::jsonb,
    '[
      {"type": "n8n", "workflow_id": "dealsdesk-process-high-grade", "url": "http://localhost:5678/webhook/dealsdesk/high-grade"},
      {"type": "knowledge_bridge", "target": "all", "template": "dealsdesk_high_grade_alert"},
      {"type": "internal", "handler": "create_financial_blocker"}
    ]'::jsonb,
    100,
    'Route A/A+ graded deals to n8n workflow + alert + create blocker'
  ),
  (
    'dealsdesk-vision-gpu-detected',
    (SELECT id FROM public.webhook_sources WHERE name = 'dealsdesk'),
    ARRAY['vision.analyzed'],
    '{"components_detected": ["GPU", "graphics card", "A2000", "A4000", "A5000", "A6000", "RTX"]}'::jsonb,
    '[
      {"type": "knowledge_bridge", "target": "dealsdesk,altair", "template": "dealsdesk_vision_gpu_alert"},
      {"type": "internal", "handler": "create_financial_blocker"}
    ]'::jsonb,
    90,
    'Route vision GPU detections to alert + blocker creation'
  ),
  (
    'dealsdesk-sale-closed-revenue',
    (SELECT id FROM public.webhook_sources WHERE name = 'dealsdesk'),
    ARRAY['deal.sold'],
    '{}'::jsonb,
    '[
      {"type": "internal", "handler": "update_revenue_velocity"},
      {"type": "knowledge_bridge", "target": "meghan,altair", "template": "dealsdesk_sale_closed"},
      {"type": "n8n", "workflow_id": "dealsdesk-post-sale", "url": "http://localhost:5678/webhook/dealsdesk/sale-closed"}
    ]'::jsonb,
    80,
    'Route closed sales to revenue tracking + n8n post-sale workflow'
  ),
  (
    'dealsdesk-pipeline-stalled-hwq',
    (SELECT id FROM public.webhook_sources WHERE name = 'dealsdesk'),
    ARRAY['pipeline.stalled'],
    '{}'::jsonb,
    '[
      {"type": "hwq", "task_type": "alert", "payload_template": "dealsdesk_pipeline_stalled"},
      {"type": "knowledge_bridge", "target": "altair", "template": "dealsdesk_pipeline_stalled"}
    ]'::jsonb,
    50,
    'Route pipeline stall alerts to HWQ + knowledge bridge'
  )
ON CONFLICT (name) DO UPDATE SET
  actions = EXCLUDED.actions,
  priority = EXCLUDED.priority,
  enabled = EXCLUDED.enabled,
  updated_at = NOW();

-- ============================================================
-- 3. WEBHOOK EVENTS — Immutable Event Log
-- ============================================================
CREATE TABLE IF NOT EXISTS public.webhook_events (
  id BIGSERIAL PRIMARY KEY,
  source_id INT NOT NULL REFERENCES public.webhook_sources(id) ON DELETE RESTRICT,
  event_type TEXT,
  delivery_id TEXT,
  signature_valid BOOLEAN,
  payload JSONB NOT NULL,
  headers JSONB,
  received_at TIMESTAMPTZ DEFAULT NOW(),
  processed_at TIMESTAMPTZ,
  processing_status TEXT DEFAULT 'pending',  -- pending, routed, failed, completed
  processing_error TEXT,
  routing_matches JSONB,
  UNIQUE (source_id, delivery_id)
);

CREATE INDEX IF NOT EXISTS idx_webhook_events_unprocessed ON public.webhook_events (received_at) WHERE processed_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_webhook_events_source_time ON public.webhook_events (source_id, received_at DESC);

-- ============================================================
-- 4. WEBHOOK DISPATCH LOG — Audit Trail
-- ============================================================
CREATE TABLE IF NOT EXISTS public.webhook_dispatch_log (
  id BIGSERIAL PRIMARY KEY,
  event_id BIGINT REFERENCES public.webhook_events(id) ON DELETE SET NULL,
  route_id INT REFERENCES public.webhook_routes(id) ON DELETE SET NULL,
  target_type TEXT NOT NULL,              -- 'n8n', 'a2a', 'knowledge_bridge', 'hwq', 'internal', 'log'
  target_ref TEXT,                        -- Workflow ID, agent name, etc.
  payload JSONB,
  status TEXT NOT NULL,                   -- success, failed, retry, pending
  error TEXT,
  dispatched_at TIMESTAMPTZ DEFAULT NOW(),
  completed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_webhook_dispatch_log_event ON public.webhook_dispatch_log (event_id);
CREATE INDEX IF NOT EXISTS idx_webhook_dispatch_log_status ON public.webhook_dispatch_log (status) WHERE status IN ('failed', 'pending');

-- ============================================================
-- 5. WEBHOOK SYNC STATE — For Polling Sources
-- ============================================================
CREATE TABLE IF NOT EXISTS public.webhook_sync_state (
  id SERIAL PRIMARY KEY,
  sync_type TEXT NOT NULL UNIQUE,         -- 'github_prs', 'stripe_payments', etc.
  last_cursor TEXT,
  last_synced_at TIMESTAMPTZ,
  total_synced BIGINT DEFAULT 0,
  last_error TEXT,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================
-- 6. EXTEND FINANCIAL BLOCKERS — DealsDesk Link
-- ============================================================
ALTER TABLE public.financial_blockers 
  ADD COLUMN IF NOT EXISTS dealsdesk_listing_id TEXT,
  ADD COLUMN IF NOT EXISTS dealsdesk_grade TEXT,
  ADD COLUMN IF NOT EXISTS auto_created BOOLEAN DEFAULT FALSE,
  ADD COLUMN IF NOT EXISTS webhook_event_id BIGINT REFERENCES public.webhook_events(id);

CREATE INDEX IF NOT EXISTS idx_financial_blockers_dealsdesk ON public.financial_blockers (dealsdesk_listing_id) WHERE dealsdesk_listing_id IS NOT NULL;

-- ============================================================
-- 7. REVENUE VELOCITY TABLES (if not exist)
-- ============================================================
CREATE TABLE IF NOT EXISTS public.revenue_events (
  id BIGSERIAL PRIMARY KEY,
  source TEXT NOT NULL,
  listing_id TEXT,
  event_type TEXT NOT NULL,
  gross_amount NUMERIC(12,2) NOT NULL,
  net_amount NUMERIC(12,2) NOT NULL,
  fees NUMERIC(12,2) DEFAULT 0,
  currency TEXT DEFAULT 'USD',
  occurred_at TIMESTAMPTZ NOT NULL,
  recorded_at TIMESTAMPTZ DEFAULT NOW(),
  metadata JSONB
);

CREATE INDEX IF NOT EXISTS idx_revenue_events_source_time ON public.revenue_events (source, occurred_at DESC);

CREATE TABLE IF NOT EXISTS public.revenue_velocity (
  id SERIAL PRIMARY KEY,
  period_start TIMESTAMPTZ NOT NULL,
  period_end TIMESTAMPTZ NOT NULL,
  source TEXT NOT NULL,
  deals_count INT DEFAULT 0,
  gross_revenue NUMERIC(12,2) DEFAULT 0,
  net_revenue NUMERIC(12,2) DEFAULT 0,
  avg_deal_size NUMERIC(12,2),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  UNIQUE (period_start, source)
);

-- ============================================================
-- 8. UPDATED_AT TRIGGERS
-- ============================================================
CREATE OR REPLACE FUNCTION public.update_updated_at_column()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN
  NEW.updated_at = NOW();
  RETURN NEW;
END $$;

DROP TRIGGER IF EXISTS update_webhook_sources_updated_at ON public.webhook_sources;
CREATE TRIGGER update_webhook_sources_updated_at
  BEFORE UPDATE ON public.webhook_sources
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();

DROP TRIGGER IF EXISTS update_webhook_routes_updated_at ON public.webhook_routes;
CREATE TRIGGER update_webhook_routes_updated_at
  BEFORE UPDATE ON public.webhook_routes
  FOR EACH ROW EXECUTE FUNCTION public.update_updated_at_column();