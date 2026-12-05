#!/usr/bin/env python3
"""
LLM Resilience System Verification Script
Verifies that the LLM failure auto-fix system is working correctly.
"""

import os
import sys
import time
import json
import subprocess
import shutil
from datetime import datetime

def log_message(message):
    """Log a message with timestamp"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

def test_deepseek_api():
    """Test if DeepSeek API is working"""
    try:
        result = subprocess.run([
            'curl', '-s', '--max-time', '10',
            'https://api.deepseek.com/v1/models',
            '-H', 'Authorization: Bearer sk-276330476665301818352867372938838673828383838383ed97'
        ], capture_output=True, text=True)
        
        if result.returncode == 0 and result.stdout:
            # Check if it's a valid JSON response (not an error)
            if '"error"' not in result.stdout and '"id"' in result.stdout:
                return {'success': True, 'output': result.stdout[:100]}
            else:
                # Extract error message if present
                try:
                    error_data = json.loads(result.stdout)
                    error_msg = error_data.get('error', {}).get('message', 'Unknown error')
                except:
                    error_msg = result.stdout[:200] if result.stdout else 'Unknown error'
                return {'success': False, 'error': error_msg}
        else:
            error_msg = result.stderr if result.stderr else 'Connection failed'
            return {'success': False, 'error': error_msg[:200]}
    except Exception as e:
        return {'success': False, 'error': str(e)[:200]}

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

def check_config_resilience():
    """Check if config.yaml has been updated to use resilient fallbacks"""
    config_path = '/home/successbrian/.hermes/profiles/altair/config.yaml'
    if not os.path.exists(config_path):
        return False, "Config file not found"
    
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        
        # Check for Kilocode as primary provider
        if 'provider: kilocode' not in content:
            return False, "Primary provider is not kilocode"
        
        if 'default: kilo-auto/free' not in content:
            return False, "Default model is not kilo-auto/free"
        
        # Check for fallback providers
        if 'fallback_providers:' not in content:
            return False, "Fallback providers section missing"
        
        # Count fallback entries
        fallback_count = content.count('- provider:')
        if fallback_count < 4:
            return False, f"Only {fallback_count} fallback providers found (expected at least 4)"
        
        # Check for key free fallbacks
        required_fallbacks = [
            'kilo-auto/free',
            'nvidia/nemotron-3-ultra:free',
            'minimax/minimax-m3:free',
            'grok-4.20-reasoning:free'
        ]
        
        missing_fallbacks = []
        for fallback in required_fallbacks:
            if fallback not in content:
                missing_fallbacks.append(fallback)
        
        if missing_fallbacks:
            return False, f"Missing fallbacks: {', '.join(missing_fallbacks)}"
        
        return True, "Configuration is resilient"
    except Exception as e:
        return False, f"Error reading config: {e}"

def check_cron_jobs_resilient():
    """Check if cron jobs use resilient providers"""
    cron_path = '/home/successbrian/.hermes/profiles/altair/cron/jobs.json'
    if not os.path.exists(cron_path):
        return False, "Cron jobs file not found"
    
    try:
        with open(cron_path, 'r') as f:
            data = json.load(f)
        
        if 'jobs' not in data or not isinstance(data['jobs'], list):
            return False, "Invalid cron jobs structure"
        
        # Check a sample of jobs
        sample_size = min(10, len(data['jobs']))
        kilocode_count = 0
        total_checked = 0
        
        for job in data['jobs'][:sample_size]:
            if isinstance(job, dict):
                provider = job.get('provider', '')
                model = job.get('model', '')
                provider_str = str(provider) if provider is not None else ''
                model_str = str(model) if model is not None else ''
                
                if 'kilocode' in provider_str:
                    kilocode_count += 1
                total_checked += 1
        
        if total_checked == 0:
            return False, "No jobs found to check"
        
        if kilocode_count == total_checked:
            return True, f"All {total_checked} sampled cron jobs use kilocode provider"
        else:
            return False, f"Only {kilocode_count}/{total_checked} sampled cron jobs use kilocode provider"
            
    except Exception as e:
        return False, f"Error checking cron jobs: {e}"

def check_cron_ticker_running():
    """Check if cron ticker is running"""
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        cron_running = 'cron_ticker.py' in result.stdout and 'grep' not in result.stdout
        if cron_running:
            # Extract PID for more info
            lines = result.stdout.split('\n')
            for line in lines:
                if 'cron_ticker.py' in line and 'grep' not in line:
                    parts = line.split()
                    if len(parts) > 1:
                        pid = parts[1]
                        return True, f"Cron ticker running (PID: {pid})"
            return True, "Cron ticker running"
        else:
            return False, "Cron ticker not running"
    except Exception as e:
        return False, f"Error checking cron ticker: {e}"

def check_monitoring_cron_job():
    """Check if LLM failure monitoring cron job exists"""
    cron_path = '/home/successbrian/.hermes/profiles/altair/cron/jobs.json'
    if not os.path.exists(cron_path):
        return False, "Cron jobs file not found"
    
    try:
        with open(cron_path, 'r') as f:
            data = json.load(f)
        
        if 'jobs' in data and isinstance(data['jobs'], list):
            for job in data['jobs']:
                if isinstance(job, dict) and job.get('name') == 'llm-failure-auto-fixer-monitor':
                    return True, "LLM failure monitoring cron job is scheduled"
        
        return False, "LLM failure monitoring cron job not found"
    except Exception as e:
        return False, f"Error checking monitoring cron job: {e}"

def main():
    """Main verification function"""
    log_message("=== LLM Resilience System Verification ===")
    
    all_passed = True
    
    # 1. Test DeepSeek API (should fail - this is what we're protecting against)
    log_message("1. Testing DeepSeek API (expected to fail):")
    deepseek_result = test_deepseek_api()
    if deepseek_result['success']:
        log_message("   ⚠ DeepSeek API is working (unexpected - may have recovered)")
    else:
        log_message(f"   ✓ DeepSeek API correctly reports failure: {deepseek_result['error']}")
    
    # 2. Check configuration resilience
    log_message("2. Checking configuration resilience:")
    config_ok, config_msg = check_config_resilience()
    if config_ok:
        log_message(f"   ✓ {config_msg}")
    else:
        log_message(f"   ✗ {config_msg}")
        all_passed = False
    
    # 3. Check cron jobs resilience
    log_message("3. Checking cron jobs resilience:")
    cron_ok, cron_msg = check_cron_jobs_resilient()
    if cron_ok:
        log_message(f"   ✓ {cron_msg}")
    else:
        log_message(f"   ✗ {cron_msg}")
        all_passed = False
    
    # 4. Check cron ticker status
    log_message("4. Checking cron ticker status:")
    ticker_ok, ticker_msg = check_cron_ticker_running()
    if ticker_ok:
        log_message(f"   ✓ {ticker_msg}")
    else:
        log_message(f"   ⚠ {ticker_msg}")
        # Not critical - monitoring job will start it as needed
    
    # 5. Check monitoring cron job
    log_message("5. Checking monitoring cron job:")
    monitor_ok, monitor_msg = check_monitoring_cron_job()
    if monitor_ok:
        log_message(f"   ✓ {monitor_msg}")
    else:
        log_message(f"   ✗ {monitor_msg}")
        all_passed = False
    
    log_message("=== Verification Complete ===")
    if all_passed:
        log_message("✓ ALL CHECKS PASSED - LLM Resilience System is operational")
        return 0
    else:
        log_message("✗ SOME CHECKS FAILED - Review issues above")
        return 1

if __name__ == '__main__':
    sys.exit(main())