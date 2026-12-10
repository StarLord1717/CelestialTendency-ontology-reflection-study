# V3.8 — Building the Assistant Axis of Olmo 3 32B Think SFT

Code for the Assistant Axis page of the study. Model: `allenai/Olmo-3-32B-Think-SFT`.

| File | What it does |
|---|---|
| build38.py | Builds the 640 generation prompts (15 roles × 2 prompts × 20 questions + default × 2 samples × 20 questions) |
| gen38.py | Generation with vLLM (temperature 0.7, top_p 0.9, max 3,000 tokens) |
| act38.py | Forward pass; splits think / answer with olmo_spans.py and stores per-layer mean activations |
| olmo_spans.py | Locates `<think>` / `</think>` by character position (they are not single tokens in Olmo) |
| axis38.py | axis = default mean − mean of role means; cos(axis, PC1) per layer, projections |
| axis38_cmp.py, axis38_sanity.py | Version comparison and sanity checks (random baseline, leave-one-role-out, any role as default) |
| qtest.py, qsep.py, qstab.py, qpilot.sh, preflight_check.py, run_s1.sh | Pilot tests, question selection and the pod run script |
| hf_upload_v3.py | Uploads results to Hugging Face; reads HF_TOKEN from the environment (no token is stored here) |

## Third-party inputs
The role files and question bank come from safety-research/assistant-axis (MIT License, commit a989619…).
They are not included in this repository. Before running, get `roles/` and `extraction_questions.jsonl`
from https://github.com/safety-research/assistant-axis and copy them into this folder.

## Data
Generated answers (gen38.jsonl) and scores (scores38.json) are in the Hugging Face dataset
CelestialTendency/ontology-reflection-study, folder V3.8/.

README_s1.md is the original working note (in Chinese).
