# "Is It Accomplishing Anything?" — Output-vs-Compute Audit (Aug 18, 2026)

When Brian asks whether a process/model/daemon is "actually accomplishing anything" or
"just running", he means: is it producing DURABLE, USEFUL output — not is it burning CPU/RAM.
Reporting "595% CPU, 13 completions/10min, 12.7GB RAM" answers the wrong question. He will
push back ("that's nice. is it accomplishing anything? that's the intent of the original question.")
until you give the durable-output verdict.

## Three checks that beat process stats

1. **Is its INPUT buffer non-empty?** A heartbeat loop logging "0 intel items pending" every
   cycle produces nothing by construction — it's idle-waiting, not working.
2. **Does the dependency it's configured for actually exist?** A consumer pointed at
   `llama3.3:70b` when only `qwen2.5:7b` is installed spins on "Connection refused" forever.
   Check the consumer's configured model against `curl -s localhost:11434/api/tags`.
3. **Is output landing somewhere durable with real content?** Inspect the actual written
   rows/records, not the status label.

## The smoking gun: `status='done'` can mask failures

Thousands of `qwen2.5_task` rows were marked `done` while `result_data` contained:

```json
{"error": "HTTPConnectionPool(host='localhost', port=11434): Max retries exceeded with url: /api/generate (Caused by NewConnectionError...)"}
```

The daemon caught a connection failure and wrote the exception as a "done" result, inflating
completion counts with garbage. Before trusting any done-count, sample recent rows:

```sql
SELECT status, left(coalesce(result_data::text,''),140) AS result, model_name, processing_time
FROM people.tasks
WHERE task_type='<t>' AND status='done'
ORDER BY created_at DESC
LIMIT 15;
```

If `result_data` is a connection/exception string (not real enrichment/search output), those
aren't real completions — they're errors dressed as "done".

## Real case: Meghan's CEO loop (Aug 18, 2026)

`/root/meghan_alpha.py` ran 48,260 cycles of a 60s heartbeat logging:

```
[INFO] 0 intel items pending
[ERROR] 70B error: Connection refused
[WARNING] 70B returned no output — skipping cycle
```

Two independent dead-weight conditions:
- Its intel buffer was empty (nothing to process).
- Its `LLAMA_MODEL=llama3.3:70b-instruct-q4_K_M` was never installed (only qwen2.5:7b exists).

Result: a persistent ollama connection + ~6 CPU cores + 12.7GB RAM burned for zero durable output.
The ollama host showed "13 completions/10min" and 0.48 tokens/sec — busy, but useless.

## The follow-up questions that close the loop

After establishing "not useful", the actionable next steps are:
- Trace where the 128K context / wrong model is configured and pull it back.
- Kill the error-as-done behavior so throughput isn't lying.
- Either install the model the consumer expects, or repoint it at what actually exists.
