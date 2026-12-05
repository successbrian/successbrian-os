# training_state.json Staleness Pattern (Jul 10, 2026)

## Observed Behavior
When `--no_log_to_db` is passed to training, the trainer DOES NOT update `training_state.json` during training. It retains stale data from the checkpoint load.

## Detection
- `training_state.json` mtime is hours old (Jul 9 21:29) while process runs (Jul 10 07:32)
- Process shows high CPU (409%) and high memory (26GB RSS)
- Librarian alert triggers based on stale state, not actual process

## Cross-check Required
Always verify process existence and resources BEFORE trusting librarian alerts about training status.