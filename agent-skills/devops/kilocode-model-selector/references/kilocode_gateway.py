"""
KiloCode Gateway Client — Python module for agents to use unified model config
"""
import json
import os
from pathlib import Path
from typing import Optional, Dict, Any

CONFIG_FILE = Path("/home/agents/workspace/config/kilocode-gateway.json")

def get_gateway_config() -> Optional[Dict[str, Any]]:
    """Load the shared gateway config"""
    if not CONFIG_FILE.exists():
        return None
    return json.loads(CONFIG_FILE.read_text())

def get_current_model() -> str:
    """Get the current active model ID"""
    config = get_gateway_config()
    if not config:
        return "nvidia/nemotron-3-ultra-550b-a55b:free"  # default
    return config.get('model_aliases', {}).get('current', 'nvidia/nemotron-3-ultra-550b-a55b:free')

def get_primary_model() -> str:
    """Get primary model (DeepSeek Pro v4 if funded)"""
    config = get_gateway_config()
    if not config:
        return "deepseek/deepseek-v4-pro"
    return config.get('primary_model', 'deepseek/deepseek-v4-pro')

def get_fallback_model() -> str:
    """Get fallback model"""
    config = get_gateway_config()
    if not config:
        return "nvidia/nemotron-3-ultra-550b-a55b:free"
    return config.get('fallback_model', 'nvidia/nemotron-3-ultra-550b-a55b:free')

def is_deepseek_funded() -> bool:
    """Check if DeepSeek API has funding"""
    config = get_gateway_config()
    if not config:
        return True
    return config.get('deepseek_funded', True)

def get_active_model() -> str:
    """
    Get the model that should be used right now based on funding status.
    Returns primary if funded, otherwise fallback.
    """
    if is_deepseek_funded():
        return get_primary_model()
    return get_fallback_model()

def get_free_models() -> list:
    """Get list of free models"""
    config = get_gateway_config()
    if not config:
        return []
    return config.get('free_models', [])

def get_kilocode_api_key() -> str:
    """Get KiloCode API key from dealdsk profile"""
    env_path = Path("/home/successbrian/.hermes/profiles/dealdsk/.env")
    if env_path.exists():
        for line in env_path.read_text().split('\n'):
            if line.startswith('KILOCODE_API_KEY='):
                return line.split('=', 1)[1].strip()
    return os.getenv('KILOCODE_API_KEY', '')

def get_kilocode_base_url() -> str:
    """Get KiloCode gateway base URL"""
    return "https://api.kilo.ai/api/gateway"

def get_model_display_name(model_id: str) -> str:
    """Get human-readable name for a model ID"""
    config = get_gateway_config()
    if not config:
        return model_id
    
    for m in config.get('free_models', []) + config.get('paid_models', []):
        if m['id'] == model_id:
            return m.get('name', model_id)
    
    # Check aliases
    aliases = config.get('model_aliases', {})
    for alias, target in aliases.items():
        if target == model_id:
            return alias
    
    return model_id

def resolve_alias(alias: str) -> str:
    """Resolve a model alias to full model ID"""
    config = get_gateway_config()
    if not config:
        return alias
    return config.get('model_aliases', {}).get(alias, alias)

# Example usage for agents:
"""
from kilocode_gateway import get_active_model, get_kilocode_api_key, get_kilocode_base_url

# In your agent's model config:
MODEL = get_active_model()
API_KEY = get_kilocode_api_key()
BASE_URL = get_kilocode_base_url()

# For OpenAI-compatible client:
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)
response = client.chat.completions.create(
    model=MODEL,
    messages=[...]
)
"""