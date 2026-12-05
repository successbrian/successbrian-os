# Qwen Model Availability on Ollama (Oct 3, 2026)

## Qwen 3 Models (Latest Release)
- qwen3:0.6b
- qwen3:1.7b
- qwen3:4b (262K context, 4B params) — closest to "3B-class" requests
- qwen3:8b
- qwen3:14b
- qwen3:30b
- qwen3:32b
- qwen3:235b
- qwen3:latest

## Qwen 2.5 Models
- qwen2.5:0.5b
- qwen2.5:1.5b
- qwen2.5:3b (32K context)
- qwen2.5:7b (128K context)
- qwen2.5:14b
- qwen2.5:32b
- qwen2.5:72b
- qwen2.5:latest

## Common Mismatches (Brian's Requests vs Reality)
- "Qwen 3.6" → doesn't exist, use qwen3:4b
- "A3B 35B" → ambiguous, likely wants 3B params + 96K context; qwen3:4b has 262K context
- "Qwen 2.5 3B 96K" → qwen2.5:3b only has 32K context; use qwen2.5:7b (128K) instead
- "Q6 quantization" → ollama v0.30.6 doesn't support Q6_K; use Q8_0 or Q4_K_M

## Ollama Quantization Support (v0.30.6)
Supported: F32, F16, Q4_K_S, Q4_K_M, Q8_0
NOT Supported: Q6_K, Q5_K, Q3_K

## K11 Alpha Hardware (100.118.53.47)
- AMD Ryzen 9 9950X (16 cores)
- 90GB RAM
- AMD Radeon Graphics (RADV PHOENIX) — integrated GPU (ollama drops this)
- No NVIDIA GPU (no nvidia-smi)
- Ollama runs CPU only
- Systemctl requires interactive auth — use `nohup ollama serve` instead