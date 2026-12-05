#!/usr/bin/env python3
"""
PEFT LoRA Training Resume Script
Usage: python resume_train.py <checkpoint_path> <training_data_path>

Handles PEFT checkpoint resumption properly:
- Patches inference_mode in adapter_config.json
- Loads adapter with is_trainable=True
- Manually loads optimizer state
- Sets trainer state for correct progress tracking
"""

import sys
import json
import torch
from pathlib import Path

# 1. Patch inference_mode BEFORE any loading
checkpoint_path = Path(sys.argv[1])
adapter_config = checkpoint_path / "adapter_config.json"
if adapter_config.exists():
    with open(adapter_config) as f:
        config = json.load(f)
    if config.get("inference_mode", True):
        print(f"Patching inference_mode: true -> false in {adapter_config}")
        config["inference_mode"] = False
        with open(adapter_config, "w") as f:
            json.dump(config, f, indent=2)

# 2. Load base model with low memory
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model

model_name = "google/gemma-4-12b"  # or your model name
tokenizer = AutoTokenizer.from_pretrained(model_name)

base_model = AutoModelForCausalLM.from_pretrained(
    model_name,
    torch_dtype=torch.bfloat16,
    low_cpu_mem_usage=True,
    device_map="auto"
)

# 3. Apply IDENTICAL LoRA config
lora_config = LoraConfig(
    r=16,
    lora_alpha=32,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM"
)

model = get_peft_model(base_model, lora_config)

# 4. Load adapter weights as TRAINABLE
print(f"Loading adapter from {checkpoint_path} with is_trainable=True")
model.load_adapter(str(checkpoint_path), adapter_name="default", is_trainable=True)

# 5. Verify trainable params match optimizer expectation
trainable_count = sum(1 for p in model.parameters() if p.requires_grad)
print(f"Trainable params: {trainable_count}")

# 6. Setup training (dataset, trainer, etc.)
# ... your dataset setup here ...

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    data_collator=data_collator
)

# 7. Create optimizer BEFORE loading state
trainer.create_optimizer()

# 8. Load optimizer state
optimizer_path = checkpoint_path / "optimizer.pt"
if optimizer_path.exists():
    print(f"Loading optimizer state from {optimizer_path}")
    optimizer_state = torch.load(str(optimizer_path), map_location="cpu")
    trainer.optimizer.load_state_dict(optimizer_state)

# 9. Set trainer state
trainer_state_path = checkpoint_path / "trainer_state.json"
if trainer_state_path.exists():
    with open(trainer_state_path) as f:
        state = json.load(f)
    trainer.state.global_step = state.get("global_step", 0)
    trainer.state.epoch = state.get("epoch", 0.0)
    trainer.state.max_steps = state.get("max_steps", trainer.state.max_steps)
    print(f"Resumed from step {trainer.state.global_step}")

# 10. Train WITHOUT resume_from_checkpoint
trainer.train()

print("Training complete!")