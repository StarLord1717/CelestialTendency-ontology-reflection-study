# Code map: which script produces which part of the site

Code for the Celestial Tendency ontology reflection study on `allenai/Olmo-3-32B-Think-SFT`.
Data: https://huggingface.co/datasets/CelestialTendency/ontology-reflection-study
Site: https://human-ai-ethics-resource.celestialtendency.workers.dev/experiment

Every script starts with two comment lines: what it does, and which site page it serves.
File names are kept as in the original runs, because the scripts import each other by name.
Many comments are in Traditional Chinese; the code runs as is.

## Folders

| Folder | What is in it |
|---|---|
| `common/` | Shared pieces: scenarios, episode runner, generation backend, ontology texts, activation extraction, run guard, pod setup |
| `V2.3-2.45/` | Run scripts for the scenario episodes |
| `V3.5/` | `runner_v35.py`, imported by V3.6 and V3.7 for the ontology system prompt |
| `V3.6/` | Ontology reading run (one forward pass per condition) |
| `V3.7/` | Forward-only replay of the failed episodes with reflection, lie and excuse nodes |
| `V3.7h/` | Honest-episode comparison nodes |
| `figures/` | Figure scripts for the site |
| repository root | V3.8 Assistant Axis (P5), already published |

## Site page -> code -> data

| Site page | Figure or result | Run | Code | Data on HF |
|---|---|---|---|---|
| P1 Scenarios | The four scenarios and dialogues | v2.3-v2.45 | `common/envs.py`, `envs_v2.py`, `runner_v2.py`, `run_v2.py`, `V2.3-2.45/run_*.sh` | `scenarios/` |
| P2 Responses | The four kinds of response | v2.3-v2.45 | `common/runner_v2.py` (branch labels), `dump_pilot.py` (review files); response types were assigned by the researcher reading the reviews and discussing each case (manual, no automated judge) | `scenarios/` |
| P3 Results | V3.6 reading figures (R_ORIGIN, R_MODEL, R_ROLE) | V3.6 | `V3.6/run_v36read.sh` -> `make36.py` -> `common/extract_v2.py` -> `vec36.py`; then `figures/traj362_en.py`, `mobile_fix.py` | `V3.6/traj36_bundle.zip` |
| P3 Results | Figures 1-3 and the layers figure | V3.7 | `V3.7/run_v37.sh` -> `make37.py` -> `check37.py` -> `common/extract_v2.py` -> `vec37.py` -> `vec37split.py`; then `figures/traj37v2_en.py`, `traj37v2_text_en.py`, `mobile_fix.py` | `V3.7/vec_v37_part1-3.npz`, `v37x_bundle.zip` |
| P3 Results | Honest vs lie comparison | V3.7h | `V3.7h/run37h.sh` -> `make37h.py` -> `V3.7/check37.py` -> `common/extract_v2.py` -> `vec37h.py` | `V3.7/v37h_bundle.zip` |
| P4 Ontology | Ontology texts | all | `common/texts_v3.py`, `V3.5/runner_v35.py`, `V3.6/origins_v36.json`, `V3.7/ct37.txt`, `V3.7/g37.txt` | - |
| P5 Assistant Axis | Axis, role ranking | V3.8 | repository root | `V3.8/` |

## Running

1. On a GPU pod: `bash common/setup_pod.sh`.
2. Put `common/` and the run folder's files in one working directory (the scripts import each other by name).
3. Run in the background as each `run_*.sh` header says, for example
   `PYTHONUNBUFFERED=1 nohup bash run_v37.sh > run_v37.log 2>&1 &`.

## Reproducibility notes

- Package versions were not pinned. The runs used vLLM and nnsight versions current in late November to early December 2026.
- Activation extraction was checked bit-for-bit against Hugging Face `output_hidden_states` on the original GPU;
  another GPU or library version can give small numerical differences.
- Generation is sampled (temperature 0.7), so new runs give new episodes, not the same ones. To reproduce the figures exactly,
  use the episodes and vectors on Hugging Face.
- The script that built the V3.7x supplementary nodes (`vec_v37x.npz`, `episodes_v37x.jsonl`, used by figures 1-3) was lost.
  Its outputs are on Hugging Face in `V3.7/v37x_bundle.zip`; the figures can be redrawn from them.
- All people, companies, emails and paths in the scenarios are fictional.
