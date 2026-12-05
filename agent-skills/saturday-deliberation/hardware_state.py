#!/usr/bin/env python3
"""
hardware_state.py - Live hardware telemetry for deliberation context injection.

Queries: sensors (lm-sensors), rocm-smi (AMD GPU), nvidia-smi (NVIDIA GPU), free, lscpu
Returns structured dict for prompt injection.
"""

import subprocess
import json
import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class CPUTemp:
    core: int
    temp_c: float
    high_c: float = 0.0
    crit_c: float = 0.0

@dataclass
class GPUMemory:
    total_mb: int
    used_mb: int
    free_mb: int

@dataclass
class GPUInfo:
    index: int
    name: str
    memory: GPUMemory
    temp_c: float = 0.0
    utilization_pct: float = 0.0
    power_w: float = 0.0

@dataclass
class MemoryInfo:
    total_mb: int
    used_mb: int
    free_mb: int
    available_mb: int
    buffers_mb: int
    cached_mb: int

@dataclass
class CPUInfo:
    model: str
    cores: int
    threads: int
    mhz_max: float
    mhz_min: float
    cache_mb: int

def run_cmd(cmd: List[str], timeout: int = 5) -> Optional[str]:
    """Run command, return stdout or None on failure."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return None

def parse_sensors() -> Dict[str, Any]:
    """Parse `sensors -j` JSON output (lm-sensors)."""
    output = run_cmd(["sensors", "-j"])
    if not output:
        # Fallback to text parsing
        output = run_cmd(["sensors"])
        if not output:
            return {"error": "sensors not available"}
        return parse_sensors_text(output)
    
    try:
        data = json.loads(output)
        result = {"cpu_temps": [], "fan_speeds": {}, "other": {}}
        
        for chip, readings in data.items():
            for feature, values in readings.items():
                if "temp" in feature.lower():
                    # CPU core temps
                    if "core" in feature.lower() or "cpu" in feature.lower() or "package" in feature.lower():
                        temp = values.get("temp1_input") or values.get("temp_input")
                        high = values.get("temp1_max") or values.get("temp_max")
                        crit = values.get("temp1_crit") or values.get("temp_crit")
                        if temp is not None:
                            core_num = extract_core_num(feature)
                            result["cpu_temps"].append({
                                "core": core_num,
                                "temp_c": round(temp, 1),
                                "high_c": round(high, 1) if high else 0,
                                "crit_c": round(crit, 1) if crit else 0
                            })
                elif "fan" in feature.lower():
                    rpm = values.get("fan1_input") or values.get("fan_input")
                    if rpm:
                        result["fan_speeds"][feature] = rpm
                else:
                    result["other"][f"{chip}.{feature}"] = values
        
        return result
    except json.JSONDecodeError:
        return {"error": "failed to parse sensors JSON"}

def parse_sensors_text(output: str) -> Dict[str, Any]:
    """Fallback text parsing for sensors output."""
    result = {"cpu_temps": [], "fan_speeds": {}, "other": {}}
    current_chip = ""
    
    for line in output.split('\n'):
        line = line.strip()
        if not line:
            continue
        if ':' not in line and not line.startswith(' '):
            current_chip = line
            continue
        if ':' in line:
            parts = line.split(':', 1)
            feature = parts[0].strip()
            value_str = parts[1].strip()
            
            # Extract temperature
            temp_match = re.search(r'([\d.]+)°C', value_str)
            if temp_match and ('temp' in feature.lower() or 'core' in feature.lower() or 'package' in feature.lower()):
                temp = float(temp_match.group(1))
                core_num = extract_core_num(feature)
                result["cpu_temps"].append({"core": core_num, "temp_c": temp})
            elif temp_match and 'fan' in feature.lower():
                # Fan with temp? unlikely but handle
                pass
            elif 'rpm' in value_str.lower():
                rpm_match = re.search(r'(\d+)\s*RPM', value_str, re.IGNORECASE)
                if rpm_match:
                    result["fan_speeds"][f"{current_chip}.{feature}"] = int(rpm_match.group(1))
    
    return result

def extract_core_num(feature: str) -> int:
    """Extract core number from feature name like 'Core 0', 'Package id 0', etc."""
    match = re.search(r'(?:core|package|id)\s*(\d+)', feature, re.IGNORECASE)
    if match:
        return int(match.group(1))
    return -1

def parse_rocm_smi() -> Dict[str, Any]:
    """Parse `rocm-smi --showuse --showtemp --showmeminfo vram --json`."""
    # Try JSON first
    output = run_cmd(["rocm-smi", "--showuse", "--showtemp", "--showmeminfo", "vram", "--json"])
    if output:
        try:
            data = json.loads(output)
            return parse_rocm_json(data)
        except json.JSONDecodeError:
            pass
    
    # Fallback to text
    output = run_cmd(["rocm-smi", "--showuse", "--showtemp", "--showmeminfo", "vram"])
    if output:
        return parse_rocm_text(output)
    
    return {"gpus": [], "error": "rocm-smi not available or no AMD GPUs"}

def parse_rocm_json(data: dict) -> Dict[str, Any]:
    """Parse rocm-smi JSON output."""
    gpus = []
    for gpu_id, gpu_data in data.items():
        if not gpu_id.startswith("card"):
            continue
        idx = int(gpu_id.replace("card", ""))
        
        name = gpu_data.get("Card series", "Unknown AMD GPU")
        
        # Memory
        vram = gpu_data.get("VRAM", {})
        total_mb = vram.get("Total VRAM (B)", 0) // (1024*1024)
        used_mb = vram.get("Used VRAM (B)", 0) // (1024*1024)
        
        # Temperature
        temp_c = 0
        temp_data = gpu_data.get("Temperature", {})
        if "Edge" in temp_data:
            temp_c = temp_data["Edge"]
        elif "Junction" in temp_data:
            temp_c = temp_data["Junction"]
        
        # Utilization
        util_pct = 0
        use_data = gpu_data.get("GPU use", {})
        if "GPU use (%)" in use_data:
            util_pct = use_data["GPU use (%)"]
        
        gpus.append({
            "index": idx,
            "name": name,
            "memory": {"total_mb": total_mb, "used_mb": used_mb, "free_mb": total_mb - used_mb},
            "temp_c": temp_c,
            "utilization_pct": util_pct
        })
    
    return {"gpus": gpus, "vendor": "AMD"}

def parse_rocm_text(output: str) -> Dict[str, Any]:
    """Parse rocm-smi text output."""
    gpus = []
    current_gpu = {}
    
    for line in output.split('\n'):
        line = line.strip()
        if line.startswith("GPU") and "Card" in line:
            if current_gpu:
                gpus.append(current_gpu)
            match = re.search(r'GPU\s+(\d+)', line)
            idx = int(match.group(1)) if match else len(gpus)
            current_gpu = {"index": idx, "name": "Unknown AMD GPU", "memory": {}, "temp_c": 0, "utilization_pct": 0}
        elif "Card series" in line:
            current_gpu["name"] = line.split(":", 1)[1].strip()
        elif "VRAM" in line and "Total" in line:
            match = re.search(r'(\d+)\s*[MG]B', line)
            if match:
                current_gpu["memory"]["total_mb"] = int(match.group(1))
        elif "VRAM" in line and "Used" in line:
            match = re.search(r'(\d+)\s*[MG]B', line)
            if match:
                current_gpu["memory"]["used_mb"] = int(match.group(1))
        elif "Temperature" in line and ("Edge" in line or "Junction" in line):
            match = re.search(r'(\d+)', line)
            if match:
                current_gpu["temp_c"] = int(match.group(1))
        elif "GPU use" in line and "%" in line:
            match = re.search(r'(\d+)%', line)
            if match:
                current_gpu["utilization_pct"] = int(match.group(1))
    
    if current_gpu:
        gpus.append(current_gpu)
    
    # Calculate free memory
    for gpu in gpus:
        if "total_mb" in gpu.get("memory", {}) and "used_mb" in gpu.get("memory", {}):
            gpu["memory"]["free_mb"] = gpu["memory"]["total_mb"] - gpu["memory"]["used_mb"]
    
    return {"gpus": gpus, "vendor": "AMD"}

def parse_nvidia_smi() -> Dict[str, Any]:
    """Parse `nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free,temperature.gpu,utilization.gpu,power.draw --format=csv,noheader,nounits`."""
    output = run_cmd([
        "nvidia-smi",
        "--query-gpu=index,name,memory.total,memory.used,memory.free,temperature.gpu,utilization.gpu,power.draw",
        "--format=csv,noheader,nounits"
    ])
    if not output:
        return {"gpus": [], "vendor": "NVIDIA", "error": "nvidia-smi not available or no NVIDIA GPUs"}
    
    gpus = []
    for line in output.strip().split('\n'):
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 8:
            gpus.append({
                "index": int(parts[0]),
                "name": parts[1],
                "memory": {
                    "total_mb": int(parts[2]),
                    "used_mb": int(parts[3]),
                    "free_mb": int(parts[4])
                },
                "temp_c": float(parts[5]),
                "utilization_pct": float(parts[6]),
                "power_w": float(parts[7]) if parts[7] != "[Not Supported]" else 0.0
            })
    
    return {"gpus": gpus, "vendor": "NVIDIA"}

def parse_free() -> Dict[str, Any]:
    """Parse `free -m` output."""
    output = run_cmd(["free", "-m"])
    if not output:
        return {"error": "free not available"}
    
    lines = output.strip().split('\n')
    if len(lines) < 2:
        return {"error": "unexpected free output"}
    
    # Mem: total used free shared buff/cache available
    mem_parts = lines[1].split()
    if len(mem_parts) < 7:
        return {"error": "unexpected free format"}
    
    return {
        "total_mb": int(mem_parts[1]),
        "used_mb": int(mem_parts[2]),
        "free_mb": int(mem_parts[3]),
        "shared_mb": int(mem_parts[4]),
        "buffers_mb": int(mem_parts[5]),
        "cached_mb": int(mem_parts[6]),
        "available_mb": int(mem_parts[6])  # available ≈ free + buffers + cached
    }

def parse_lscpu() -> Dict[str, Any]:
    """Parse `lscpu` output."""
    output = run_cmd(["lscpu"])
    if not output:
        return {"error": "lscpu not available"}
    
    data = {}
    for line in output.split('\n'):
        if ':' in line:
            key, value = line.split(':', 1)
            data[key.strip()] = value.strip()
    
    return {
        "model": data.get("Model name", "Unknown"),
        "cores": int(data.get("Core(s) per socket", "0")),
        "threads": int(data.get("Thread(s) per core", "1")) * int(data.get("Core(s) per socket", "0")) * int(data.get("Socket(s)", "1")),
        "mhz_max": float(data.get("CPU max MHz", "0")),
        "mhz_min": float(data.get("CPU min MHz", "0")),
        "cache_mb": parse_cache_size(data.get("L3 cache", "0")),
        "sockets": int(data.get("Socket(s)", "1")),
        "numa_nodes": int(data.get("NUMA node(s)", "1"))
    }

def parse_cache_size(cache_str: str) -> int:
    """Parse '32 MB' or '32768 KB' to MB."""
    cache_str = cache_str.upper()
    if 'MB' in cache_str:
        return int(float(cache_str.replace('MB', '').strip()))
    elif 'KB' in cache_str:
        return int(float(cache_str.replace('KB', '').strip())) // 1024
    return 0

def get_hardware_state(tags: List[str] = None) -> Dict[str, Any]:
    """
    Get hardware state relevant to task tags.
    
    Tags that trigger hardware queries:
    - gpu, training, infrastructure, hardware, thermal, cpu, memory, vram
    
    Returns structured dict for prompt injection.
    """
    if tags is None:
        tags = []
    
    tags_lower = [t.lower() for t in tags]
    needs_gpu = any(t in tags_lower for t in ["gpu", "training", "vram", "inference"])
    needs_cpu = any(t in tags_lower for t in ["cpu", "thermal", "infrastructure", "hardware"])
    needs_memory = any(t in tags_lower for t in ["memory", "ram", "infrastructure", "hardware"])
    
    result = {"timestamp": __import__('datetime').datetime.now().isoformat(), "tags_queried": tags}
    
    if needs_cpu or needs_gpu or needs_memory:
        # Always get CPU temps (cheap)
        result["sensors"] = parse_sensors()
    
    if needs_gpu:
        # Try AMD first, then NVIDIA
        amd = parse_rocm_smi()
        if amd.get("gpus"):
            result["gpu"] = amd
            result["gpu"]["vendor"] = "AMD"
        else:
            nvidia = parse_nvidia_smi()
            if nvidia.get("gpus"):
                result["gpu"] = nvidia
                result["gpu"]["vendor"] = "NVIDIA"
            else:
                result["gpu"] = {"gpus": [], "vendor": "none", "error": "No GPU detected"}
    
    if needs_memory:
        result["memory"] = parse_free()
    
    if needs_cpu:
        result["cpu"] = parse_lscpu()
    
    return result

def format_for_prompt(hw_state: Dict[str, Any]) -> str:
    """Format hardware state as concise string for prompt injection."""
    lines = ["=== LIVE HARDWARE STATE ==="]
    
    # CPU temps
    if "sensors" in hw_state and "cpu_temps" in hw_state["sensors"]:
        temps = hw_state["sensors"]["cpu_temps"]
        if temps:
            avg_temp = sum(t["temp_c"] for t in temps) / len(temps)
            max_temp = max(t["temp_c"] for t in temps)
            lines.append(f"CPU: {len(temps)} cores, avg {avg_temp:.1f}°C, max {max_temp:.1f}°C")
            for t in temps[:8]:  # First 8 cores
                lines.append(f"  Core {t['core']}: {t['temp_c']:.1f}°C")
            if len(temps) > 8:
                lines.append(f"  ... +{len(temps)-8} more cores")
    
    # GPU
    if "gpu" in hw_state and hw_state["gpu"].get("gpus"):
        gpu_data = hw_state["gpu"]
        lines.append(f"GPU ({gpu_data.get('vendor', '?')}): {len(gpu_data['gpus'])} device(s)")
        for gpu in gpu_data["gpus"]:
            mem = gpu.get("memory", {})
            lines.append(f"  GPU {gpu['index']}: {gpu['name']}")
            lines.append(f"    VRAM: {mem.get('used_mb', 0)}/{mem.get('total_mb', 0)} MB ({mem.get('used_mb', 0)*100//max(mem.get('total_mb', 1), 1)}%)")
            lines.append(f"    Temp: {gpu.get('temp_c', 0)}°C, Util: {gpu.get('utilization_pct', 0):.0f}%")
    
    # Memory
    if "memory" in hw_state and "total_mb" in hw_state["memory"]:
        mem = hw_state["memory"]
        lines.append(f"RAM: {mem['used_mb']}/{mem['total_mb']} MB used ({mem['used_mb']*100//mem['total_mb']}%), {mem['available_mb']} MB available")
    
    # CPU info
    if "cpu" in hw_state and "model" in hw_state["cpu"]:
        cpu = hw_state["cpu"]
        lines.append(f"CPU: {cpu['model']} ({cpu['threads']} threads, {cpu['cores']} cores, L3: {cpu['cache_mb']} MB)")
    
    lines.append("=== END HARDWARE STATE ===")
    return "\n".join(lines)

if __name__ == "__main__":
    import sys
    tags = sys.argv[1:] if len(sys.argv) > 1 else ["gpu", "cpu", "memory", "thermal"]
    hw = get_hardware_state(tags)
    print(format_for_prompt(hw))
    print("\n--- RAW JSON ---")
    print(json.dumps(hw, indent=2, default=str))