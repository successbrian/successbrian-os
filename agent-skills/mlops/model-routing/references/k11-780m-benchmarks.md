# K11 + Radeon 780M Inference Benchmarks

Hardware: GMKtec K11 barebone (Ryzen 7 8845HS, Radeon 780M, 64GB DDR5-5600)
Current machine: AMD Ryzen 9 8945HS, Radeon 780M, 96GB RAM (same GPU, similar CPU)

## Ollama Performance (780M)

| Model | Quant | VRAM | Tokens/sec | Context |
|-------|-------|------|------------|---------|
| Qwen 2.5 7B (penny) | Q6 | ~9 GB | ~30 t/s | 32K |
| Qwen 2.5 7B | Q4_K_M | 8 GB | ~35 t/s | 32K |
| Gemma 4 12B | Q4_K_M | 12 GB | ~25 t/s | 32K |
| DeepSeek R1 32B | Q4_K_M | 32 GB | ~12 t/s | 32K |
| Phi-3.5 Mini | Q4_K_M | 4 GB | ~50 t/s | 32K |

## Key Insight

Q6 quantization trades ~15% throughput for significantly better output quality.
For grunt_work tasks (data extraction, classification, validation), Q6 is the correct
choice — Q4 produces too many hallucinations and garbled outputs for production use.

## RAM Utilization Reality

The 780M has 16GB dedicated VRAM + ~16GB UMA shared VRAM = ~32GB total usable VRAM.
With 64GB system RAM: 32GB for GPU, 32GB for CPU/OS/other workloads.
Adding 96GB to a 780M machine wastes $100-200 — the iGPU can't address it.

The 890M (Strix Point) can utilize more shared VRAM, justifying 96GB on those machines.

## Ollama API

- Local endpoint: `http://127.0.0.1:11434`
- List models: `ollama list`
- Check loaded: `ollama ps`
- Model info: `ollama show <model>`
- Generate (stream): `curl -s http://127.0.0.1:11434/api/generate -d '{"model": "<model>", "prompt": "...", "stream": true}'`