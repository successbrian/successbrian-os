# Gemini Round 4 Output — Key Answers for the Fleet

## 1. Startup Ritual → One-Query Bundle
Combine 7 pre-flight checks into a single init query or stored procedure. Cache static data for the session.

## 2. Morning Report → Automate It
Build a compiler cron (2-6am) pulling from outbox, Logbeagle, Librarian, Financial System. Markdown by 6:30am.

## 3. The One Metric → Net Verified Revenue Events / 24h
Pipeline green = activity. Revenue events = value. Measure what matters.

## 4. Knowledge Stores → Consolidate to Two
- Postgres: operational state, queues, outbox, tasks, logs
- AnythingLLM/Obsidian: reference knowledge, SOPs, static docs
- Drop redundant side-files (loose JSON, scattered metadata)

## 5. Financial MVR → One Exchange, One Pair, One Strategy
Binance or Coinbase. BTC/USD or ETH/USD. RSI mean-reversion or VWAP cross. Tiny risk, strict stops.

## 6. Fail-Fast → Dead Man's Switch
Every cron/systemd worker pings health monitor on completion. Miss 2 cycles = instant Telegram alert.

## 7. Resilience → 3-5 Day Autonomous Mode
4h sleep is unsustainable. System must run without Brian for days. Agents handle all routine ops. Explicit fail-safes on every funnel.
