# Vision Tiers — Detail

## Light Vision
- Model: gemma4:e4b (Gemma 4 E4B)
- Quantization: FP16
- Context Length: 8192 tokens (8K)
- Minimum VRAM: 16GB+ (accepted if needed)
- Job Functions:
  - Thumbnail validation
  - Gross layout checks
  - Obvious OCR/text errors
  - Scene classification
  - Binary pass/fail on simple visual cues

## Strong Vision
- Model: internvl2:26b
- Quantization: Q8
- Context Length: 8192 tokens (8K)
- Minimum VRAM: ~28–30GB+ (fits in one MI50 32GB with overhead)
- Job Functions:
  - Exceptional OCR (small/low‑contrast/skewed text)
  - Complex document/table/form extraction
  - High‑precision visual QA (e.g., "What is the exact model number?")
  - Visual regression testing against mockups
  - Reading fine print
  - Detecting subtle UI discrepancies

## Max Vision
- Model: qwen2-vl:72b
- Quantization: Q6
- Context Length: 28K tokens (trimmed from 32K to fit 96GB RAM)
- Minimum VRAM/RAM: ~90–92GB (fits in a 96GB system – e.g., three MI50 32GB cards with KV‑cache optimizations)
- Job Functions:
  - Image enhancement / super‑resolution guidance
  - Multi‑frame video analysis: detect motion, identify objects/people, track changes frame‑by‑frame
  - Person attribute recognition: gender, estimated height, skin tone, clothing type, gait, accessories
  - Action recognition: “took something”, “left something”, “entered/exited area”
  - Competitive‑research‑style visual analysis: dissect UI/UX flows, suggest improvements, propose new camera angles or data‑collection methods
  - Problem‑solving feedback: when the model cannot answer, it proposes what additional data (e.g., more views, higher‑res sensor) or processing steps would be needed to solve the task.

## Notes
- All tiers are designed to run on any GPU meeting the minimum VRAM requirement, or via CPU (slow).
- For Max Vision, ensure KV‑cache optimizations (e.g., paged attention) are enabled to stay within the 96GB envelope.