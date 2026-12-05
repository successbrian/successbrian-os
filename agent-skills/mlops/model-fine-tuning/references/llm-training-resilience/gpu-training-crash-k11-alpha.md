# GPU Training Crash Investigation (K11-Alpha, June 30 2026)

## Symptoms
- ROCm 7.2 detected and works for model loading
- Training starts but crashes with SIGKILL (exit 139) within 5-10 minutes
- Error message: `tcsetattr: Inappropriate ioctl for device`
- Process killed, no training progress saved to output directory

## Root Cause
K11-Alpha ROCm stack is unstable for long-running training processes. Likely:
- Memory fragmentation or ROCm driver instability
- `tcsetattr` error suggests terminal/tty interaction issue during training

## Workaround
1. Use weights-only resume (avoid optimizer state loading)
2. Wait for Bravo (Radeon 780M) which should have more stable ROCm
3. OR use smaller batch size and gradient_checkpointing to reduce memory pressure

## Working GPU Script
`gpu_train_from_495.py` successfully:
- Loads model to GPU in ~20 seconds
- Loads LoRA weights with `is_trainable=True` 
- Starts trainer before crash

## Environment
- ROCm version: 7.2.53211
- Model: google/gemma-4-12B with LoRA (r=16, 656 trainable params)
- Memory: 96GB system, ~32GB used during training