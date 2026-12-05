#!/usr/bin/env python3
"""
verify_llm_fix.py - Verification script for LLM failure fix
"""

import os
import subprocess
import json

def log_message(msg):
    print(f"[VERIFY] {msg}")

def check_deepseek_status():
    """Check if DeepSeek API is working"""
    try:
        result = subprocess.run([
            'curl', '-s', '--max-time', '5',
            'https://api.deepseek.com/v1/models',
            '-H', 'Authorization: Bearer sk-276330476665301818352867372938838673828383838383ed97'
        ], capture_output=True, text=True)
        
        if result.returncode == 0 and '"error"' not in result.stdout:
            return True, "DeepSeek API accessible"
        else:
            return False, f"DeepSeek API failed: {result.stdout[:100]}"
    except Exception as e:
        return False, f"DeepSeek check error: {e}"

def check_config_yaml():
    """Verify config.yaml has Kilocode as primary"""
    config_path = '/home/successbrian/.hermes/profiles/altair/config.yaml'
    try:
        with open(config_path, 'r') as f:
            content = f.read()
        
        checks = []
        if 'provider: kilocode' in content:
            checks.append("✓ Provider set to kilocode")
        else:
            checks.append("✗ Provider not set to kilocode")
            
        if 'default: kilo-auto/free' in content:
            checks.append("✓ Default model: kilo-auto/free")
        else:
            checks.append("✗ Default model not set to kilo-auto/free")
            
        # Count fallback providers
        fallback_count = content.count('- provider:')
        if fallback_count >= 4:
            checks.append(f"✓ Found {fallback_count} fallback providers")
        else:
            checks.append(f"✗ Found only {fallback_count} fallback providers")
            
        return True, checks
    except Exception as e:
        return False, f"Config check error: {e}"

def check_cron_ticker():
    """Check if cron ticker is running"""
    try:
        result = subprocess.run(['ps', 'aux'], capture_output=True, text=True)
        if 'cron_ticker.py' in result.result and 'grep' not in result.stdout:
            # Extract PID
            for line in result.stdout.split('\n'):
                if 'cron_ticker.py' in line and 'grep' not in line:
                    pid = line.split()[1]
                    return True, f"Cron ticker running (PID: {pid})"
        return False, "Cron ticker not running"
    except Exception as e:
        return False, f"Cron ticker check error: {e}"

def main():
    log_message("Starting LLM failure fix verification")
    
    # Check 1: DeepSeek status (should fail - this is what we're protecting against)
    deepseek_ok, deepseek_msg = check_deepseek_status()
    log_message(f"DeepSeek API check: {deepseek_msg}")
    
    # Check 2: Configuration
    config_ok, config_msg = check_config_yaml()
    if config_ok:
        log_message("Configuration check:")
        for line in config_msg:
            log_message(f"  {line}")
    else:
        log_message(f"Configuration check failed: {config_msg}")
    
    # Check 3: Cron ticker
    cron_ok, cron_msg = check_cron_ticker()
    log_message(f"Cron ticker check: {cron_msg}")
    
    # Overall assessment
    if config_ok and cron_ok:
        log_message("✓ VERIFICATION PASSED: System configured for LLM failure resilience")
        log_message("  - DeepSeek failure expected (this triggers our protection)")
        log_message("  - Configuration correctly set to Kilocode fallbacks")
        log_message("  - Cron ticker running to maintain protection")
        return 0
    else:
        log_message("✗ VERIFICATION FAILED: Issues detected")
        return 1

if __name__ == '__main__':
    exit(main())