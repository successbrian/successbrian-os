# GPU VRAM Requirements for Unsloth Fine-Tuning (2025)

## Official Unsloth VRAM Requirements Table

| Model Params | QLoRA (4-bit) | LoRA (16-bit) | Full Fine-tune (est.) |
|--------------|---------------|---------------|----------------------|
| 7B           | 5 GB          | 19 GB         | ~76 GB               |
| 8B           | 6 GB          | 22 GB         | ~88 GB               |
| 9B           | 6.5 GB        | 24 GB         | ~96 GB               |
| 11B          | 7.5 GB        | 29 GB         | ~116 GB              |
| 14B          | 8.5 GB        | 33 GB         | ~132 GB              |
| 27B          | 22 GB         | 64 GB         | ~256 GB              |
| 32B          | 26 GB         | 76 GB         | ~304 GB              |
| 70B          | 41 GB         | 164 GB        | ~656 GB              |

*Source: Unsloth official documentation (docs.unsloth.ai/get-started/beginner-start-here/unsloth-requirements)*
*Note: These are absolute minimums; add 2-4GB headroom for gradients, optimizer states, and dataset buffering.*

## Model Options for Current Ecosystem (Jul 2026)

| Model | Params | QLoRA 4-bit VRAM | LoRA 16-bit VRAM | Fits on 12GB GPU? | Fits on 24GB GPU? | Fits on 48GB GPU? |
|-------|--------|------------------|------------------|-------------------|-------------------|-------------------|
| Llama 4 8B | 8B | 6 GB | 22 GB | ✅ QLoRA | ✅ Both | ✅ Both |
| Gemma 5 12B | 11-12B | 7.5 GB | 29 GB | ✅ QLoRA | ✅ Both | ✅ Both |
| Qwen 3 14B | 14B | 8.5 GB | 33 GB | ✅ QLoRA | ✅ Both | ✅ Both |
| Gemma 5 27B | 27B | 22 GB | 64 GB | ❌ | ✅ QLoRA | ✅ Both |
| Qwen 3 32B | 32B | 26 GB | 76 GB | ❌ | ❌ | ✅ QLoRA |
| Llama 4 70B | 70B | 41 GB | 164 GB | ❌ | ❌ | ❌ |

## Quantization Method Comparison

| Method | Base Model Precision | Adapter Precision | VRAM vs QLoRA 4-bit | Quality | Speed |
|--------|---------------------|-------------------|---------------------|---------|-------|
| **QLoRA 4-bit** | NF4 (4-bit) | 16-bit | 1x (baseline) | Baseline | Baseline |
| LoRA 16-bit (bf16/fp16) | 16-bit | 16-bit | ~4x | Best LoRA | Fastest |
| Full Fine-tune (fp16/bf16) | 16-bit | N/A | ~16x | Best possible | Slowest |

**Key finding**: 8-bit base model quantization for training is not a standard Unsloth option. The primary choices are QLoRA (4-bit base + 16-bit adapters) vs LoRA (16-bit base + 16-bit adapters). 8-bit AdamW optimizer saves ~1GB VRAM but doesn't change base model quantization.

## LoRA Rank Impact on VRAM & Quality

| Rank (r) | Trainable Params (14B model) | VRAM Impact | Quality Trade-off |
|----------|------------------------------|-------------|-------------------|
| r=8 | ~0.1% | -10-15% | Risk underfitting on complex tasks |
| **r=16** | ~0.2% | Baseline | Good balance (Unsloth default) |
| **r=32** | ~0.4% | +15-20% | Better for complex domains, recommended by Unsloth |
| r=64 | ~0.8% | +30-40% | Diminishing returns, overfitting risk |
| r=128 | ~1.6% | +60-80% | Rarely justified |
| Full fine-tune | 100% | 16x QLoRA | Best quality, needs massive VRAM |

**Unsloth recommendation**: "Choose 16 or 32" — r=16 for fast fine-tunes, r=32 for complex tasks. Alpha should = r or 2*r. Target all major linear layers (q/k/v/o + gate/up/down).

## Hardware Constraints for SuccessBrian Ecosystem

