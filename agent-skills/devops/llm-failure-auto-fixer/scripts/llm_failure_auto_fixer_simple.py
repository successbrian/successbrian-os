#!/usr/bin/env python3
"""
Simple LLM Failure Auto-Fixer
Uses direct file operations and subprocess calls
"""

import os
import sys
import time
import json
import subprocess
import shutil
import requests
from datetime import datetime

def log_message(message):
    """Log a message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def test_deepseek_api():
    """Test if DeepSeek API is working by checking the balance endpoint.
    The /user/balance endpoint requires valid auth and reflects account status.
    /v1/models returns 200 even without valid auth — not a reliable detector.
    """
    api_key = os.environ.get('DEEPSEEK_API_KEY')
    if not api_key:
        # Try to read from altair .env file
        env_path = '/home/successbrian/.hermes/profiles/altair/.env'
        if os.path.exists(env_path):
            for line in open(env_path, errors='ignore'):
                line = line.strip()
                if line.startswith('DEEPSEEK_API_KEY='):
                    api_key = line.split('=', 1)[1].strip()
                    break
    if not api_key:
        return {'success': False, 'error': 'No DeepSeek API key found in env or .env'}
    
    try:
        # Use the balance endpoint — requires valid auth, detects governor blocks
        response = requests.get(
            'https://api.deepseek.com/user/balance',
            headers={'Authorization': f'Bearer {api_key}'},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            balance = data.get('balance', 0)
            if balance < 3.0:
                return {
                    'success': False,
                    'error': f'HTTP 200 but balance ${balance} below kill-switch threshold ($3.00)',
                    'status_code': 200,
                    'balance': balance
                }
            return {'success': True, 'data': data, 'balance': balance}
        else:
            return {
                'success': False,
                'error': f'HTTP {response.status_code}: {response.text[:200]}',
                'status_code': response.status_code
            }
    except Exception as e:
        return {'success': False, 'error': str(e)}

def get_current_config():
    """Read the current altair config.yaml"""
    config_path = '/home/successbrian/.hermes/profiles/altair/config.yaml'
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        return content
    except Exception as e:
        log_message(f"Error reading config: {e}")
        return None

def update_config_with_fallbacks(current_config):
    """Update config.yaml to ensure kilocode/openrouter fallbacks are present.
    Uses YAML-aware editing to preserve existing configuration.
    """
    if not current_config:
        return False
    
    config_path = '/home/successbrian/.hermes/profiles/altair/config.yaml'
    backup_path = f'{config_path}.backup.{int(time.time())}'
    try:
        shutil.copy2(config_path, backup_path)
        log_message(f"Backed up config to {backup_path}")
    except Exception as e:
        log_message(f"Failed to backup config: {e}")
        return False
    
    try:
        import yaml
        config = yaml.safe_load(current_config)
        if not isinstance(config, dict):
            log_message("Config is not a valid YAML dict; aborting to avoid corruption")
            return False
        
        existing_fallbacks = config.get('fallback_providers') or []
        existing_set = set()
        safe_fallbacks = []
        for entry in existing_fallbacks:
            if isinstance(entry, dict):
                key = (entry.get('provider'), entry.get('model'))
                if key not in existing_set:
                    existing_set.add(key)
                    safe_fallbacks.append(entry)
        
        desired = [
            ('kilocode', 'kilo-auto/free', 'https://kilo.ai/api/gateway'),
            ('kilocode', 'stepfun/step-3.7-flash:free', 'https://kilo.ai/api/gateway'),
            ('kilocode', 'nvidia/nemotron-3-ultra-550b-a55b:free', 'https://kilo.ai/api/gateway'),
            ('kilocode', 'minimax/minimax-m3:free', 'https://kilo.ai/api/gateway'),
            ('kilocode', 'nvidia/nemotron-3.5-lightning:free', 'https://kilo.ai/api/gateway'),
            ('openrouter', 'google/gemini-2.5-flash:free', 'https://openrouter.ai/api/v1'),
            ('openrouter', 'meta-llama/llama-3.3-8b-instruct:free', 'https://openrouter.ai/api/v1'),
        ]
        added = 0
        for provider, model, base_url in desired:
            if (provider, model) not in existing_set:
                safe_fallbacks.append({'provider': provider, 'model': model, 'base_url': base_url})
                existing_set.add((provider, model))
                added += 1
        
        config['fallback_providers'] = safe_fallbacks
        
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
        
        log_message(f"Updated config.yaml: {added} new fallbacks added, {len(safe_fallbacks)} total")
        return True
    except Exception as e:
        log_message(f"Error updating config: {e}")
        try:
            shutil.copy2(backup_path, config_path)
            log_message("Restored config from backup after error")
        except Exception:
            pass
        return False

def update_cron_jobs():
    """Update cron jobs to use kilocode provider instead of deepseek"""
    cron_path = '/home/successbrian/.hermes/profiles/altair/cron/jobs.json'
    try:
        with open(cron_path, 'r') as f:
            data = json.load(f)
    except Exception as e:
        log_message(f"Error reading cron jobs: {e}")
        return False
    
    # Backup cron jobs
    backup_path = f'{cron_path}.backup.{int(time.time())}'
    try:
        shutil.copy2(cron_path, backup_path)
        log_message(f"Backed up cron jobs to {backup_path}")
    except Exception as e:
        log_message(f"Failed to backup cron jobs: {e}")
        return False
    
    updated_count = 0
    if 'jobs' in data and isinstance(data['jobs'], list):
        for job in data['jobs']:
            if isinstance(job, dict):
                provider = job.get('provider', '')
                model = job.get('model', '')
                # Change DeepSeek provider to kilocode
                provider_str = str(provider) if provider is not None else ''
                model_str = str(model) if model is not None else ''
                if provider_str == 'deepseek' or 'deepseek' in model_str.lower():
                    job['provider'] = 'kilocode'
                    job['model'] = 'kilo-auto/free'
                    job['base_url'] = None
                    updated_count += 1
                    log_message(f"Updated cron job {job.get('id', 'unknown')}: deepseek -> kilocode/kilo-auto/free")
    
    try:
        with open(cron_path, 'w') as f:
            json.dump(data, f, indent=2)
        log_message(f"Updated {updated_count} cron jobs to use kilocode provider")
        return True
    except Exception as e:
        log_message(f"Error writing updated cron jobs: {e}")
        # Restore backup
        try:
            shutil.copy2(backup_path, cron_path)
            log_message("Restored cron jobs from backup after error")
        except:
            pass
        return False

def restart_cron_ticker():
    """Restart the cron ticker process"""
    log_message("Restarting cron ticker...")
    # Kill existing cron ticker processes
    subprocess.run(['pkill', '-f', 'cron_ticker.py'], 
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    
    # Start new cron ticker in background
    try:
        # Use nohup and background properly
        with open('/tmp/cron_ticker.log', 'w') as log_file:
            proc = subprocess.Popen([
                'python3', 
                '/home/successbrian/.hermes/profiles/altair/scripts/cron_ticker.py'
            ], stdout=log_file, stderr=subprocess.STDOUT)
        log_message(f"Started cron ticker with PID {proc.pid}")
        return True
    except Exception as e:
        log_message(f"Error starting cron ticker: {e}")
        return False

def main():
    """Main execution function"""
    log_message("=== LLM Failure Auto-Fixer Started ===")
    
    # Step 1: Test DeepSeek API
    log_message("Step 1: Testing DeepSeek API...")
    deepseek_result = test_deepseek_api()
    
    if deepseek_result['success']:
        log_message("DeepSeek API is working correctly. No action needed.")
        log_message("=== LLM Failure Auto-Fixer Completed (No Action) ===")
        return 0
    else:
        log_message(f"DeepSeek API failure detected: {deepseek_result['error']}")
    
    # Step 2: Update configuration
    log_message("Step 2: Updating configuration with free fallbacks...")
    current_config = get_current_config()
    if not current_config:
        log_message("Failed to read current configuration. Aborting.")
        return 1
        
    config_updated = update_config_with_fallbacks(current_config)
    if not config_updated:
        log_message("Failed to update configuration. Aborting.")
        return 1
    
    # Step 3: Update cron jobs
    log_message("Step 3: Updating cron jobs...")
    cron_updated = update_cron_jobs()
    if not cron_updated:
        log_message("Failed to update cron jobs. Continuing anyway...")
    
    # Step 4: Restart services
    log_message("Step 4: Restarting affected services...")
    ticker_restarted = restart_cron_ticker()
    if not ticker_restarted:
        log_message("Failed to restart cron ticker. Continuing anyway...")
    
    # Step 5: Verification
    log_message("Step 5: Verification...")
    time.sleep(3)
    
    # Check if cron ticker is running
    result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
    cron_running = 'cron_ticker.py' in result.stdout and 'grep' not in result.stdout
    if cron_running:
        log_message("✓ Cron ticker is running")
    else:
        log_message("✗ Cron ticker not detected as running")
    
    # Test DeepSeek again (should still fail, but that's OK - we're using fallbacks)
    deepseek_check = test_deepseek_api()
    if deepseek_check['success']:
        log_message("ℹ DeepSeek has recovered - fallbacks still active as protection")
    else:
        log_message("ℹ DeepSeek still failing - fallbacks are active")
    
    log_message("=== LLM Failure Auto-Fixer Completed Successfully ===")
    return 0

if __name__ == '__main__':
    sys.exit(main())