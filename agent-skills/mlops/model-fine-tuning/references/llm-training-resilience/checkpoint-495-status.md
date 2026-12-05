# Checkpoint 495 Status - Gemma 4-12B Training

**Date:** 2025-06-30

## Checkpoint Summary
- **Location:** `/home/llm-training/models/altair-brain-resilient.bak/checkpoint-495/`
- **Step:** 495
- **Epoch:** 0.698
- **Max Steps:** 709
- **Remaining Steps:** 214

## Files
- `adapter_model.safetensors` - 262MB (LoRA weights)
- `optimizer.pt` - 525MB (optimizer state with 656 trainable params)
- `trainer_state.json` - Contains full log_history with loss decreasing from 2.07 → 0.534
- `adapter_config.json` - Already patched to `inference_mode: false`

## Loss Progress
| Step | Loss |
|------|------|
| 10   | 2.07 |
| 20   | 1.57 |
| 30   | 1.70 |
| 50   | 1.45 |
| 100  | 2.07 |
| 200  | 1.00 |
| 300  | 0.96 |
| 400  | 0.84 |
| 490  | 0.63 |
| 495  | 0.534 |

## Recovery Notes
- Use `scripts/resume_from_495.py` for CPU training (weights-only, fresh optimizer)
- Use `scripts/gpu_train_from_495.py` for GPU training (unstable on K11-Alpha)
- **K11-Alpha ROCm crashes** with SIGKILL after 5-10 minutes - wait for Bravo
- Training on CPU takes ~10-20 min/step (~24 hours total)
- GPU training should take ~30-60 sec/step when working (~3-6 hours total)