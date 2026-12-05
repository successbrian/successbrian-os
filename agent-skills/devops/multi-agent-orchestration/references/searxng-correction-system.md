# SearXNG Correction System Pattern

## Overview

Teacher-Student correction feedback loop implemented in `corrections.py` to improve Qwen 2.5 extraction accuracy.

## Architecture

**Table:** `searxng_corrections`
- `term` — The bad value detected
- `correct_type` — Classification: person_false_positive, business_false_positive, name_correction, qwen36_review
- `bad_output` — What Qwen produced incorrectly
- `correct_output` — What the correct output should be
- `suggested_name` — Corrected name if applicable
- `applied` — Boolean flag, set to true after correction is used

## Usage Pattern

1. **Meghan's consume_raw.py** loads corrections at start of each batch
2. **Filter** — `is_false_person(content)` and `is_false_business(content)` check for known bad patterns
3. **Correct** — `correct_name(bad_name)` returns the fixed name
4. **Mark applied** — After using a correction, call `mark_applied([ids])`

## Example Corrections Found

- "Our" → person_false_positive (from Cambridge Dictionary pages)
- "Contact Our Staff" → person_false_positive
- Brand/company names that Qwen incorrectly identified as persons

## Benefits

- Reduces false positives in extraction
- Improves name extraction accuracy
- No model retraining needed — corrections applied in real-time
- Feedback loop: Corrections can be added based on Qwen 3.6 review of 25% of results