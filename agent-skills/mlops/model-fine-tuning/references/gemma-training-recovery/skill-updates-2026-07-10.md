## Skill Updates Summary

### gemma-training-recovery (Updated)

Added two new support files based on today's monitoring session:

1. **references/training-state-json-format.md** - Documents the line-prefixed format of `training_state.json` files and how to parse them correctly

2. **scripts/verify_training_status.sh** - Comprehensive status check script that verifies:
   - Running processes across multiple naming patterns
   - Checkpoints in all known locations (v1, resilient, backup)
   - State file mtimes and steps
   - Watchdog log entries
   - Librarian alerts

Updated **references/stalled-training-detection-pattern.md** with:
   - Multi-location checkpoint discovery guidance
   - Watchdog log interpretation
   - Link to training-state-json-format.md

### Overlap Note

The `llm-training-resilience` skill covers general training resilience patterns. The `gemma-training-recovery` skill is specifically focused on Gemma 4 12B LoRA recovery patterns and has more granular details about PEFT-only checkpoints, CPU-only training, and this specific training pipeline. Both skills remain valuable - the former as general resilience framework, the latter as model-specific recovery guide.