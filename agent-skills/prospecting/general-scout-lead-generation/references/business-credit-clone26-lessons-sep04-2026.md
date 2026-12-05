# Business Credit Scout - clone26 Parsing Lessons (Sep 4 2026)

## Session Context
Ran scout_credit_clone26.py seeking 5-10 business credit prospects from owner-operator SMB verticals.
Script returned 0 inserts despite processing repositories.

## Problem Identified
parse_name() function in clone scripts fails on:
- Single-name git authors (e.g. "Anbu")
- Email locals containing numbers (e.g. "anbu37377@gmail.com")

## Failure Mechanism
1. Name parsing: Single word → 0 valid parts after NON_NAMES filter (need ≥2)
2. Email fallback: "anbu37377" split by [._-] → ["anbu37377"] → contains digits → rejected

## Successful Alternative Approach
Manual inspection of specific repositories revealed:
- Later commits with proper 2-part names (e.g. "Iraklis Irakleous")
- Valid personal email formats in commit history
- Repository descriptions indicating owner-operator context

## Prospects Manually Verified & Inserted
From clone26 repository list:
1. Iraklis Irakleous <iraklisau@hotmail.com> (Iraklis2001/foto-moments-web)
2. Njabulo M <njabulo.m@agrigateone.com> (MpiloMario/Catering-Company-Website)
3. Celia Chandler <celiachander@gmail.com> (Pawsome-Pals/dogwalking-website)
4. Kaviyan Gandhi <kiyagandhi7@gmail.com> (9080959266/Memzaa)
5. Nareromuana <nareromuwana@gmail.com> (Romuwana/thilten-enterprises)

## Recommendations for Improvement
1. Enhance parse_name to handle single-name cases with numeric email locals
2. Add multi-commit scanning for better name/email discovery
3. Implement manual spot-check for zero-yield repositories
4. Validate parsed names for plausibility as personal names

## Key Insight
Solo-dev owner-operator repos often have early commits with handles/numeric emails,
while real business owner identity appears in later commit history as projects mature.