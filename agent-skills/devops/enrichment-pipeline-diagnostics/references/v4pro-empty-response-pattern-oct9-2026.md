# V4 Pro Auth Failure Patterns

## Pattern 1: Empty Content (HTTP 200) — Observed Oct 9 2026

**Symptoms:** Balance shows available=true, positive USD. API returns HTTP 200 with `choices[0].message.content = ""` (empty string). Long prompts and short test prompts both return empty.

**Likely cause:** V4 Pro rental proxy transient rate-limiting or idle timeout. Raw API curl works; rental proxy does not.

**Fix:** Fall back to local models (Ollama qwen2.5:3b, qwen2.5:7b, openbmb/minicpm5-2b).

---

## Pattern 2: Governor Auth Fail (HTTP Error) — Observed Oct 9 2026

**Symptoms:** Balance shows available=true, positive USD (e.g., $5.16). API key exists in `~/.hermes/.env` (35 chars, correct format). API calls return `Authentication Fails (governor)` — HTTP error, NOT 200.

**Different from Pattern 1:** This is a hard auth rejection, not empty content. The rental proxy is actively rejecting the key, not just returning empty.

**Likely cause:** V4 Pro rental key rotation or governor-level auth failure on the rental proxy endpoint. The key may be valid for direct API but not for the rental proxy.

**Fix:** Same as Pattern 1 — fall back to local models. Check `llm_fallback_catalog.json` to confirm DeepSeek availability. If balance table shows available=true but both patterns occur, the rental proxy auth is stale even if the direct API key works.

---

## Pattern 3: Governor Auth Fail — Observed Oct 9 2026 08:55 CDT (Enrichment Run)

**Context:** Enrichment-People 30-min heartbeat cron run. Same symptoms as Pattern 2: `Authentication Fails (governor)`, balance shows available=true, $5.16.

**Key detail:** The key prefix `sk-276...ed97` is the same key that's been dead since Sep 8 (per `deepseek-balance-check-procedure.md`). The balance table was showing available=true/$5.16 — this was a **stale positive** in the balance table. The actual key had been revoked or the rental proxy had rotated.

**Lesson:** When both Pattern 1 and Pattern 2 occur simultaneously, the balance table is unreliable. **Never trust available=true from the balance table if API calls fail.** Always verify with a live API call before proceeding. If API fails, fall back to local models immediately.

**Tags:** v4pro, rental, governor-auth, empty-response, fallback, deepseek, enrichment
