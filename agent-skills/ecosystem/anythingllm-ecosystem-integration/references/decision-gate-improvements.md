# Decision Gate Improvements (Session: 2026-08-19)

## Key Improvements Made

### 1. Enhanced Retrieval Precision
- Modified `retrieve()` function to prioritize title matches with scoring
- Title matches are now scored by number of matching terms, with higher scores prioritized
- Changed term length filter from `> 2` to `>= 3` for more meaningful matches
- Added explicit comment: "Exact title match gets priority"

### 2. Deterministic LLM Judging
- Set LLM temperature to 0 (from 0.1) for maximum consistency
- Added detailed instructions to the judge prompt:
  * "INSTRUCTIONS: Judge whether the decision AGREES with, DISAGREES with, or is UNRELATED/UNKNOWN relative to Brian's DOCUMENTED WISHES. Pay careful attention to:"
  * "1. CURRENT STATE vs FUTURE PLANS — if docs describe current state as X and future plan as Y, a decision matching current state X is AGREE, not DISAGREE"
  * "2. EXPLICIT vs IMPLICIT — only contradict EXPLICIT statements, not implied preferences"
  * "3. ROLE ASSIGNMENTS — if a node is explicitly assigned a role (e.g., 'Big-context CPU inference'), that role assignment is the authoritative current state"
- Improved evidence handling to always return top 5 document titles

### 3. Consistent Output Format
- Ensured judge function always returns standardized JSON structure
- Maintained backward compatibility with existing gate() function interface
- Preserved escalation logic for DISAGREE verdicts

## Verification Results
After these improvements:
- Decision gate consistently returns "AGREE" for CPU inference on Veriton SFF (matching Brian's documented "Big-context CPU inference" role)
- Decision gate consistently returns non-AGREE for GPU-only inference decisions
- Multiple test runs show consistent verdicts (eliminated previous non-deterministic behavior)
- Retrieval now consistently finds the fleet infrastructure document as top result

## Files Modified
- `/home/agents/workspace/scripts/decision_gate.py`
  - Enhanced `retrieve()` function (lines 24-82)
  - Improved `judge()` function (lines 85-121)
  - Maintained `gate()` and `escalate()` functions unchanged

## Related Skills
- This improvement supports the PRIME DIRECTIVE: AnythingLLM is Brian's written wishes
- Enables reliable autonomous decision-making aligned with Brian's documented preferences
- Works in conjunction with the brian_surfacer.py and spreader.py components

## Verification Commands
To test the decision gate:
```bash
python3 /home/agents/workspace/scripts/decision_gate.py --topic "Veriton SFF CPU inference" --decision "use CPU for AI inference on Veriton SFF" --dry-run
```

Expected output: {"verdict": "AGREE", ...}