## Updated Scripts Section (Jul 10, 2026)

Added `scripts/detect-exponential-slowdown.sh` for automated detection of exponential step slowdown pattern that predicts training crash.

This script monitors step time growth, compares to historical crash boundaries (step 598), and provides risk assessment for CPU training runs approaching critical thresholds.