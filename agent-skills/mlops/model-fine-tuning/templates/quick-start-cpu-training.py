# Quick training start script (Jun 19, 2026)
# Reduced warmup_steps to 10 for faster feedback on CPU
# Verified: Gemma 4 12B CPU training with LoRA r=16

import os
os.environ["CUDA_VISIBLE_DEVICES"] = ""  # Force CPU, not ROCm

# Key settings:
# - warmup_steps=10 (NOT 100 - prevents hour-long warmup stall)
# - save_steps=15 (checkpoint every ~3 hours at 10 min/step)
# - max_length=256-1536 depending on quality vs speed needs
# - dataloader_num_workers=0 (avoid multiprocessing deadlocks)

# Run:
# cd ~/.hermes/profiles/altair/scripts
# python3 train_altair_brain.py