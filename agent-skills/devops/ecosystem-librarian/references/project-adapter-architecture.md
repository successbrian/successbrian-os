# Project Model Architecture — 1 Base + 40+ Adapters

**Base model:** Gemma 4 12B (model 31, `project-base`)
**Adapters:** ~100 MB each, one per vibe-coded project

## Architecture

Instead of 40 separate full models (320 GB storage, 40 hours/month training):

1. **One base model** (model 31) — holds all coding knowledge, Brian's preferences, ecosystem context
2. **40+ tiny LoRA adapters** (~100 MB each) — project-specific knowledge:
   - Tech stack, architecture, codebase layout
   - Current bugs, known issues, recent changes
   - Feature list, user base, roadmap
   - Deployment config, API endpoints
   - Who built it, what's been tried before

## Training

- Train a new adapter per project, not a new model
- Monthly base model retrain updates all adapters
- Adapter training: ~1 hour per project at monthly retrain

## Registry

Track in `altair.project_models` table:
- `name`, `description`, `adapter_path`, `repo_url`
- `tech_stack` (text[]), `users` (int)
- `status` (active/dormant/archived)
- `last_trained` (timestamp)

## Usage

When working on a project:
1. Load base Gemma 4 12B
2. Load that project's LoRA adapter on top
3. The model now knows that project intimately
4. Switch projects → swap adapter

## First 40 Projects

(To be populated — Brian mentioned ~40 vibe coded projects including Choozpoll, Krush lines, Deal Desk, and others.)
