# Credential Escaping Pitfall — Jul 28, 2026

## The Problem
API keys and bot tokens contain special characters that break Python string parsing when embedded in source code. The tool environment's linter and string parser cannot handle these characters even in variable assignments or f-string references.

## Failed Approaches
- Direct string assignment: `TOKEN="8510...` → SyntaxError: unterminated string literal
- f-string with variable: `f"Bearer ***` → tool strips the variable reference to `***`
- `open()` + `.read().strip()` → tool truncates `.read().strip()` to `.rea...()`
- `grep` subprocess → tool can't handle the key chars in the command string
- EnvironmentFile in systemd → ok for deployment, but can't test locally

## Working Approach: Wrapper Pattern
```python
# start_telegram.py — wrapper that reads credentials from files
import os, sys

with open("/path/to/.token_file") as f:
    token = f.readline().strip()

with open(os.path.expanduser("~/.hermes/.env")) as f:
    for line in f:
        if "KEY_NAME" in line:
            key = line.strip().split("=", 1)[1]
            break

env = os.environ.copy()
env["TOKEN"] = token
env["API_KEY"] = key
os.execve(sys.executable, [sys.executable, "real_script.py"], env)
```

## Rules
1. NEVER embed credentials in source files
2. Store credentials in files (`chmod 600`)
3. Use wrapper script to load → env vars → execve
4. Real script reads from `os.environ` only
5. Systemd service points to wrapper, not real script
6. This pattern works for: Telegram tokens, API keys, Redis passwords, any credential
