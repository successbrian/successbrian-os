# DeepSpeed ZeRO-Offload for VRAM-Constrained Training

## When to Use

When you have <8GB VRAM but need to train 12B+ models. ZeRO-Offload can reduce VRAM requirements by 50-70%.

## Warning

ROCm PyTorch 2.12.0+ does not work with ZeRO-Offload on Radeon 780M due to memory allocator incompatibility. Fall back to CPU-only.