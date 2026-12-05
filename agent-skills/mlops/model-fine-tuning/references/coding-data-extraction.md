# Coding Data Extraction — Cross-Agent

Extracts coding-specific training examples from ALL agents on the machine: Hermes profiles (state.db + session dumps) and OpenClaw agents.

## Script
`scripts/extract_coding_examples.py` — full extraction pipeline.

## What Gets Extracted
- Tool calls: terminal, patch, write_file, execute_code
- Code keywords in arguments: psql, python3, sed, awk, grep, ssh, pip install, systemctl, git, pgrep, SQL commands
- Filters out non-coding tools: read_file, search_files, browser_navigate

## Output Format
```json
{"text": "<|user|>\ninstruction\n<|end|>\n<|assistant|>\nresponse\n<|end|>", "source": "statedb:profile_name"}
```

## Production Numbers (Jun 17, 2026)
- 62 Hermes profiles scanned
- All OpenClaw agents scanned
- 10,693 raw coding examples found
- 3,329 after deduplication
- Primary source: state.db files (session dumps yielded duplicates)
- Output: `/tmp/qwen_coding_training.jsonl`

## Diagnostic Extraction (Lyra-Specific)
`scripts/extract_lyra_diagnostics.py` targets diagnostic patterns:
- Process checks: pgrep, ps, /proc, systemctl
- Log analysis: tail, grep, journalctl, cat /proc/PID/stack
- Error detection: exit codes, tracebacks, OOM, SIGKILL, SIGTERM
- Gateway health: alive/dead checks, heartbeat staleness
- Memory/stall: RSS, wchan, pipe blocking

Production: 1,182 raw → 614 deduplicated. Most overlapped with existing Lyra data.
Added 9 synthetic diagnostic pairs based on real failure patterns observed in the ecosystem.

## Data Files
After extraction, node-awareness pairs are injected (10 per dataset) and packages are built:
- `/tmp/qwen_coding_package.tar.gz` — 3,339 examples
- `/tmp/meghan_ceo_package.tar.gz` — 1,775 examples  
- `/tmp/lyra_package.tar.gz` — 647 examples
