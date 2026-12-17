-- Brian 2026-12-17: $/bandwidth triggers so DealsDesk sees class winners.
-- Bandwidth verified 2026-12-17 (Intel dgpu-docs B-series; AMD ROCm/Instinct
-- tables; NVIDIA spec compilations). CORRECTION: MI25 = 484 GB/s (Vega10
-- HBM2 2048-bit), not 1024. MI100 = 1228.8. All other task figures verified.
ALTER TABLE public.price_watch_components
 ADD COLUMN IF NOT EXISTS vram_gb int,
 ADD COLUMN IF NOT EXISTS bandwidth_gbs numeric,
 ADD COLUMN IF NOT EXISTS vram_class text,
 ADD COLUMN IF NOT EXISTS working_tier boolean NOT NULL DEFAULT true,
 ADD COLUMN IF NOT EXISTS trigger_dollars_per_gbs numeric,
 ADD COLUMN IF NOT EXISTS bandwidth_source text;
UPDATE public.price_watch_components w SET
 vram_gb=v.vram, bandwidth_gbs=v.bw, vram_class=v.cls, working_tier=v.working,
 trigger_dollars_per_gbs=v.trig, bandwidth_source=v.src, updated_at=now()
FROM (VALUES
 ('AMD Instinct MI25 16GB',16,484,'16',false,0.40,'AMD Instinct table Vega10 HBM2 2048-bit'),
 ('NVIDIA Tesla P100 16GB PCIe',16,732,'16',true,0.40,'NVIDIA Pascal HBM2'),
 ('NVIDIA RTX 4060 Ti 16GB',16,288,'16',true,0.40,'NVIDIA Ada GDDR6 128-bit'),
 ('Intel Arc Pro B50 16GB',16,224,'16',true,0.40,'Intel dgpu-docs B-series'),
 ('Tesla M40 24GB',24,288,'24',false,1.00,'NVIDIA Maxwell GDDR5'),
 ('Tesla P40 24GB',24,346,'24',true,1.00,'NVIDIA Pascal GDDR5'),
 ('NVIDIA RTX 3090 24GB',24,936,'24',true,1.00,'NVIDIA Ampere GDDR6X'),
 ('Intel Arc Pro B60 24GB',24,456,'24',true,1.00,'Intel dgpu-docs B-series'),
 ('NVIDIA RTX 4090 24GB',24,1008,'24',true,1.00,'NVIDIA Ada GDDR6X'),
 ('AMD Instinct MI50 32GB',32,1024,'32',false,1.30,'AMD Vega20 HBM2 4096-bit'),
 ('AMD Instinct MI60 32GB',32,1024,'32',false,1.30,'AMD Vega20 HBM2 4096-bit'),
 ('AMD Instinct MI100 32GB',32,1228.8,'32',false,1.30,'AMD CDNA HBM2 4096-bit'),
 ('Tesla V100 32GB PCIe',32,900,'32',true,1.30,'NVIDIA Volta HBM2'),
 ('AMD Radeon PRO W6800 32GB',32,512,'32',true,1.30,'AMD RDNA2 GDDR6'),
 ('Intel Arc Pro B65 32GB',32,608,'32',true,1.30,'Intel dgpu-docs B-series'),
 ('Intel Arc Pro B70 32GB',32,608,'32',true,1.30,'Intel dgpu-docs B-series'),
 ('AMD Radeon AI PRO R9700 32GB',32,640,'32',true,1.30,'AMD RDNA4 GDDR6'),
 ('NVIDIA A100 40GB PCIe',40,1555,'higher',true,2.00,'NVIDIA Ampere HBM2'),
 ('NVIDIA RTX A6000 48GB',48,768,'higher',true,2.00,'NVIDIA Ampere GDDR6 ECC')
) AS v(model,vram,bw,cls,working,trig,src)
WHERE w.component_model=v.model;
CREATE TABLE IF NOT EXISTS public.gpu_value_snapshot(
 component_model text PRIMARY KEY, vram_class text, price numeric,
 price_type text, dollars_per_gbs numeric, dollars_per_gb numeric,
 raw_rank int, working_rank int, is_raw_winner boolean,
 is_working_winner boolean, below_trigger boolean,
 snapshot_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS public.gpu_price_triggers(
 id bigserial PRIMARY KEY, trigger_type text NOT NULL,
 component_model text, vram_class text, detail text NOT NULL,
 dollars_per_gbs numeric, price numeric,
 created_at timestamptz NOT NULL DEFAULT now(), trigger_day date NOT NULL DEFAULT current_date);
CREATE UNIQUE INDEX IF NOT EXISTS gpu_price_triggers_day_uq ON public.gpu_price_triggers(trigger_type,component_model,(trigger_day));
CREATE OR REPLACE VIEW public.dealsdesk_gpu_value AS
WITH priced AS (
 SELECT w.component_model,w.vram_gb,w.bandwidth_gbs,w.vram_class,w.working_tier,
  w.trigger_dollars_per_gbs,w.cadence_days,w.hot,
  p.median_sold_price AS price,p.price_type,p.marketplace,p.source_method,p.fetched_at,
  round(p.median_sold_price/w.bandwidth_gbs,4) AS dollars_per_gbs,
  round(p.median_sold_price/w.vram_gb,2) AS dollars_per_gb
 FROM public.price_watch_components w
 JOIN LATERAL (
  SELECT * FROM public.market_pricing m WHERE m.component_model=w.component_model
  ORDER BY (m.fetched_at >= now()-(w.cadence_days||' days')::interval) DESC,
   CASE m.price_type WHEN 'sold' THEN 0 WHEN 'observed' THEN 1 ELSE 2 END,
   m.fetched_at DESC LIMIT 1) p ON true
 WHERE w.bandwidth_gbs IS NOT NULL)
SELECT *, rank() OVER (PARTITION BY vram_class ORDER BY dollars_per_gbs) AS raw_rank,
 CASE WHEN working_tier THEN rank() OVER (PARTITION BY vram_class,working_tier ORDER BY dollars_per_gbs) END AS working_rank,
 dollars_per_gbs <= trigger_dollars_per_gbs AS below_trigger
FROM priced;
