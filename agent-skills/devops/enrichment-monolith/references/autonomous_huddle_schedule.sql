-- autonomous_huddle_schedule.sql
-- Schedule table for autonomous cross-VP huddles
-- 6 VPs, 1x/day on Crew 2 days (Mon/Tue/Thu/Fri 9:00 AM)
-- enrichment-specialist ↔ {oliabo-lead, gotbackup, real-estate-lead, onetrade, dealsdesk, lynked-up}

CREATE TABLE IF NOT EXISTS public.autonomous_huddle_schedule (
    id SERIAL PRIMARY KEY,
    left_agent TEXT NOT NULL,
    right_agent TEXT NOT NULL,
    frequency_cron TEXT NOT NULL,  -- e.g., '0 9 * * 1,2,4,5'
    focus_template TEXT NOT NULL,
    left_goal_template TEXT,
    right_goal_template TEXT,
    max_rounds INTEGER DEFAULT 3,
    enabled BOOLEAN DEFAULT true,
    last_run_at TIMESTAMPTZ,
    next_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for efficient querying
CREATE INDEX IF NOT EXISTS idx_autonomous_huddle_schedule_next_run 
ON public.autonomous_huddle_schedule(next_run_at) WHERE enabled = true;

-- Insert default schedules for Enrichment Specialist cross-VP huddles
INSERT INTO public.autonomous_huddle_schedule 
(left_agent, right_agent, frequency_cron, focus_template, left_goal_template, right_goal_template, max_rounds, enabled, next_run_at) VALUES
('enrichment-specialist', 'oliabo-lead', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with Oliabo Lead needs',
 'Align enrichment pipeline output with Oliabo city targeting and lead qualification criteria',
 'Provide Oliabo city targeting, lead quality thresholds, and domain-specific enrichment requirements',
 3, true, NOW()),
('enrichment-specialist', 'gotbackup', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with Got Backup needs',
 'Align enrichment pipeline output with Got Backup target professions and lead qualification',
 'Provide Got Backup target professions, geographic priorities, and enrichment requirements',
 3, true, NOW()),
('enrichment-specialist', 'real-estate-lead', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with Real Estate Intel needs',
 'Align enrichment with tax lien investor and property owner profiling',
 'Provide real estate investor signals, property ownership patterns, lien indicators',
 3, true, NOW()),
('enrichment-specialist', 'onetrade', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with OneTrade crypto needs',
 'Align enrichment with crypto trader/MLM archetype detection',
 'Provide crypto trader signals, MLM crossover patterns, arbitrage indicators',
 3, true, NOW()),
('enrichment-specialist', 'dealsdesk', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with DealsDesk hardware sourcing needs',
 'Align enrichment with hardware component sourcing and pricing intelligence',
 'Provide DealsDesk component categories, pricing thresholds, sourcing signals',
 3, true, NOW()),
('enrichment-specialist', 'lynked-up', '0 9 * * 1,2,4,5',
 'Improve ecosystem enrichment with LynkedUP professional network needs',
 'Align enrichment with LynkedUP professional demographics and networking signals',
 'Provide LynkedUP professional demographics, industry verticals, networking activity signals',
 3, true, NOW());

-- Vera has 1x/day at 7:30am daily (different schedule)
-- INSERT INTO public.autonomous_huddle_schedule 
-- (left_agent, right_agent, frequency_cron, focus_template, left_goal_template, right_goal_template, max_rounds, enabled, next_run_at) VALUES
-- ('enrichment-specialist', 'vera', '30 7 * * *',
--  'Improve ecosystem enrichment with Vera verification needs',
--  'Align enrichment output with Vera verification pipeline requirements',
--  'Provide Vera verification rules, confidence thresholds, false positive patterns',
--  3, true, NOW());