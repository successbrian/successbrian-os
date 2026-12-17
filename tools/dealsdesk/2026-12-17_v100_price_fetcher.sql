-- Brian 2026-12-17 decision #29: sold/asking/observed rows coexist, never mixed.
ALTER TABLE public.market_pricing DROP CONSTRAINT IF EXISTS market_pricing_component_type_component_model_marketplace_key;
CREATE UNIQUE INDEX IF NOT EXISTS market_pricing_type_model_mkt_pricetype_key
  ON public.market_pricing(component_type,component_model,marketplace,price_type);
