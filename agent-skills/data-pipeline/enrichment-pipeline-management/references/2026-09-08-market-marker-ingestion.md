Market Marker Ingestion — 2026-09-08

The sb_financial_market_markers.py script executed successfully and ingested 39 markers into public.market_markers:

• 24 price markers: cryptocurrency prices, 24h/7d changes, and market caps for BTC, ETH, SOL, DOGE, BNB, KAS, ADA, LTC via Coingecko simple price API
• 14 global/macro/dominance markers: total market cap ($2.68T), total volume (~$75B), 24h market cap change (−3.57%), 24h volume change (+11.74%), and 10 coin dominance percentages (BTC 59.12%, ETH 11.30%, BNB 3.66%, SOL 2.27%, USDC 6.82%, ZEC 0.73%, STET 0.89%, TRX 1.18%, XRP 3.25%, USDT 6.82%) from Coingecko market_cap_percentage
• 1 sentiment marker: Fear & Greed Index = 71 ("Greed", strength: extreme) from Alternative.me

All markers dated 2026-09-08, inserted with ON CONFLICT DO NOTHING. No insert errors logged. Markers are available for the unified financial report (sb_unified_financial_report.py) which posts summaries to the knowledge_bridge for Brian and Meghan.