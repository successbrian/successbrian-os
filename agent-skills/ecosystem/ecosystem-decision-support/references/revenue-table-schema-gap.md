# Revenue Table Schema Gap (Sep 19 2026)

## Problem
The analysis engine initially queried ecosystem.revenue (cross-schema reference) which FAILS with ERROR: relation does not exist

## Root Cause
Ecosystem.revenue is not a valid cross-schema reference. Revenue data lives in public.revenue_events and public.revenue_velocity in ecosystem_central. Both have 0 rows as of Sep 19.

## Solution
Query public.revenue_events and public.revenue_velocity directly in ecosystem_central.

## Verification
Ad-hoc script (scripts/verify-ecosystem-analysis.py) checks both - ALL PASS 13/13.