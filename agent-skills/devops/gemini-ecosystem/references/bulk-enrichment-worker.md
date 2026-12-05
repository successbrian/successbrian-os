# Bulk Enrichment Worker — swapping local ollama → Gemini (Aug 18–19 2026)

Full recipe for replacing local CPU-bound ollama inference (qwen2.5:7b) with Gemini 3.5 Flash
free tier for the `qwen2.5_task` extraction pipeline. The diagnostic that motivated it lives in
`enrichment-pipeline-diagnostics/references/ollama-output-vs-compute-audit.md`.

## Why

Local `qwen2.5:7b` on K11-ALPHA (16 cores) was decoding at 0.48 t/s, pegging ~6 cores + 12.7GB,
and contributing to a hard lockup (host froze ~19h, power-cycled). The box is oversubscribed;
inference should not share the same cores as Postgres + 20 gateways + scrapers.

## Steps (proven end-to-end)

1. **Verify the key + model string actually work first** — a 1-request test against
   `.../models/gemini-3.5-flash:generateContent?key=<key>`. Never build on an unverified model ID.
2. **Mirror the existing worker's task-claim logic** (`FOR UPDATE SKIP LOCKED` on the pending queue)
   so two workers can coexist during cutover without double-claiming.
3. **Preserve the result shape.** Write `result_data = json.dumps({"model": MODEL, "response": text, "done": True, ...})`
   so any downstream `result_data->>'response'` consumer is untouched.
4. **Token-bucket pacer** (see pitfalls) at `--rpm 12` (sustained 12/min, under the ~15 RPM cap).
5. **Kill the old worker**, unload the model (`ollama stop <model>`), install the new one as a
   systemd service (`Restart=always`).

## The token-bucket bug (fixed)

First version initialized the bucket FULL (`tokens = capacity`), so the first ~rpm requests burst
out instantly and would trip the free-tier 429. Correct: **start EMPTY** (`tokens = 0.0`), so the
first request waits ~1/rate sec and throughput is ≤ rpm from t=0. A verification harness caught it
(5 tokens took 0.000s); the fix made the first token take ~1/rate sec.

```python
class TokenBucket:
    def __init__(self, rpm, capacity=None):
        self.capacity = float(capacity if capacity is not None else rpm)
        self.rate = rpm / 60.0
        self.tokens = 0.0          # START EMPTY — no startup burst
        self.ts = time.monotonic()
    def wait(self):
        while True:
            now = time.monotonic()
            self.tokens = min(self.capacity, self.tokens + (now - self.ts) * self.rate)
            self.ts = now
            if self.tokens >= 1.0:
                self.tokens -= 1.0
                return
            time.sleep((1.0 - self.tokens) / self.rate)
```

## Response handling

Gemini returns extraction output wrapped in ```json fences. Strip them before storing:

```python
def clean_response(text):
    t = (text or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```[a-zA-Z]*\s*", "", t)
        t = re.sub(r"\s*```$", "", t)
    return t.strip()
```

## Result / verification

- `systemd-analyze verify` the unit file before install.
- Live integration proof = watch the service log: completions should be spaced ~(5s token + ~5s
  inference) ≈ 11s apart at 12 RPM, not back-to-back.
- Confirm DB writes: `SELECT count(*) FROM people.tasks WHERE model_name='gemini-3.5-flash' AND status='done'`.

## Open follow-up (not yet done this session)

`deep_research_loop.py` is a SECOND local qwen2.5:7b consumer (separate from the enrichment worker):
its source literally says "Call local qwen2.5:7b via ollama (no rate limits)". It was the process
holding the model loaded at 492% CPU after the enrichment worker was killed. Same Gemini swap applies,
but it's a different pipeline — confirm scope with Brian before migrating.
