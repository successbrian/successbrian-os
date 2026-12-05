# Ollama qwen2.5:7b Batch Throughput Limit (Oct 29 CDT)

## Problem
Enrichment heartbeat tasks using `execute_code` (sandbox, 300s timeout) with sequential Ollama API calls for 20 records **always time out**. Each inference takes ~15-20s (20 × 15s = 300s+). The sandbox timeout kills the process mid-batch with exit code -15 (SIGTERM).

## Root Cause
qwen2.5:7b generation latency is ~10-15s per inference call on local Ollama (127.0.0.1:11434). Even 10 records (10 × 15s = 150s) approaches the timeout when accounting for DB round-trips between inferences.

## Workarounds
1. **Limit batches to 5 records max** per heartbeat run (5 × 15s = 75s + DB overhead = safe)
2. **Use V4Pro cloud** for batch inference (but sandbox can't reach api.deepseek.com — V4Pro only works from terminal subprocess, not execute_code sandbox)
3. **Skip LLM inference entirely** and use regex extraction from notes (see note-to-field extraction pattern)

## Best Practice for Heartbeat Cron
Do 5-record inference batches with 2s settle between calls, log throughput after each batch. If 3+ consecutive runs return 0 enriched, flag as BLOCKED.

## Test Results (Oct 29)
- 20-record batch: TIMED OUT (300s, exit -15)
- 1-record call: ~22s, returned `{"email": "brian.lathe@domain", "confidence": "high"}` (placeholder pattern — see email hallucination notes)
- Ollama service: reachable at 127.0.0.1:11434, qwen2.5:7b loaded and responding
