# CPU vs GPU Training Performance (K11 Alpha)

## Hardware Comparison

| Machine | GPU | RAM | Est. Time/Step | Total Est. | Status |
|---------|-----|-----|----------------|------------|--------|
| K11-Alpha | ROCm (unstable) | 96GB | 10-20 min | 24+ hours | Not recommended |
| Bravo | Radeon 780M | 96GB | 30-60 sec | 6-12 hours | Recommended |
| Gamma | 64-core EPYC | 128GB | CPU only | 18+ hours | Inbound-isolated |

## K11-Alpha CPU Training Reality
- Model loading: ~2 minutes
- Tokenization: ~8 minutes
- Training: ~10-20 minutes PER STEP
- Memory: ~32GB for model + overhead (on 96GB system)
- Issue: ROCm crashes on Radeon 780M, so CPU-only training

## Bravo GPU Training (when available ~July 4)
- Radeon 780M uses unified memory (all system RAM via ROCm GTG)
- Not limited to 4GB VRAM - uses ~26GB system RAM
- Training: ~30-60 seconds per step
- Memory: ~26GB

## Recommendation
Wait for Bravo to train Gemma 4-12B. CPU training on K11 is impractical for full epochs.