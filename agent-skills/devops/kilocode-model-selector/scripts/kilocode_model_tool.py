#!/usr/bin/env python3
"""
KiloCode Model Selector Tool — for agents to manage gateway models
"""
import json
import os
from pathlib import Path

CONFIG_FILE = Path("/home/agents/workspace/config/kilocode-gateway.json")

def load_config():
    if not CONFIG_FILE.exists():
        return None
    return json.loads(CONFIG_FILE.read_text())

def save_config(config):
    CONFIG_FILE.write_text(json.dumps(config, indent=2))

def is_text_llm(model):
    """Filter to only text-to-text LLMs"""
    model_id = model['id'].lower()
    name = model.get('name', '').lower()
    
    exclude_terms = [
        'lyria', 'audio', 'music', 'tts', 'speech',
        'image', 'vision', 'visual', 'diffusion', 'dall-e', 'midjourney', 'stable-diffusion',
        'content-safety', 'safety', 'guardrail', 'moderation',
        'router', 'auto/free', 'openrouter',
        'embedding', 'embed', 'rerank',
        'whisper', 'transcribe',
        'clip',
    ]
    
    for term in exclude_terms:
        if term in model_id or term in name:
            return False
    
    arch = model.get('architecture', {})
    modality = arch.get('modality', '')
    input_modalities = arch.get('input_modalities', [])
    output_modalities = arch.get('output_modalities', [])
    
    if modality != 'text->text':
        return False
    if 'text' not in input_modalities or 'text' not in output_modalities:
        return False
    
    return True

def kilocode_model_list(free_only: bool = True) -> str:
    """List available KiloCode gateway models."""
    config = load_config()
    if not config:
        return json.dumps({"error": "Config not found. Run sync first."})
    
    models = config.get('free_models' if free_only else 'paid_models', [])
    models = [m for m in models if is_text_llm(m)]
    
    if not models:
        return json.dumps({"error": "No models found", "count": 0})
    
    current = config.get('model_aliases', {}).get('current', 'unknown')
    
    result = []
    for m in models:
        result.append({
            "id": m['id'],
            "name": m.get('name', m['id']),
            "context_length": m.get('context_length'),
            "max_completion_tokens": m.get('max_completion_tokens'),
            "is_current": m['id'] == current
        })
    
    return json.dumps({
        "models": result,
        "count": len(result),
        "current": current,
        "type": "free" if free_only else "paid"
    })

def kilocode_model_current() -> str:
    """Get the currently active KiloCode model."""
    config = load_config()
    if not config:
        return json.dumps({"error": "Config not found"})
    
    current = config.get('model_aliases', {}).get('current', 'unknown')
    primary = config.get('primary_model', 'none')
    fallback = config.get('fallback_model', 'none')
    funded = config.get('deepseek_funded', False)
    
    return json.dumps({
        "current": current,
        "primary": primary,
        "primary_funded": funded,
        "fallback": fallback,
        "auto_free_router": config.get('auto_free_router', 'kilo-auto/free'),
        "last_sync": config.get('updated_at_ct', 'unknown')
    })

def kilocode_model_use(model_id: str) -> str:
    """Switch the active KiloCode model."""
    config = load_config()
    if not config:
        return json.dumps({"error": "Config not found"})
    
    aliases = config.get('model_aliases', {})
    target = aliases.get(model_id, model_id)
    
    free_ids = {m['id'] for m in config.get('free_models', []) if is_text_llm(m)}
    primary = config.get('primary_model')
    funded = config.get('deepseek_funded', False)
    
    if target not in free_ids and not (funded and target == primary):
        return json.dumps({
            "error": f"Model '{target}' not available",
            "available_free": list(free_ids),
            "primary_if_funded": primary if funded else None
        })
    
    aliases['current'] = target
    config['model_aliases'] = aliases
    save_config(config)
    
    return json.dumps({
        "success": True,
        "model": target,
        "message": f"Active model set to {target}"
    })

def kilocode_model_status() -> str:
    """Get full KiloCode gateway status."""
    config = load_config()
    if not config:
        return json.dumps({"error": "Config not found"})
    
    current = config.get('model_aliases', {}).get('current', 'unknown')
    free_models = [m for m in config.get('free_models', []) if is_text_llm(m)]
    
    return json.dumps({
        "config_file": str(CONFIG_FILE),
        "last_sync_ct": config.get('updated_at_ct', 'unknown'),
        "deepseek_funded": config.get('deepseek_funded', False),
        "current_model": current,
        "primary_model": config.get('primary_model'),
        "fallback_model": config.get('fallback_model'),
        "auto_free_router": config.get('auto_free_router'),
        "free_count": len(free_models),
        "paid_count": len([m for m in config.get('paid_models', []) if is_text_llm(m)]),
        "free_models": [{"id": m['id'], "name": m.get('name', m['id']), "current": m['id'] == current} for m in free_models],
        "aliases": config.get('model_aliases', {})
    })

def kilocode_model_sync() -> str:
    """Trigger a model list sync from KiloCode API."""
    import subprocess
    result = subprocess.run([
        'python3', '/home/agents/workspace/scripts/kilocode-model-sync.py'
    ], capture_output=True, text=True, timeout=60)
    
    if result.returncode != 0:
        return json.dumps({"error": f"Sync failed: {result.stderr}"})
    
    return kilocode_model_status()


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python3 kilocode_model_tool.py <tool_name> [json_args]")
        sys.exit(1)
    
    tool = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    
    handlers = {
        "kilocode_model_list": kilocode_model_list,
        "kilocode_model_current": kilocode_model_current,
        "kilocode_model_use": kilocode_model_use,
        "kilocode_model_status": kilocode_model_status,
        "kilocode_model_sync": kilocode_model_sync,
    }
    
    if tool in handlers:
        print(handlers[tool](**args))
    else:
        print(json.dumps({"error": f"Unknown tool: {tool}"}))