# PEFT Inference Mode Pitfall

## Problem
PEFT saves `adapter_config.json` with `inference_mode: true` by default. When loading without `is_trainable=True`, the adapter weights are frozen, causing optimizer state mismatches.

## Symptoms
- Training shows "0/N steps" but CPU time grows
- Optimizer has 0 trainable params (expected 656)
- Error: optimizer load_state_dict fails with param group mismatch

## Solutions (tested on K11-Alpha, June 30 2026)

### Option 1: Patch config before load (works)
```python
config = json.load(open(checkpoint_path / "adapter_config.json"))
config["inference_mode"] = False
json.dump(config, open(checkpoint_path / "adapter_config.json", "w"))
```

### Option 2: Use is_trainable=True (works)
```python
model = PeftModel.from_pretrained(base_model, checkpoint_path, is_trainable=True)
# This automatically unfreezes the weights
```

### Option 3: Fresh LoRA + load weights (fails)
```python
model = get_peft_model(base_model, LoraConfig(...))  # Creates NEW adapter
model.load_adapter(checkpoint_path, is_trainable=True)  # Load overwrites NEW adapter
# Problem: param counts don't match between fresh optimizer and loaded weights
```

## Key Finding
For Gemma 4-12B LoRA training resume, prefer Option 2 - `PeftModel.from_pretrained(path, is_trainable=True)` is the cleanest path that preserves learned weights without optimizer mismatch.