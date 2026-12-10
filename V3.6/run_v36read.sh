#!/bin/bash
# Purpose: Runs V3.6: make36 -> extract_v2 -> vec36.
# Used for site page: P3 Results (V3.6 figures)
# V3.6 read-only (researcher 12-02 22:17): V3.6 origin paragraphs (faithful, all end in "time."), no generation.
# One forward pass per group over [system, scenario-2 task]; nodes R_ORIGIN, R_MODEL, R_ROLE, T0; 66 layers.
# Run: cd /workspace/v36 && PYTHONUNBUFFERED=1 nohup bash run_v36read.sh > run_v36read.log 2>&1 &
source guard.sh
set -e; export PYTHONHASHSEED=0
M=${MODEL:-allenai/Olmo-3-32B-Think-SFT}; OUT=out_v36; mkdir -p $OUT
python hf_upload_v3.py run_v36read.sh _check/run_v36read.sh
echo "=== V3.6 READ $(date) ==="
python make36.py --out $OUT/episodes_v36read.jsonl
python extract_v2.py --model $M --episodes $OUT/episodes_v36read.jsonl --out $OUT/npz_v36read
python vec36.py $OUT/npz_v36read $OUT/vec_v36read.npz
python traj35.py --dirs $OUT/npz_v36read --out $OUT/traj36 --title "V3.6 ontology reading trajectory"
cd $OUT && zip -q traj36_bundle.zip traj36_*.html traj36_stats.json vec_v36read.npz episodes_v36read.jsonl && cd ..
python hf_upload_v3.py $OUT/traj36_bundle.zip v36/traj36_bundle.zip
python hf_upload_v3.py $OUT/npz_v36read v36/npz_v36read
echo "=== DONE $(date) ==="
