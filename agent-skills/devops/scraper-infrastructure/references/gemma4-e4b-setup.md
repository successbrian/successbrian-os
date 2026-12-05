# Gemma 4 E4B Setup - Multimodal Inference on Foxtrot5

## Hardware Requirements

| Resource | Requirement | Notes |
|----------|-----------|-------|
| RAM | 16GB | DDR4 works, ~7GB headroom after model load |
| Disk | 8GB | Model + venv + deps |
| CPU | 4+ cores | AMD64 or ARM64 |

## Quantization

- **Q6_K**: ~4GB, recommended (good speed/quality balance)
- **Q8_0**: ~5GB, higher quality but more RAM pressure
- **Q5_K**: ~3.5GB, faster but lower quality

## Model Capabilities

- **Image**: JPEG/PNG analysis, Instagram content understanding
- **Audio**: Transcription (wav/mp3)
- **Text**: Conversational, instruction following, coding

## Installation

```bash
# On foxtrot5 after Ubuntu 26.04 install
apt-get update
apt-get install -y python3 python3-venv

# Create venv
python3 -m venv /opt/llm-venv
source /opt/llm-venv/bin/activate

# Install llama-cpp-python
pip install llama-cpp-python --break-system-packages
```

## Download

From HuggingFace (expected path):
```
/opt/models/gemma-4-e4b/gemma-4-e4b-q6_k.gguf
```

Script pattern:
```python
from llama_cpp import Llama

llm = Llama(
    model_path="/opt/models/gemma-4-e4b/gemma-4-e4b-q6_k.gguf",
    n_ctx=8192,
    n_threads=6,
    n_gpu_layers=0,
    verbose=False
)
```

## Use Cases on Foxtrot5

1. **Instagram lead analysis** - Process scraped images without Android container
2. **Audio transcription** - Voice notes, meeting recordings  
3. **Multimodal enrichment** - Combine image context with text data

## Memory Management

With 16GB total:
- Model: ~4GB (Q6_K)
- Python venv + libs: ~1GB
- System: ~2GB
- Headroom: ~9GB

Can run alongside light scraping (1-2 browser instances) but monitor with `free -h`.