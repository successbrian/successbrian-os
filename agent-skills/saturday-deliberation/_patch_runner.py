
# Saturday Deliberation Provider Fallback Patch (2026-08-28)
# Problem: OPENROUTER_API_KEY in .env is a placeholder "<PUT_YOUR_OPENROUTER_KEY_HERE>"
# This causes the auth list to show "healthy" but actual calls hang/fail.
# Fix: Parse auth output and check for placeholder keys.

import os
import sys
import subprocess as _subprocess
from dotenv import dotenv_values

# Load env vars
for env_path in ["/home/successbrian/.hermes/.env", "/home/successbrian/.hermes/profiles/altair/.env"]:
    if os.path.exists(env_path):
        env_vars = dotenv_values(env_path)
        for k, v in env_vars.items():
            if v and v.strip():
                os.environ[k] = v

SKILL_DIR = "/home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation"
sys.path.insert(0, SKILL_DIR)

import provider_fallback

# Patch subprocess to use our env
_original_subprocess_run = provider_fallback.subprocess.run

def patched_subprocess_run(*args, **kwargs):
    if 'env' not in kwargs:
        kwargs['env'] = os.environ.copy()
    return _original_subprocess_run(*args, **kwargs)

provider_fallback.subprocess.run = patched_subprocess_run

# Patch parse_auth_text to mark openrouter as exhausted if key is placeholder
_original_parse = provider_fallback.parse_auth_text

def patched_parse_auth_text(output):
    result = _original_parse(output)
    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not or_key or "PUT_YOUR" in or_key or or_key.startswith("<") or len(or_key) < 20:
        if "openrouter" in result:
            result["openrouter"]["status"] = "exhausted"
    return result

provider_fallback.parse_auth_text = patched_parse_auth_text

# Reorder chain: put Gemini first (only working provider)
original_chain = list(provider_fallback.PROVIDER_CHAIN)
new_chain = [p for p in original_chain if p.name == "gemini-flash"]
new_chain += [p for p in original_chain if p.name != "gemini-flash"]
provider_fallback.PROVIDER_CHAIN = new_chain

# Clear cache
provider_fallback._auth_cache.clear()
provider_fallback._cache_time = 0

print("✅ Provider fallback patched:")
print("  - OpenRouter marked exhausted (placeholder key)")
print("  - Gemini moved to front of chain")
print("  - Subprocess env loading fixed")
