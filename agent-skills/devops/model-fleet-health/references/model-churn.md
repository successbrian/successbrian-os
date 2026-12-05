# Model Churn Log — Documenting API Removals

Track which models disappear from the KiloCode free API so future health checks can distinguish "model removed" from transient errors.

## Confirmed Removed (as of Sep 16, 2026)

| Model | Gone From | Last Seen | Replacement |
|-------|-----------|-----------|-------------|
| minimax/minimax-m3:free | Sep 16 2026 | Aug 26 2026 sync | minimax/minimax-m2.7:free (also now gone) |
| minimax/minimax-m2.7:free | Sep 16 2026 | Aug 26 2026 sync | Stepfun/step-3.7-flash:free (BAD_RESPONSE) |
| thinkingmachines/inkling:free | Sep 16 2026 | Aug 22 2026 | thinkingmachines/inkling-small:free (CHECK) |
| kwaipilot/kat-coder-pro-v2.5:free | Jul 24-27 2026 | Jul 27 2026 | cohere/north-mini-code:free (EXCEPTION) |
| tencent/hy3:free | Aug 31 2026 | Aug 27 2026 | No confirmed replacement |
| inclusionai/ling-3.0-tiny:free | Aug 13 2026 | Aug 12 2026 | No confirmed replacement |
| z-ai/glm-5.2:free | Aug 19 2026 | Aug 18 2026 | No confirmed replacement |
| poolside/laguna-m.1:free | Aug 2026 | Jul 2026 | poolside/laguna-s-2.1:free (CHECK) |

## Volatile — May Disappear Without Notice
- nvidia/nemotron-3-ultra-550b-a55b:free — currently BAD_RESPONSE (unreliable)
- nvidia/nemotron-3-super-120b-a12b:free — currently BAD_RESPONSE (unreliable)
- stepfun/step-3.7-flash:free — currently BAD_RESPONSE

## Credit Exhausted (402) — Recurring
- kilo-auto/balanced — returns 402 consistently since Sep 16 2026
- kilo-auto/efficient — returns 402 consistently since Sep 16 2026
- kilo-auto/frontier — returns 402 consistently since Sep 16 2026
