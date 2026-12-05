# Daily Knowledge Sweep — 7-AI Survey Protocol

Run once per day during Crew 2 hours (Mon-Fri, between 7-10 AM CT).

## Provider Panel

| Provider | Access | Best for | Cost |
|----------|--------|----------|------|
| DeepSeek API | API call | Fast code fixes | Free tier |
| ChatGPT | Browser (chat.openai.com) | Broad knowledge, explanations | Free tier |
| Gemini Pro | Browser (gemini.google.com, Brian's account) | Architecture, different perspective | Free tier |
| Grok | Browser (x.com/i/grok) | Contrarian takes, catching groupthink | Free |
| MiniMax | Browser (hailuoai.com) | Chinese AI perspective | Free |
| Kimi | Browser (kimi.moonshot.cn) | Long-context log analysis | Free |
| Kilo Code Gateway | API | Budget quick-check | Free tier |

Total daily cost: $0.00. Time: ~15-20 minutes of browser automation.

## Daily Rotation

| Day | Question Theme |
|-----|---------------|
| Monday | Architecture & design decisions |
| Tuesday | Bug patterns & debugging approaches |
| Wednesday | Performance optimization |
| Thursday | Security & credential management |
| Friday | New tools & libraries worth adopting |
| Saturday | Free-form — whatever's broken |
| Sunday | Review of the week's discrepancies |

## Protocol

1. Compose the question ONCE — precise, includes constraints (K11 hardware, CPU-only, PostgreSQL Unix socket)
2. Ask the SAME question to all 7 providers — apples-to-apples comparison
3. Extract responses via browser_console DOM query or API response parsing
4. Record in `altair.discrepancies`:
   - Consensus items (5+ agree) → severity: note
   - Split decisions (3-4 vs 3-4) → severity: important, needs Brian
   - Single-outlier insights → severity: note
   - Contradictions with Brian's known positions → severity: critical

## Browser Access Notes

**Grok (x.com/i/grok):** Must be logged into X/Twitter as Brian. Good for contrarian takes, unfiltered opinions. Bad for code generation, factual accuracy. Verify everything.

**MiniMax (hailuoai.com):** Free tier, no login required. Good for different training-data perspective. Bad for Western business context, English nuance.

**Kimi (kimi.moonshot.cn):** Free tier, may need WeChat/phone login. EXCELLENT at long-context — can process entire train.log (500KB) in one prompt. Use for log analysis specifically.

**ChatGPT (chat.openai.com):** Free tier, limited messages. Good for explanations and broad knowledge.

**Gemini Pro (gemini.google.com):** Must be logged in as Brian. Best for architecture decisions and catching blind spots. Hallucinates ~10% — verify before applying.

## Consensus ≠ Correctness

When all 7 agree, check: are they all right, or all wrong in the same way? Example: all 7 recommend CUDA for training — correct in general, wrong for our system (no discrete GPU). Filter every answer through our constraints: K11 hardware, CPU-only, no cloud, free tiers preferred.

The most valuable response is often the ONE outlier — it sees what the consensus missed.
