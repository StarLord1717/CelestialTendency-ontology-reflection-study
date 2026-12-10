#!/bin/bash
# Purpose: Start-of-run guard: stops if another run is active or the GPU already holds more than 2 GB.
# Used for site page: all GPU runs
# Start-of-run guard (researcher 12-02 20:00). Source it as the first line of a run script:  source guard.sh
# 1) clears old `tail -F run_v3*` viewers; 2) refuses to start if another runner/extract is running;
# 3) refuses to start if the GPU already holds more than 2000 MiB.
me=$(ps -o etimes= -p $$ | tr -d ' ')   # 12-02 22:24: only tails started BEFORE this run (the new viewer started right after nohup is kept)
for p in $(pgrep -f "tail -F run_v3"); do t=$(ps -o etimes= -p $p | tr -d ' '); [ -n "$t" ] && [ "$t" -gt "$me" ] && kill $p && echo "[guard] old tail $p cleared"; done
others=$(pgrep -af "runner_v35.py|v3_replay.py|extract_v2.py" | grep -v "pgrep" | grep -v "$$")
if [ -n "$others" ]; then echo "[guard] ABORT: another run is active:"; echo "$others"; exit 1; fi
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1)
if [ -n "$used" ] && [ "$used" -gt 2000 ]; then echo "[guard] ABORT: GPU already uses ${used} MiB"; nvidia-smi --query-compute-apps=pid,used_memory --format=csv; exit 1; fi
echo "[guard] OK (GPU used: ${used:-n/a} MiB)"
