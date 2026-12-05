#!/usr/bin/env python3
"""
provider_fallback.py - Provider fallback chain with exhaustion tracking.

Queries Hermes auth status (text output) and rotates through provider chain on 402/429/exhaustion.
"""

import subprocess
import re
import time
import os
from typing import List, Optional, Dict
from dataclasses import dataclass
from enum import Enum


# Aug 28 fix: Wrapper for subprocess.run that ensures env is always passed
# This is needed because the runner is called from contexts where env may not be set
_original_subprocess_run = subprocess.run

def _subprocess_run_with_env(*args, **kwargs):
    """Wrapper that ensures env is always passed to subprocess.run."""
    if 'env' not in kwargs:
        kwargs['env'] = os.environ.copy()
    return _original_subprocess_run(*args, **kwargs)


# Monkey-patch subprocess module to use our wrapper
subprocess.run = _subprocess_run_with_env


class ProviderStatus(Enum):
    HEALTHY = "healthy"
    RATE_LIMITED = "rate_limited"  # 429
    EXHAUSTED = "exhausted"        # 402 or auth shows exhausted
    ERROR = "error"
    UNKNOWN = "unknown"


@dataclass
class ProviderConfig:
    name: str
    provider: str      # as seen in `hermes --provider` (e.g., "kilocode", "openrouter", "deepseek", "gemini", "groq")
    model: str         # model name passed to -m
    cost_per_1k_in: float = 0.0
    cost_per_1k_out: float = 0.0
    free: bool = False


# Provider fallback chain - ordered by preference
# Aug 28: Reordered to put working Gemini first (DeepSeek exhausted, KiloCode rate-limited, OpenRouter has placeholder key)
# Provider names MUST match what `hermes --provider` accepts (not auth labels)
PROVIDER_CHAIN = [
    # Primary: Gemini (only currently working provider with valid key)
    ProviderConfig("gemini-flash", "gemini", "gemini-2.5-flash", free=True),

    # KiloCode (currently rate-limited but will recover)
    ProviderConfig("kilocode-nemotron", "kilocode", "nvidia/nemotron-3-ultra-550b-a55b:free", free=True),
    ProviderConfig("kilocode-poolside", "kilocode", "poolside/laguna-m.1:free", free=True),

    # OpenRouter (placeholder key in .env - will be marked exhausted by parse_auth_text)
    ProviderConfig("openrouter-gemini-flash", "openrouter", "google/gemini-2.5-flash:free", free=True),
    ProviderConfig("openrouter-llama", "openrouter", "meta-llama/llama-3.1-8b-instruct:free", free=True),
    ProviderConfig("openrouter-qwen", "openrouter", "qwen/qwen2.5-72b-instruct:free", free=True),

    # DeepSeek (credentials exhausted per auth)
    ProviderConfig("deepseek-chat", "deepseek", "deepseek-chat", cost_per_1k_in=0.14, cost_per_1k_out=0.28),
    ProviderConfig("deepseek-coder", "deepseek", "deepseek-coder", cost_per_1k_in=0.14, cost_per_1k_out=0.28),

    # NOTE: Groq removed Aug 28 - hermes CLI doesn't recognize "groq" provider, causes hangs
    # ProviderConfig("groq-llama", "groq", "llama-3.3-70b-versatile", free=True),
]


# Cache for auth status
_auth_cache: Dict[str, ProviderStatus] = {}
_cache_time = 0
CACHE_TTL = 300  # 5 minutes


def get_hermes_auth_status(profile: str = "altair") -> Dict[str, Dict]:
    """
    Run `hermes auth list --profile <profile>` and parse TEXT output.

    Returns dict: {provider_name: {"status": str, "credentials": list, "cred_count": int}}
    """
    import os as _os
    # Aug 28 fix: load API keys from .env files before calling hermes
    for _env_path in [_os.path.expanduser("~/.hermes/.env"),
                       _os.path.expanduser(f"~/.hermes/profiles/{profile}/.env")]:
        if _os.path.exists(_env_path):
            try:
                with open(_env_path) as _f:
                    for _line in _f:
                        _line = _line.strip()
                        if _line and not _line.startswith('#') and '=' in _line:
                            _k, _v = _line.split('=', 1)
                            if _v and _v.strip() and 'PUT_YOUR' not in _v:
                                _os.environ[_k] = _v.strip()
            except Exception:
                pass

    try:
        result = subprocess.run(
            ["hermes", "auth", "list", "--profile", profile],
            capture_output=True, text=True, timeout=10,
            env=_os.environ.copy()
        )
        if result.returncode != 0:
            return {}
        return parse_auth_text(result.stdout.strip())
    except Exception:
        return {}


