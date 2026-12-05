# Ollama Configuration for Multi-Model Fleet

## Minimum Viable Config (ecosystem_central override)

```
# /etc/systemd/system/ollama.service.d/override.conf
[Service]
Environment="OLLAMA_MAX_LOADED_MODELS=10"
Environment="OLLAMA_CONTEXT_LENGTH=131072"
Environment="OLLAMA_KEEP_ALIVE=24h"
Environment="OLLAMA_NUM_PARALLEL=4"
```

## Why Each Setting

| Setting | Default | Our Value | Why |
|---------|---------|-----------|-----|
| MAX_LOADED_MODELS | 2 | 10 | 10-model fleet can't run on 2 slots |
| CONTEXT_LENGTH | 2048 | 131072 | Prometheus 128K needs it |
| KEEP_ALIVE | 5m | 24h | Models stay hot, no reload latency |
| NUM_PARALLEL | 1 | 4 | Handle concurrent agent requests |

## Deployment

```bash
sudo mkdir -p /etc/systemd/system/ollama.service.d
sudo tee /etc/systemd/system/ollama.service.d/override.conf << 'EOF'
[Service]
Environment="OLLAMA_MAX_LOADED_MODELS=10"
Environment="OLLAMA_CONTEXT_LENGTH=131072"
Environment="OLLAMA_KEEP_ALIVE=24h"
Environment="OLLAMA_NUM_PARALLEL=4"
EOF
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

## Verification

```bash
systemctl show ollama | grep -i "OLLAMA_MAX_LOADED\|OLLAMA_CONTEXT\|OLLAMA_KEEP\|OLLAMA_NUM"
ollama list  # verify all models present

## Model Pull Commands (as of Aug 2026)

# Thinking layer
ollama pull qwen2.5:7b          # Penny — 4.7GB, fast extraction
ollama pull qwen2.5:14b         # Morpheus — 9.0GB, deep analysis
ollama pull llama3.3:70b-instruct-q4_K_M  # Shakespeare — 42GB, content

# Intelligence layer  
ollama pull gemma4:26b          # Prometheus base — 17GB (needs abliteration)

# Perception layer
ollama pull gemma4:e4b          # Vision — 9.6GB, any-to-any

# Action layer
ollama pull qwen2.5-coder:32b   # Code — 19GB, agent self-repair

# Infrastructure layer
ollama pull nomic-embed-text    # Embeddings — 274MB, semantic search
ollama pull qwen2.5:1.5b        # Router — 986MB, task classification

# Speech (piper-tts) runs outside Ollama — separate binary
```

## Pitfalls

- **qwen2.5:13b does not exist as an Ollama tag** — use `qwen2.5:14b` instead (same model family, slightly different quantization)
- **qwen3:1b does not exist** — use `qwen2.5:1.5b` for the Router
- **Override file must be in `/etc/systemd/system/ollama.service.d/`** — not the user directory
- **After config change:** `daemon-reload` THEN `restart` — order matters
