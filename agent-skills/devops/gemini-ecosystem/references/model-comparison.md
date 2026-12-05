# Gemini Model Comparison — Aug 10, 2026

Tested on 4 prompt types across all 3 Flash models. Free tier, Google Search grounding enabled on 2.5 only (others rate-limited).

## Bat and Ball ($1.10 / $1.00 more — correct: $0.05)

| Model | Thought | Output | Total | Result |
|-------|---------|--------|-------|--------|
| 2.5 Flash | 329 | 290 | 653 | CORRECT — verbose algebra |
| 3.5 Flash | 350 | 95 | 479 | CORRECT — concise |
| 3.6 Flash | 590 | 83 | 707 | CORRECT — most thinking |

## Haiku: "sysadmin who hasn't slept in 3 days"

| Model | Thought | Output | Result |
|-------|---------|--------|--------|
| 2.5 Flash | 987 | 23 | "Eyes red, coffee's cold / terminal's glowing screen / sleep, a forgotten dream" |
| 3.5 Flash | 0 | 0 | FAILED — safety filter blocked |
| 3.6 Flash | 791 | 20 | "Three days without sleep / glowing screens and burning eyes / please just let it boot" |

## Longest Palindrome O(n) — Manacher's Algorithm

| Model | Thought | Output | Total |
|-------|---------|--------|-------|
| 2.5 Flash | 4,530 | 1,788 | 6,337 |
| 3.5 Flash | 2,126 | 1,079 | 3,224 |
| 3.6 Flash | 1,845 | 924 | 2,788 |

## API Rotation Throughput Math

| Model | Thought | Output | Total |
|-------|---------|--------|-------|
| 2.5 Flash | 1,192 | 725 | 1,960 |
| 3.5 Flash | 2,555 | 737 | 3,335 |
| 3.6 Flash | 1,122 | 815 | 1,980 |

## Google Search Grounding

| Model | Works? |
|-------|--------|
| 2.5 Flash | YES — found real results (Tushar Roy YouTube 407K views) |
| 3.5 Flash | Could not test (rate limited from earlier tests) |
| 3.6 Flash | Could not test (rate limited from earlier tests) |

## Conclusion

- **3.6 Flash is the best all-rounder** — efficient, quality output, no safety false positives
- **2.5 Flash overthinks code** — 2-3x more thought tokens than necessary
- **3.5 Flash blocks creative/safety-adjacent content** — avoid for haiku, creative writing, anything that could trigger filters
- **Thinking tokens are 65-80% overhead** on code and reasoning tasks
- **Preference order:** 3.6 → 2.5 → 3.5 (only for high-quota non-creative tasks)
