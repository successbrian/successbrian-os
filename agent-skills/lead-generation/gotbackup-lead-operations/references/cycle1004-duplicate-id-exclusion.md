# Cycle #1004 — Duplicate-ID Exclusion During Rebuild

## Problem
After appending 10 new leads to `leads-found.md`, verification failed with duplicate IDs. The 10 newly added IDs each appeared twice in the file.

## Root Cause
The rebuild logic deduplicated old rows by ID, but `unique_rows` still contained the old occurrences of the new IDs. When `new_leads` were concatenated, those IDs existed in both `unique_rows` and `new_leads`.

## Fix
Before deduplicating old rows, exclude any IDs that are about to be added in the new batch. Build `new_lead_ids` first, then skip those PIDs during the old-content dedup pass.

## Verification
- Final file: 2,378 unique IDs
- Header/footer count: 1 each
- All new lead IDs present