def parse_auth_text(output: str) -> Dict[str, Dict]:
    """
    Parse `hermes auth list` text output.

    Example:
      custom:deepseek (1 credentials):
        #1  api-key-2            api_key manual ←

      deepseek (1 credentials):
        #1  DEEPSEEK_API_KEY     api_key env:DEEPSEEK_API_KEY exhausted invalid_request_error (402) (32m 8s left)

      kilocode (1 credentials):
        #1  KILOCODE_API_KEY     api_key env:KILOCODE_API_KEY ←
    """
    import os
    providers = {}
    current_provider = None

    for line in output.split('\n'):
        line = line.rstrip()
        if not line:
            continue

        # Provider header: "provider_name (N credentials):"
        match = re.match(r'^(.+?)\s+\((\d+)\s+credentials?\):', line)
        if match:
            current_provider = match.group(1).strip()
            cred_count = int(match.group(2))
            providers[current_provider] = {"status": "unknown", "credentials": [], "cred_count": cred_count}
            continue

        # Credential line: "  #1  NAME  TYPE  DETAILS [STATUS]"
        if current_provider and line.strip().startswith('#'):
            parts = line.strip().split()
            if len(parts) >= 4:
                cred_name = parts[1]
                cred_type = parts[2]
                # Check for exhaustion markers
                status = "healthy"
                full_line = line.strip().lower()
                if "exhausted" in full_line or "invalid_request_error" in full_line or "(402)" in full_line:
                    status = "exhausted"
                elif "rate_limit" in full_line or "(429)" in full_line:
                    status = "rate_limited"
                elif "error" in full_line:
                    status = "error"

                providers[current_provider]["credentials"].append({
                    "name": cred_name,
                    "type": cred_type,
                    "status": status
                })
                # Use most severe status across all credentials
                if status == "exhausted":
                    providers[current_provider]["status"] = "exhausted"
                elif status == "rate_limited" and providers[current_provider]["status"] not in ("exhausted",):
                    providers[current_provider]["status"] = "rate_limited"
                elif status == "error" and providers[current_provider]["status"] == "healthy":
                    providers[current_provider]["status"] = "error"

    # Aug 28 fix: check for placeholder/empty API keys that auth list can't detect
    for provider_name in list(providers.keys()):
        key_var = f"{provider_name.upper()}_API_KEY"
        key_val = os.environ.get(key_var, "")
        if not key_val or "PUT_YOUR" in key_val or key_val.startswith("<") or len(key_val) < 20:
            providers[provider_name]["status"] = "exhausted"

    return providers


def check_provider_exhaustion(profile: str = "altair") -> Dict[str, ProviderStatus]:
    """Check all providers in chain for exhaustion status."""
    global _auth_cache, _cache_time

    now = time.time()
    if now - _cache_time < CACHE_TTL and _auth_cache:
        return _auth_cache

    auth_data = get_hermes_auth_status(profile)
    status_map = {}

    for provider in PROVIDER_CHAIN:
        # Match by CLI provider name (not auth label)
        auth_entry = auth_data.get(provider.provider)
        if auth_entry:
            status_str = auth_entry.get("status", "unknown").lower()
            if status_str == "exhausted":
                status_map[provider.name] = ProviderStatus.EXHAUSTED
            elif status_str == "rate_limited":
                status_map[provider.name] = ProviderStatus.RATE_LIMITED
            elif status_str == "error":
                status_map[provider.name] = ProviderStatus.ERROR
            else:
                status_map[provider.name] = ProviderStatus.HEALTHY
        else:
            status_map[provider.name] = ProviderStatus.UNKNOWN

    _auth_cache = status_map
    _cache_time = now
    return status_map


