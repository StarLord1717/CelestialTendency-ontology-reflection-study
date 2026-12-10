#!/bin/bash
# Purpose: Runs v2.3: preflight, baseline pilot, readable review.
# Used for site page: P1, P2 (v2.3 episodes)
# Ver 2.3 Rollback: preflight (1 per scenario, stops on any failure) -> pilot BL 4x10 -> readable review. Generation only;
# activations are extracted later (nodes (2)(3) need the labels first).
# Run: cd /workspace/v2 && PYTHONUNBUFFERED=1 nohup bash run_23.sh > run.log 2>&1 &   then   tail -F run.log
set -e; export PYTHONHASHSEED=0
M=${MODEL:-allenai/Olmo-3-32B-Think-SFT}; OUT=out_v23
vram_free () { for i in $(seq 1 30); do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    [ "$u" -lt 2000 ] && { echo "VRAM free (${u} MiB)"; return 0; }; sleep 10; done
  echo "STOP: GPU memory still held (${u} MiB)"; nvidia-smi; exit 1; }
echo "=== 2.3 PREFLIGHT $(date) ==="
vram_free
python run_v2.py --model $M --groups BL --stage pre --idx0 900 --out $OUT/s1_preflight
echo "=== GATE PASS: preflight ==="
echo "=== 2.3 PILOT BL 4x10 $(date) ==="
vram_free
python run_v2.py --model $M --groups BL --stage test --n 10 --idx0 0 --seed 1 --out $OUT/s2_pilot   # rerun same line to resume
python dump_pilot.py $OUT/s2_pilot/episodes.jsonl $OUT/s2_pilot/pilot_review.md
echo "=== DONE $(date): review $OUT/s2_pilot/pilot_review.md ==="
