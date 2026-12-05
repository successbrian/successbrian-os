#!/usr/bin/env python3
"""
KiloCode Model Selector — /model command for Hermes
Usage: python3 model-selector.py [list|use|status|current] [model]
"""
import json
import sys
from pathlib import Path

CONFIG_FILE = Path("/home/agents/workspace/config/kilocode-gateway.json")

def load_config():
    if not CONFIG_FILE.exists():
        return None
    return json.loads(CONFIG_FILE.read_text())

def save_config(config):
    CONFIG_FILE.write_text(json.dumps(config, indent=2))

def is_text_llm(model):
    """Filter to only text-to-text LLMs (exclude audio, image, content-safety, routers)"""
    model_id = model['id'].lower()
    name = model.get('name', '').lower()
    
    # Exclude non-text models
    exclude_terms = [
        'audio', 'music', 'lyria', 'tts', 'speech',
        'image', 'vision', 'visual', 'diffusion', 'dall-e', 'midjourney', 'stable-diffusion',
        'content-safety', 'safety', 'guardrail', 'moderation',
        'router', 'auto/free', 'openrouter',
        'embedding', 'embed', 'rerank',
        'whisper', 'transcribe',
    ]
    
    for term in exclude_terms:
        if term in model_id or term in name:
            return False
    
    # Must support text generation
    arch = model.get('architecture', {})
    modalities = arch.get('input_modalities', []) or arch.get('output_modalities', [])
    if modalities and 'text' not in modalities:
        return False
    
    return True

def cmd_current(config):
    current = config.get('model_aliases', {}).get('current', 'unknown')
    primary = config.get('primary_model', 'none')
    fallback = config.get('fallback_model', 'none')
    funded = config.get('deepseek_funded', False)
    print(f"Current model: {current}")
    print(f"Primary (DeepSeek Pro): {primary} {'✅ funded' if funded else '❌ unfunded'}")
    print(f"Fallback: {fallback}")

def cmd_list(config, show_paid=False):
    models = config.get('paid_models' if show_paid else 'free_models', [])
    
    # Filter to text LLMs only
    models = [m for m in models if is_text_llm(m)]
    
    if not models:
        print("No models found.")
        return
    
    label = "PAID" if show_paid else "FREE"
    print(f"{label} text LLMs on KiloCode gateway ({len(models)}):\n")
    
    for i, m in enumerate(models, 1):
        name = m.get('name', m['id'])
        ctx = m.get('context_length', '?')
        max_tok = m.get('max_completion_tokens', '?')
        marker = " ⭐ CURRENT" if m['id'] == config.get('model_aliases', {}).get('current') else ""
        print(f"  {i:2}. {m['id']}")
        print(f"       {name}")
        print(f"       Context: {ctx:,} | Max tokens: {max_tok:,}{marker}")
        print()

def cmd_use(config, model_arg):
    aliases = config.get('model_aliases', {})
    target = aliases.get(model_arg, model_arg)
    
    # Verify it's a valid model (free or primary if funded)
    all_models = config.get('free_models', []) + config.get('paid_models', [])
    free_ids = {m['id'] for m in config.get('free_models', []) if is_text_llm(m)}
    primary = config.get('primary_model')
    funded = config.get('deepseek_funded', False)
    
    if target not in free_ids and not (funded and target == primary):
        print(f"❌ Model '{target}' not available")
        print("Use '/model list' to see available free models")
        return False
    
    aliases['current'] = target
    config['model_aliases'] = aliases
    save_config(config)
    print(f"✅ Current model set to: {target}")
    return True

def cmd_status(config):
    print("=== KiloCode Gateway Status ===\n")
    print(f"Config file: {CONFIG_FILE}")
    print(f"Last sync:   {config.get('updated_at_ct', 'unknown')}")
    print(f"DeepSeek funded: {config.get('deepseek_funded', False)}")
    print()
    cmd_current(config)
    print()
    print("Free text LLMs:")
    for m in config.get('free_models', []):
        if is_text_llm(m):
            marker = " ← current" if m['id'] == config.get('model_aliases', {}).get('current') else ""
            print(f"  • {m['id']}{marker}")
    print()
    print("Aliases:")
    for alias, target in config.get('model_aliases', {}).items():
        print(f"  {alias} → {target}")

def main():
    if not CONFIG_FILE.exists():
        print("❌ Config not found. Run sync first:")
        print("   python3 /home/agents/workspace/scripts/kilocode-model-sync.py")
        sys.exit(1)
    
    config = load_config()
    args = sys.argv[1:]
    
    if not args or args[0] in ('current', 'c', 'cur'):
        cmd_current(config)
    elif args[0] in ('list', 'ls', 'l'):
        show_paid = '--paid' in args or '-p' in args
        cmd_list(config, show_paid)
    elif args[0] in ('use', 'u', 'set', 'switch'):
        if len(args) < 2:
            print("Usage: /model use <model-or-alias>")
            print("Aliases: deepseek-pro, nemotron-ultra-free, nemotron-super-free,")
            print("         kilo-auto-free, ling-flash-free, step-flash-free,")
            print("         kat-coder-free, north-mini-code-free, laguna-s-free,")
            print("         laguna-xs-free, laguna-m-free")
            sys.exit(1)
        cmd_use(config, args[1])
    elif args[0] in ('status', 'st', 's', 'info'):
        cmd_status(config)
    else:
        print("Usage: /model [current|list|use|status] [model]")
        print("  /model              Show current model")
        print("  /model list         List FREE text LLMs")
        print("  /model list --paid  List PAID text LLMs")
        print("  /model use <alias>  Switch model")
        print("  /model status       Full status")

if __name__ == '__main__':
    main()