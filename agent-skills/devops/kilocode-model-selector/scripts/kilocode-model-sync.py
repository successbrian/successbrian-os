#!/usr/bin/env python3
"""
Daily KiloCode Gateway Model Sync — Runs at 5am CT
Fetches models, filters to FREE text LLMs only, writes shared config.
"""
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

CONFIG_DIR = Path("/home/agents/workspace/config")
CONFIG_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = CONFIG_DIR / "kilocode-gateway.json"

KILOCODE_API = "https://api.kilo.ai/api/gateway/models"

# Exclude non-text-LLM models even if API marks them free
EXCLUDE_TERMS = [
    'lyria', 'audio', 'music', 'tts', 'speech',
    'image', 'vision', 'visual', 'diffusion', 'dall-e', 'midjourney', 'stable-diffusion',
    'content-safety', 'safety', 'guardrail', 'moderation',
    'router', 'auto/free', 'openrouter',
    'embedding', 'embed', 'rerank',
    'whisper', 'transcribe',
    'clip',
]

# Known free text LLM patterns
INCLUDE_PATTERNS = [
    ':free', 'nemotron', 'ling-', 'step-', 'kilo-auto',
    'openrouter/free', 'north-mini-code', 'kat-coder', 'laguna',
]

def load_kilocode_key():
    env_path = Path("/home/successbrian/.hermes/profiles/dealdsk/.env")
    if env_path.exists():
        for line in env_path.read_text().split('\n'):
            if line.startswith('KILOCODE_API_KEY='):
                return line.split('=', 1)[1].strip()
    return os.getenv('KILOCODE_API_KEY', '')

def fetch_models():
    key = load_kilocode_key()
    if not key:
        raise RuntimeError("No KILOCODE_API_KEY found")
    
    result = subprocess.run([
        'curl', '-s', '-H', f'Authorization: Bearer {key}',
        KILOCODE_API
    ], capture_output=True, text=True, timeout=30)
    
    if result.returncode != 0:
        raise RuntimeError(f"curl failed: {result.stderr}")
    
    return json.loads(result.stdout).get('data', [])

def is_text_llm(model):
    """Strict text LLM filter"""
    model_id = model['id'].lower()
    name = model.get('name', '').lower()
    
    # Exclude known non-text patterns
    for term in EXCLUDE_TERMS:
        if term in model_id or term in name:
            return False
    
    # Check architecture
    arch = model.get('architecture', {})
    modality = arch.get('modality', '')
    input_modalities = arch.get('input_modalities', [])
    output_modalities = arch.get('output_modalities', [])
    
    if modality != 'text->text':
        return False
    if 'text' not in input_modalities or 'text' not in output_modalities:
        return False
    
    return True

def is_free_text_llm(model):
    """Check if model is a free text LLM"""
    if not model.get('isFree', False):
        return False
    
    # Pricing must be $0
    pricing = model.get('pricing', {})
    try:
        if float(pricing.get('prompt', 0)) > 0 or float(pricing.get('completion', 0)) > 0:
            return False
    except (ValueError, TypeError):
        pass
    
    return is_text_llm(model)

def process_models(models):
    free_models = []
    paid_models = []
    
    for m in models:
        if not is_text_llm(m):
            continue
        
        model_info = {
            'id': m['id'],
            'name': m.get('name', m['id']),
            'context_length': m.get('context_length'),
            'max_completion_tokens': m.get('top_provider', {}).get('max_completion_tokens'),
            'is_free': True,
            'pricing': m.get('pricing', {}),
        }
        
        if is_free_text_llm(m):
            free_models.append(model_info)
        else:
            model_info['is_free'] = False
            paid_models.append(model_info)
    
    free_models.sort(key=lambda m: (-m['context_length'] or 0, m['name']))
    paid_models.sort(key=lambda m: (m['pricing'].get('prompt', 0), m['name']))
    
    return free_models, paid_models

def build_config(free_models, paid_models):
    deepseek_funded = os.getenv('DEEPSEEK_FUNDED', 'true').lower() == 'true'
    
    current_model = "nvidia/nemotron-3-ultra-550b-a55b:free"
    if CONFIG_FILE.exists():
        try:
            current_model = json.loads(CONFIG_FILE.read_text()).get('model_aliases', {}).get('current', current_model)
        except:
            pass
    
    return {
        'version': 1,
        'updated_at': datetime.now(timezone.utc).isoformat(),
        'updated_at_ct': datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %Z'),
        'deepseek_funded': deepseek_funded,
        'primary_model': 'deepseek/deepseek-v4-pro',
        'fallback_model': 'nvidia/nemotron-3-ultra-550b-a55b:free',
        'auto_free_router': 'kilo-auto/free',
        'free_models': free_models,
        'paid_models': paid_models,
        'model_aliases': {
            'deepseek-pro': 'deepseek/deepseek-v4-pro',
            'nemotron-ultra-free': 'nvidia/nemotron-3-ultra-550b-a55b:free',
            'nemotron-super-free': 'nvidia/nemotron-3-super-120b-a12b:free',
            'kilo-auto-free': 'kilo-auto/free',
            'ling-flash-free': 'inclusionai/ling-3.0-flash:free',
            'step-flash-free': 'stepfun/step-3.7-flash:free',
            'kat-coder-free': 'kwaipilot/kat-coder-pro-v2.5:free',
            'north-mini-code-free': 'cohere/north-mini-code:free',
            'laguna-s-free': 'poolside/laguna-s-2.1:free',
            'laguna-xs-free': 'poolside/laguna-xs-2.1:free',
            'laguna-m-free': 'poolside/laguna-m.1:free',
            'current': current_model,
        }
    }

def main():
    print(f"[{datetime.now().isoformat()}] Starting KiloCode model sync...")
    
    models = fetch_models()
    print(f"Total from API: {len(models)}")
    
    free_models, paid_models = process_models(models)
    print(f"Free text LLMs: {len(free_models)}, Paid text LLMs: {len(paid_models)}")
    
    config = build_config(free_models, paid_models)
    
    tmp = CONFIG_FILE.with_suffix('.tmp')
    tmp.write_text(json.dumps(config, indent=2))
    tmp.replace(CONFIG_FILE)
    
    print(f"Config saved to {CONFIG_FILE}")
    print(f"Current model: {config['model_aliases']['current']}")
    print(f"DeepSeek funded: {config['deepseek_funded']}")

if __name__ == '__main__':
    main()