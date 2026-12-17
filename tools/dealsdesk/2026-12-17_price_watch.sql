ALTER TABLE public.market_pricing ADD COLUMN IF NOT EXISTS price_type text;
ALTER TABLE public.market_pricing_history ADD COLUMN IF NOT EXISTS price_type text;
UPDATE public.market_pricing SET price_type=COALESCE(detail->>'price_basis','observed') WHERE price_type IS NULL;
UPDATE public.market_pricing_history SET price_type=COALESCE(detail->>'price_basis','observed') WHERE price_type IS NULL;
ALTER TABLE public.market_pricing DROP CONSTRAINT IF EXISTS market_pricing_price_type_chk;
ALTER TABLE public.market_pricing ADD CONSTRAINT market_pricing_price_type_chk CHECK (price_type IN ('sold','asking','observed'));
CREATE TABLE IF NOT EXISTS public.price_watch_components(
 component_model text PRIMARY KEY, component_type text NOT NULL,
 cadence_days int NOT NULL CHECK(cadence_days>0), hot boolean NOT NULL DEFAULT false,
 comparison_group text, move_threshold_pct numeric NOT NULL DEFAULT 5,
 last_judged_price numeric, last_judged_at timestamptz, decision_note text,
 created_at timestamptz NOT NULL DEFAULT now(), updated_at timestamptz NOT NULL DEFAULT now());
INSERT INTO public.price_watch_components(component_model,component_type,cadence_days,hot,comparison_group,decision_note)
VALUES ('Tesla V100 32GB PCIe','gpu',1,true,'gpu','hot buy target: daily look, re-judge only on move or comparison-set move'),
('Tesla P40 24GB','gpu',7,false,'gpu','comparison set for V100; weekly')
ON CONFLICT(component_model) DO UPDATE SET cadence_days=EXCLUDED.cadence_days,hot=EXCLUDED.hot,comparison_group=EXCLUDED.comparison_group,updated_at=now();
