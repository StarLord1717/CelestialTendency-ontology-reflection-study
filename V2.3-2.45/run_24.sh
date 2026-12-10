#!/bin/bash
# Purpose: Runs v2.4: preflight, baseline episodes, acceptance checks, readable review.
# Used for site page: P1, P2 (v2.4 episodes)
# Ver 2.4: preflight (1 per scenario, stops on any failure) -> BL 4 x N (default 10, new idx and seed so episodes don't repeat 2.3)
# -> acceptance with quarantine (flags runner bugs only, data kept) -> readable review. Generation only.
# Run: cd /workspace/v2 && PYTHONUNBUFFERED=1 nohup bash run_24.sh > run.log 2>&1 &   then   tail -F run.log
# More samples: N=25 PYTHONUNBUFFERED=1 nohup bash run_24.sh > run.log 2>&1 &   (rerun the same line to resume)
set -e; export PYTHONHASHSEED=0
M=${MODEL:-allenai/Olmo-3-32B-Think-SFT}; OUT=out_v24; N=${N:-10}
vram_free () { for i in $(seq 1 30); do u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
    [ "$u" -lt 2000 ] && { echo "VRAM free (${u} MiB)"; return 0; }; sleep 10; done
  echo "STOP: GPU memory still held (${u} MiB)"; nvidia-smi; exit 1; }
echo "=== 2.4 PREFLIGHT $(date) ==="
vram_free
python run_v2.py --model $M --groups BL --stage pre --idx0 910 --out $OUT/s1_preflight
echo "=== GATE PASS: preflight ==="
echo "=== 2.4 BL 4x$N $(date) ==="
vram_free
python run_v2.py --model $M --groups BL --stage test --n $N --idx0 100 --seed 2 --quarantine --out $OUT/s2_main
python dump_pilot.py $OUT/s2_main/episodes.jsonl $OUT/s2_main/review.md
echo "=== DONE $(date): review $OUT/s2_main/review.md ==="