**Current GPU Fleet**: 4x RTX 3060 12GB (inference-only, **no NVLink**)
- Cannot pool VRAM for single model training
- Max single-model VRAM: 12GB per GPU
- Only QLoRA 4-bit on ≤11B models fits (7.5-8.5 GB requirement + headroom)

**Planned GPU Nodes**:
- **EVO-X2 ($1,499)**: 128GB DDR5 system RAM, GPU TBD
  - If RTX 4090/3090 24GB: QLoRA up to 27B, LoRA 16-bit up to 11B
  - If dual 24GB: LoRA 16-bit up to 27B, QLoRA up to 70B
- **EPYC 9004 platform**: Multi-GPU server, likely 4-8x GPU slots with NVLink

## Current Training Performance Baseline

- **CPU-only (Ryzen 9 8945HS)**: 55.5 hours for 709 steps on Gemma 4 12B → ~4.7 min/step
- **Loss 0.0763** after 709 steps → likely undertrained (typical target: 500-2000 steps, loss 0.5-1.5)
- **Config**: LoRA r=16, alpha=32 (alpha=2r, per Unsloth heuristic), max_length=2048
- **GPU speedup estimate**: 50-100x faster than CPU → 3-5 hours for same workload on RTX 3090/4090

## Recommended Next Training Configurations

| Priority | Config | Model | Quantization | LoRA Rank | Est. VRAM | Est. Time (GPU) | Hardware Needed |
|----------|--------|-------|--------------|-----------|-----------|-----------------|-----------------|
| **1 (Immediate)** | A | Gemma 5 12B | QLoRA 4-bit | r=32 | ~9 GB | 2-4 hrs | RTX 3090/4090 (24GB) |
| **2 (Best Quality/Cost)** | B | Qwen 3 14B | QLoRA 4-bit | r=32 | ~10 GB | 3-5 hrs | RTX 3090/4090 (24GB) |
| **3 (If 48GB VRAM)** | C | Gemma 5 27B | QLoRA 4-bit | r=32 | ~24 GB | 8-12 hrs | Dual 24GB or A100 40GB |
| **4 (Maximum Quality)** | D | Qwen 3 14B | LoRA 16-bit | r=32 | ~36 GB | 4-6 hrs | A100 40GB / H100 |
| **5 (Future)** | E | Llama 4 70B | QLoRA 4-bit | r=32 | ~44 GB | 20+ hrs | H100 80GB / 2x A100 |

## Key Unsloth Optimizations to Use

```python
# Standard optimized config per Unsloth docs
model, tokenizer = FastLanguageModel.from_pretrained(
    model_name="unsloth/Qwen3-14B",  # or unsloth/gemma-5-12b
    max_seq_length=2048,              # or 4096 if VRAM allows
    dtype=None,                        # Auto-detect
    load_in_4bit=True,                 # QLoRA 4-bit
)

model = FastLanguageModel.get_peft_model(
    model,
    r=32,                              # LoRA rank (16 or 32)
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                    "gate_proj", "up_proj", "down_proj"],
    lora_alpha=32,                     # = r or 2*r
    lora_dropout=0,
    bias="none",
    use_gradient_checkpointing="unsloth",  # Saves 30% VRAM
    random_state=3407,
    use_rslora=False,                  # Set True for rank-stabilized LoRA
)

# Training args
trainer = SFTTrainer(
    model=model,
    train_dataset=dataset,
    args=TrainingArguments(
        per_device_train_batch_size=2,
        gradient_accumulation_steps=8,  # Effective batch = 16
        warmup_steps=50,
        max_steps=1000,                 # or num_train_epochs=3
        learning_rate=2e-4,
        optim="paged_adamw_8bit",       # Saves ~1GB VRAM
        lr_scheduler_type="cosine",
        weight_decay=0.01,
    ),
)
```

## References

- Unsloth Requirements: https://docs.unsloth.ai/get-started/beginner-start-here/unsloth-requirements
- LoRA Hyperparameters Guide: https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/lora-hyperparameters-guide
- QLoRA Paper: https://arxiv.org/pdf/2305.14314
- Unsloth Gradient Accumulation Fix: https://unsloth.ai/blog/gradient
- Unsloth Long Context Training: https://unsloth.ai/blog/long-context