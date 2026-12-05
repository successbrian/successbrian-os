# training_state.json Format and Interpretation

## File Format

The `training_state.json` file may appear with line prefixes when read via certain tools:

```
1|{
2|  "step": 599,
3|  "epoch": 0.0045871559633027525,
4|  "loss": 1.0514376163482666,
5|  "timestamp": "2026-07-10T03:27:22Z"
6|}
```

The `N|` prefix is a line-number delimiter added by some file readers - the actual JSON content is between the `|` characters.

## Parsing the File

```bash
# Strip line prefixes and parse
cat training_state.json | sed 's/^[0-9]*|//' | jq '.'

# Or extract values directly
STEP=$(cat training_state.json | sed 's/^[0-9]*|//' | jq -r '.step')
EPOCH=$(cat training_state.json | sed 's/^[0-9]*|//' | jq -r '.epoch')
LOSS=$(cat training_state.json | sed 's/^[0-9]*|//' | jq -r '.loss')
```

## Field Meanings

| Field | Description |
|-------|-------------|
| step | Current global step (checkpoint count) |
| epoch | Fractional epoch (0.0 = start, 1.0 = complete) |
| loss | Current training loss value |
| timestamp | When this file was last updated |

## Cross-Reference with Checkpoints

**Important**: This file may show a step HIGHER than the latest saved checkpoint:
- Steps are logged every `logging_steps` (often every step)
- Checkpoints are saved every `save_steps` (often every 15 steps)
- An interruption between log and save loses steps

**Always check both:**
```bash
# Current state file
cat training_state.json | sed 's/^[0-9]*|//' | jq '.step'

# Latest checkpoint
ls -td checkpoint-*/ | head -1 | xargs -I{} jq '.global_step' {}/trainer_state.json
```