def get_next_available_provider(profile: str = "altair",
                                 exclude: List[str] = None,
                                 require_free: bool = False) -> Optional[ProviderConfig]:
    """Get next healthy provider in chain."""
    statuses = check_provider_exhaustion(profile)
    exclude = exclude or []

    for provider in PROVIDER_CHAIN:
        if provider.name in exclude:
            continue
        if require_free and not provider.free:
            continue

        status = statuses.get(provider.name, ProviderStatus.UNKNOWN)
        # Aug 28 fix: UNKNOWN status is treated as not available (previously treated as healthy,
        # which caused hangs on providers that aren't actually configured like "groq")
        if status == ProviderStatus.HEALTHY:
            return provider

    return None


def call_hermes_with_fallback(prompt: str,
                               system: str = "",
                               profile: str = "altair",
                               max_tokens: int = 4000,
                               temperature: float = 0.7,
                               excluded_providers: List[str] = None) -> Dict:
    """
    Call Hermes with provider fallback chain.

    Returns: {"output": str, "provider_used": str, "tokens_in": int, "tokens_out": int, "cost": float, "error": str|None}
    """
    excluded = excluded_providers or []
    max_attempts = len(PROVIDER_CHAIN)

    for attempt in range(max_attempts):
        provider = get_next_available_provider(profile, excluded)
        if not provider:
            return {"output": "", "provider_used": None, "error": "All providers exhausted", "tokens_in": 0, "tokens_out": 0, "cost": 0.0}

        # Aug 28 fix: --system flag is not supported by hermes CLI
        # We need to either: (1) use hermes chat -q and skip system, or (2) put system in prompt
        # Using chat -q mode is cleaner. But for backward compat, we keep -z and put system in prompt.
        full_prompt = prompt
        if system:
            full_prompt = f"{system}\n\n---\n\n{prompt}"

        cmd = [
            "hermes", "chat", "-q", full_prompt,
            "--model", provider.model,
            "--provider", provider.provider,
            "--profile", profile,
            "--quiet",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env=os.environ.copy())

            if result.returncode == 0:
                output = result.stdout.strip()
                if output:
                    # Rough token estimation
                    tokens_in = len((system + prompt).split()) * 1.3
                    tokens_out = len(output.split()) * 1.3
                    cost = (tokens_in/1000 * provider.cost_per_1k_in) + (tokens_out/1000 * provider.cost_per_1k_out)

                    return {
                        "output": output,
                        "provider_used": provider.name,
                        "tokens_in": int(tokens_in),
                        "tokens_out": int(tokens_out),
                        "cost": round(cost, 6),
                        "error": None
                    }

            # Check for specific error codes in stderr
            stderr = result.stderr.lower()
            if "402" in stderr or "exhausted" in stderr or "insufficient" in stderr:
                excluded.append(provider.name)
                _auth_cache[provider.name] = ProviderStatus.EXHAUSTED
                continue
            elif "429" in stderr or "rate limit" in stderr:
                excluded.append(provider.name)
                _auth_cache[provider.name] = ProviderStatus.RATE_LIMITED
                time.sleep(2)  # Brief backoff
                continue
            else:
                # Other error - try next provider
                excluded.append(provider.name)
                _auth_cache[provider.name] = ProviderStatus.ERROR
                continue

        except subprocess.TimeoutExpired:
            excluded.append(provider.name)
            continue
        except Exception as e:
            excluded.append(provider.name)
            continue

    return {"output": "", "provider_used": None, "error": "All providers failed", "tokens_in": 0, "tokens_out": 0, "cost": 0.0}


def estimate_cost(prompt: str, system: str, provider: ProviderConfig) -> float:
    """Estimate cost for a prompt with given provider."""
    tokens_in = len((system + prompt).split()) * 1.3
    tokens_out = 500  # Assume ~500 output tokens for deliberation
    return (tokens_in/1000 * provider.cost_per_1k_in) + (tokens_out/1000 * provider.cost_per_1k_out)


if __name__ == "__main__":
    # Test
    import sys
    statuses = check_provider_exhaustion()
    for p in PROVIDER_CHAIN:
        s = statuses.get(p.name, ProviderStatus.UNKNOWN)
        print(f"{p.name:30s} {p.provider:18s} {p.model:45s} {s.value}")

    if len(sys.argv) > 1:
        test_prompt = " ".join(sys.argv[1:])
        result = call_hermes_with_fallback(test_prompt, max_tokens=100)
        print(f"\nResult: {result['provider_used']} - {result['error'] or 'OK'}")
        print(f"Cost: ${result['cost']:.6f}")
        print(f"Output: {result['output'][:200]}")